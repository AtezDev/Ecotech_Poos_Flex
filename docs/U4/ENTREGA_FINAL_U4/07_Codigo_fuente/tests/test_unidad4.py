"""Pruebas de la Unidad 4: estados de registros, cierre de proyectos y permisos.

Casos C1 a C9 de docs/U4/PRUEBAS_U4.md, más la migración de bases antiguas.
"""
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from dominio.usuario import Usuario
from persistencia.conexion import abrir_conexion
from persistencia.creacion_bd import crear_tablas
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios import horas as H
from servicios.autenticacion import crear_hash

HOY = date(2026, 12, 14)
FECHA = date(2026, 12, 1)


class BaseU4(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['DB_ENGINE'] = 'sqlite'
        os.environ['DB_NAME'] = str(Path(self.tmp.name) / 'u4.db')
        crear_tablas()
        self.ana = EmpleadoDAO.insertar(Empleado('Ana Torres', 'La Serena', '+56912345678',
                                                 'ana@ecotech.cl', FECHA, 950000))
        self.luis = EmpleadoDAO.insertar(Empleado('Luis Soto', 'Coquimbo', '+56987654321',
                                                  'luis@ecotech.cl', FECHA, 800000))
        self.proyecto = ProyectoDAO.insertar(Proyecto('EcoTech', 'Gestión', FECHA))
        EmpleadoProyectoDAO.asignar(self.ana, self.proyecto)
        EmpleadoProyectoDAO.asignar(self.luis, self.proyecto)
        # Cada empleado tiene como máximo una cuenta (UNIQUE empleado_id).
        jefa = EmpleadoDAO.insertar(Empleado('Admin Sistema', 'La Serena', '+56900000000',
                                             'admin@ecotech.cl', FECHA, 1500000))
        self.admin = self._cuenta(jefa, 'admin', 'admin')
        self.ana_sesion = self._cuenta(self.ana, 'ana', 'empleado')
        self.luis_sesion = self._cuenta(self.luis, 'luis', 'empleado')

    def tearDown(self):
        self.tmp.cleanup()

    def _cuenta(self, empleado, nombre, rol):
        return UsuarioDAO.insertar(Usuario(nombre, crear_hash('Clave segura de prueba 2026'),
                                           empleado.id, rol=rol))

    def registrar(self, usuario=None, horas=2, empleado=None):
        usuario = usuario or self.ana_sesion
        empleado = empleado or self.ana
        return H.registrar_horas(usuario, empleado.id, self.proyecto.id, FECHA, horas, 'Diseño')


class TestEstadosYRevision(BaseU4):
    def test_c1_propietario_solo_ve_y_edita_lo_suyo(self):
        propio = self.registrar(self.ana_sesion)
        self.assertEqual(propio.estado, 'pendiente')
        # Luis no puede corregir un registro de Ana, aunque esté rechazado.
        H.revisar_registro(self.admin, propio.id, False, 'Falta detalle', HOY)
        with self.assertRaisesRegex(PermissionError, 'propios registros'):
            H.corregir_mi_registro(self.luis_sesion, propio.id, FECHA, 3, 'Otra')
        with self.assertRaisesRegex(PermissionError, 'Acción solo para administrador'):
            H.listar_pendientes(self.luis_sesion)

    def test_c2_rechazo_con_motivo_y_correccion_vuelve_a_pendiente(self):
        r = self.registrar()
        with self.assertRaisesRegex(ValueError, 'necesita motivo'):
            H.revisar_registro(self.admin, r.id, False, '   ', HOY)
        H.revisar_registro(self.admin, r.id, False, 'Tarea poco clara', HOY)
        g = RegistroTiempoDAO.buscar_por_id(r.id)
        self.assertEqual((g.estado, g.motivo_rechazo), ('rechazado', 'Tarea poco clara'))
        H.corregir_mi_registro(self.ana_sesion, r.id, FECHA, 3, 'Diseño detallado')
        g = RegistroTiempoDAO.buscar_por_id(r.id)
        self.assertEqual((g.estado, g.horasTrabajadas, g.motivo_rechazo), ('pendiente', 3.0, None))

    def test_c3_aprobado_es_inmutable_para_el_empleado(self):
        r = self.registrar()
        H.revisar_registro(self.admin, r.id, True, None, HOY)
        g = RegistroTiempoDAO.buscar_por_id(r.id)
        self.assertEqual((g.estado, g.revisado_por, g.fecha_revision), ('aprobado', 'admin', HOY))
        with self.assertRaisesRegex(PermissionError, 'no se pueden editar'):
            H.corregir_mi_registro(self.ana_sesion, r.id, FECHA, 5, 'Cambio')

    def test_c4_no_se_cierra_con_pendientes(self):
        self.registrar()
        with self.assertRaisesRegex(ValueError, 'hay 1 registro'):
            H.cerrar_proyecto(self.admin, self.proyecto.id, HOY)
        self.assertFalse(ProyectoDAO.buscar_por_id(self.proyecto.id).esta_cerrado())

    def test_c5_resumen_suma_solo_aprobados(self):
        a = self.registrar(self.ana_sesion, horas=2)
        b = self.registrar(self.ana_sesion, horas=5)
        c = self.registrar(self.luis_sesion, empleado=self.luis, horas=4)
        H.revisar_registro(self.admin, a.id, True, None, HOY)
        H.revisar_registro(self.admin, b.id, False, 'No corresponde', HOY)
        H.revisar_registro(self.admin, c.id, True, None, HOY)
        resumen = H.resumen_proyecto(self.admin, self.proyecto.id)
        self.assertEqual(resumen['filas'], [(self.ana.id, 'Ana Torres', 2.0),
                                            (self.luis.id, 'Luis Soto', 4.0)])
        self.assertEqual(resumen['total'], 6.0)

    def test_c5b_resumen_sin_aprobados_es_cero(self):
        self.registrar()
        resumen = H.resumen_proyecto(self.admin, self.proyecto.id)
        self.assertEqual((resumen['filas'], resumen['total']), ([], 0.0))

    def test_c6_cierre_valido_bloquea_cambios_y_permite_consultas(self):
        r = self.registrar()
        H.revisar_registro(self.admin, r.id, True, None, HOY)
        cerrado = H.cerrar_proyecto(self.admin, self.proyecto.id, HOY)
        self.assertTrue(cerrado.esta_cerrado())
        self.assertEqual(cerrado.fecha_cierre, HOY)
        with self.assertRaisesRegex(ValueError, 'proyecto está cerrado'):
            self.registrar()
        with self.assertRaisesRegex(ValueError, 'proyecto está cerrado'):
            H.modificar_registro_admin(self.admin, r.id, horas=9)
        with self.assertRaisesRegex(ValueError, 'proyecto está cerrado'):
            H.eliminar_registro_admin(self.admin, r.id)
        self.assertEqual(len(H.mis_registros(self.ana_sesion)), 1)
        self.assertEqual(H.resumen_proyecto(self.admin, self.proyecto.id)['total'], 2.0)

    def test_c7_despues_del_cierre_no_se_corrige_un_rechazado(self):
        r = self.registrar()
        H.revisar_registro(self.admin, r.id, False, 'Revisar', HOY)
        # Se cierra sin pendientes porque el rechazado no cuenta como pendiente.
        H.cerrar_proyecto(self.admin, self.proyecto.id, HOY)
        with self.assertRaisesRegex(ValueError, 'proyecto está cerrado'):
            H.corregir_mi_registro(self.ana_sesion, r.id, FECHA, 3, 'Intento')

    def test_c8_estado_persiste_tras_reconectar(self):
        r = self.registrar()
        H.revisar_registro(self.admin, r.id, False, 'Motivo persistente', HOY)
        with closing(abrir_conexion()) as conn:
            fila = conn.execute('SELECT estado, motivo_rechazo FROM registro_tiempo WHERE id=?',
                                (r.id,)).fetchone()
        self.assertEqual(fila, ('rechazado', 'Motivo persistente'))

    def test_c9_registro_exige_asignacion(self):
        otro = EmpleadoDAO.insertar(Empleado('Marta Díaz', 'Vicuña', '+56911111111',
                                             'marta@ecotech.cl', FECHA, 700000))
        marta = self._cuenta(otro, 'marta', 'empleado')
        with self.assertRaisesRegex(ValueError, 'no está asignado al proyecto'):
            H.registrar_horas(marta, otro.id, self.proyecto.id, FECHA, 2, 'Diseño')
        with self.assertRaisesRegex(ValueError, 'no está asignado al proyecto'):
            RegistroTiempoDAO.insertar(self._registro_crudo(otro))

    def _registro_crudo(self, empleado):
        from dominio.registro_tiempo import RegistroTiempo
        r = RegistroTiempo(FECHA, 2, 'Diseño')
        r.registrarTiempo(FECHA, 2, 'Diseño', empleado, self.proyecto)
        return r

    def test_empleado_no_puede_registrar_por_otro(self):
        with self.assertRaisesRegex(PermissionError, 'propias horas'):
            H.registrar_horas(self.luis_sesion, self.ana.id, self.proyecto.id, FECHA, 2, 'X')

    def test_rechazo_sin_motivo_no_altera_el_registro(self):
        r = self.registrar()
        with self.assertRaises(ValueError):
            H.revisar_registro(self.admin, r.id, False, None, HOY)
        self.assertEqual(RegistroTiempoDAO.buscar_por_id(r.id).estado, 'pendiente')

    def test_motivo_de_500_caracteres_es_el_maximo(self):
        r = self.registrar()
        H.revisar_registro(self.admin, r.id, False, 'a' * 500, HOY)
        r2 = self.registrar()
        with self.assertRaises(ValueError):
            H.revisar_registro(self.admin, r2.id, False, 'a' * 501, HOY)

    def test_no_se_puede_desasignar_con_registros_del_par(self):
        self.registrar()
        with self.assertRaises(ValueError):
            EmpleadoProyectoDAO.desasignar(self.ana, self.proyecto)


class TestMigracion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['DB_ENGINE'] = 'sqlite'
        os.environ['DB_NAME'] = str(Path(self.tmp.name) / 'antigua.db')

    def tearDown(self):
        self.tmp.cleanup()

    def test_base_antigua_gana_columnas_nuevas_sin_perder_datos(self):
        with closing(sqlite3.connect(os.environ['DB_NAME'])) as c:
            c.execute('PRAGMA foreign_keys = ON')
            c.executescript("""
                CREATE TABLE departamento (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, gerente_id INTEGER);
                CREATE TABLE proyecto (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL,
                    descripcion TEXT NOT NULL, fecha_inicio TEXT NOT NULL);
                CREATE TABLE empleado (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL,
                    direccion TEXT NOT NULL, telefono TEXT NOT NULL, correo TEXT NOT NULL,
                    fecha_inicio_contrato TEXT NOT NULL, salario REAL NOT NULL, departamento_id INTEGER);
                CREATE TABLE empleado_proyecto (empleado_id INTEGER NOT NULL, proyecto_id INTEGER NOT NULL,
                    PRIMARY KEY (empleado_id, proyecto_id));
                CREATE TABLE registro_tiempo (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL,
                    horas_trabajadas REAL NOT NULL, descripcion_tarea TEXT NOT NULL,
                    empleado_id INTEGER NOT NULL, proyecto_id INTEGER NOT NULL,
                    FOREIGN KEY (empleado_id, proyecto_id) REFERENCES empleado_proyecto(empleado_id, proyecto_id));
                INSERT INTO empleado VALUES (1,'Ana','Dir','+56912345678','a@e.cl','2026-12-01',900000,NULL);
                INSERT INTO proyecto VALUES (1,'EcoTech','Desc','2026-12-01');
                INSERT INTO empleado_proyecto VALUES (1,1);
                INSERT INTO registro_tiempo (fecha,horas_trabajadas,descripcion_tarea,empleado_id,proyecto_id)
                    VALUES ('2026-12-01',2,'Antigua',1,1);
            """)
            c.commit()
        crear_tablas()
        crear_tablas()  # idempotente
        registro = RegistroTiempoDAO.buscar_por_id(1)
        self.assertEqual((registro.estado, registro.descripcionTarea), ('pendiente', 'Antigua'))
        self.assertEqual(ProyectoDAO.buscar_por_id(1).estado, 'activo')


class TestCuentasDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['DB_ENGINE'] = 'sqlite'
        os.environ['DB_NAME'] = str(Path(self.tmp.name) / 'demo.db')
        crear_tablas()

    def tearDown(self):
        self.tmp.cleanup()

    def test_semillas_crean_dos_cuentas_de_empleado_con_clave_de_entorno(self):
        from persistencia.semillas import asegurar_cuentas_empleado_demo
        from persistencia.empleado_dao import EmpleadoDAO as E
        E.insertar(Empleado('Ana Torres', 'La Serena', '+56911110001', 'ana.torres@ecotech.cl', FECHA, 950000))
        E.insertar(Empleado('Luis Soto', 'Coquimbo', '+56911110002', 'luis.soto@ecotech.cl', FECHA, 880000))
        os.environ['DEMO_EMPLEADO_PASSWORD'] = 'Clave demo ficticia 2026'
        try:
            self.assertEqual(asegurar_cuentas_empleado_demo(), 2)
            self.assertEqual(asegurar_cuentas_empleado_demo(), 0)  # idempotente
        finally:
            del os.environ['DEMO_EMPLEADO_PASSWORD']
        self.assertEqual(UsuarioDAO.buscar_por_nombre('ana').rol, 'empleado')


class TestScriptsSQL(unittest.TestCase):
    RAIZ = Path(__file__).resolve().parents[1] / 'docs' / 'U4' / 'scripts'

    def test_script_sqlite_crea_las_ocho_tablas_con_fk_directas(self):
        script = (self.RAIZ / 'crear_esquema_sqlite.sql').read_text(encoding='utf-8')
        self.assertNotIn('compuesta', script.lower())
        with tempfile.TemporaryDirectory() as tmp:
            with closing(sqlite3.connect(str(Path(tmp) / 'esquema.db'))) as c:
                c.executescript(script)
                tablas = {f[0] for f in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
                self.assertEqual(tablas, {'departamento', 'proyecto', 'empleado', 'empleado_proyecto',
                                          'registro_tiempo', 'usuario', 'indicador', 'clima'})
                fks = {(f[3], f[2]) for f in c.execute('PRAGMA foreign_key_list(registro_tiempo)')}
                self.assertEqual(fks, {('empleado_id', 'empleado'), ('proyecto_id', 'proyecto')})

    def test_scripts_migracion_existen_y_agregan_estados(self):
        for nombre in ('migracion_unidad4_sqlite.sql', 'migracion_unidad4_mysql.sql'):
            texto = (self.RAIZ / nombre).read_text(encoding='utf-8')
            self.assertIn('estado', texto)
            self.assertIn('motivo_rechazo', texto)


if __name__ == '__main__':
    unittest.main()


class TestFlujoP1(BaseU4):
    """Flujo P1 (BPMN_P1): proyecto, asignación y datos antes de guardar; mensaje si falla."""

    def test_validar_acceso_rechaza_proyecto_inexistente(self):
        with self.assertRaisesRegex(ValueError, 'El proyecto no existe'):
            H.validar_acceso_proyecto(self.ana_sesion, self.ana.id, 9999)

    def test_validar_acceso_rechaza_proyecto_cerrado(self):
        self.proyecto = ProyectoDAO.buscar_por_id(self.proyecto.id)
        self.proyecto.cerrar(HOY)
        ProyectoDAO.actualizar(self.proyecto)
        with self.assertRaisesRegex(ValueError, 'El proyecto está cerrado'):
            H.validar_acceso_proyecto(self.ana_sesion, self.ana.id, self.proyecto.id)

    def test_validar_acceso_rechaza_empleado_no_asignado(self):
        otro = ProyectoDAO.insertar(Proyecto('Otro', 'Sin asignar', FECHA))
        with self.assertRaisesRegex(ValueError, 'no está asignado'):
            H.validar_acceso_proyecto(self.ana_sesion, self.ana.id, otro.id)

    def test_validar_acceso_ok_devuelve_empleado_y_proyecto(self):
        empleado, proyecto = H.validar_acceso_proyecto(self.ana_sesion, self.ana.id, self.proyecto.id)
        self.assertEqual(empleado.id, self.ana.id)
        self.assertEqual(proyecto.id, self.proyecto.id)

    def test_fallo_de_guardado_muestra_mensaje_sin_detalles(self):
        original = RegistroTiempoDAO.insertar

        def falla(_registro):
            raise sqlite3.OperationalError('disk I/O error detalle interno')

        RegistroTiempoDAO.insertar = staticmethod(falla)
        try:
            with self.assertRaises(RuntimeError) as contexto:
                self.registrar()
        finally:
            RegistroTiempoDAO.insertar = original
        self.assertEqual(str(contexto.exception), H.MSG_NO_GUARDADO)
        self.assertNotIn('interno', str(contexto.exception))
        self.assertEqual(RegistroTiempoDAO.listar_por_empleado(self.ana.id), [])
