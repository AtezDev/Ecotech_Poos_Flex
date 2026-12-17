"""Humo de la Unidad 4 contra SQLite o MariaDB (mismo flujo, mismas reglas).

Uso (variables de entorno DB_ENGINE, DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD):
  python docs/U4/evidencia/smoke_u4.py preparar   # reinicia tablas y ejecuta el flujo
  python docs/U4/evidencia/smoke_u4.py verificar  # proceso nuevo: comprueba persistencia
"""
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'src'))

from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from dominio.usuario import Usuario
from persistencia.conexion import abrir_conexion, obtener_motor
from persistencia.creacion_bd import crear_tablas
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios import horas as H
from servicios.autenticacion import crear_hash

FECHA = date(2026, 12, 1)
HOY = date(2026, 12, 14)
CLAVE = 'Clave segura de prueba 2026'
resultados = []


def check(caso, obtenido, esperado):
    ok = obtenido == esperado
    resultados.append((caso, ok))
    print(f"[{'OK' if ok else 'FALLA'}] {caso}: obtenido={obtenido!r} esperado={esperado!r}")


def limpiar_mysql():
    if obtener_motor() != 'mysql':
        return
    conexion = abrir_conexion()
    cursor = conexion.cursor()
    cursor.execute('SET FOREIGN_KEY_CHECKS = 0')
    for tabla in ('registro_tiempo', 'empleado_proyecto', 'usuario', 'clima', 'indicador',
                  'departamento', 'empleado', 'proyecto'):
        cursor.execute(f'DROP TABLE IF EXISTS {tabla}')
    cursor.execute('SET FOREIGN_KEY_CHECKS = 1')
    conexion.commit()
    conexion.close()


def preparar():
    limpiar_mysql()
    crear_tablas()
    jefa = EmpleadoDAO.insertar(Empleado('Admin Sistema', 'La Serena', '+56900000000', 'admin@ecotech.cl', FECHA, 1500000))
    ana = EmpleadoDAO.insertar(Empleado('Ana Torres', 'La Serena', '+56912345678', 'ana@ecotech.cl', FECHA, 950000))
    luis = EmpleadoDAO.insertar(Empleado('Luis Soto', 'Coquimbo', '+56987654321', 'luis@ecotech.cl', FECHA, 800000))
    marta = EmpleadoDAO.insertar(Empleado('Marta Díaz', 'Vicuña', '+56911111111', 'marta@ecotech.cl', FECHA, 700000))
    proy = ProyectoDAO.insertar(Proyecto('EcoTech', 'Gestión', FECHA))
    EmpleadoProyectoDAO.asignar(ana, proy)
    EmpleadoProyectoDAO.asignar(luis, proy)
    admin = UsuarioDAO.insertar(Usuario('admin', crear_hash(CLAVE), jefa.id, rol='admin'))
    ana_s = UsuarioDAO.insertar(Usuario('ana', crear_hash(CLAVE), ana.id, rol='empleado'))
    luis_s = UsuarioDAO.insertar(Usuario('luis', crear_hash(CLAVE), luis.id, rol='empleado'))
    marta_s = UsuarioDAO.insertar(Usuario('marta', crear_hash(CLAVE), marta.id, rol='empleado'))

    # C9: sin asignación no se registra
    try:
        H.registrar_horas(marta_s, marta.id, proy.id, FECHA, 2, 'Diseño')
        check('C9 sin asignación', 'aceptado', 'rechazado')
    except ValueError as e:
        check('C9 sin asignación', str(e), 'El empleado no está asignado al proyecto.')

    a1 = H.registrar_horas(ana_s, ana.id, proy.id, FECHA, 2, 'Diseño')
    a2 = H.registrar_horas(ana_s, ana.id, proy.id, FECHA, 5, 'Pruebas')
    l1 = H.registrar_horas(luis_s, luis.id, proy.id, FECHA, 4, 'Backend')
    check('Estado inicial', a1.estado, 'pendiente')

    # C1: propietario
    try:
        H.corregir_mi_registro(luis_s, a1.id, FECHA, 3, 'Intento')
        check('C1 no propietario', 'aceptado', 'denegado')
    except PermissionError as e:
        check('C1 no propietario', str(e), 'Solo puedes operar sobre tus propios registros.')

    # C2: rechazo y corrección
    H.revisar_registro(admin, a2.id, False, 'Detalle insuficiente', HOY)
    check('C2 rechazo con motivo', RegistroTiempoDAO.buscar_por_id(a2.id).estado, 'rechazado')
    H.corregir_mi_registro(ana_s, a2.id, FECHA, 3, 'Pruebas detalladas')
    g = RegistroTiempoDAO.buscar_por_id(a2.id)
    check('C2 corrección vuelve a pendiente', (g.estado, g.horasTrabajadas), ('pendiente', 3.0))

    # Aprobar a1 y l1, rechazar a2 otra vez para resumen
    H.revisar_registro(admin, a1.id, True, None, HOY)
    H.revisar_registro(admin, l1.id, True, None, HOY)
    H.revisar_registro(admin, a2.id, False, 'Sin evidencia', HOY)

    # C3: aprobado inmutable
    try:
        H.corregir_mi_registro(ana_s, a1.id, FECHA, 9, 'Cambio')
        check('C3 aprobado inmutable', 'aceptado', 'denegado')
    except PermissionError as e:
        check('C3 aprobado inmutable', str(e), 'Los registros aprobados no se pueden editar.')

    # C4: pendientes impiden cierre (a2 rechazado no cuenta; creamos uno pendiente)
    extra = H.registrar_horas(ana_s, ana.id, proy.id, FECHA, 1, 'Documentación')
    try:
        H.cerrar_proyecto(admin, proy.id, HOY)
        check('C4 cierre con pendiente', 'cerrado', 'rechazado')
    except ValueError as e:
        check('C4 cierre con pendiente', str(e), 'No se puede cerrar: hay 1 registro(s) pendiente(s).')
    H.revisar_registro(admin, extra.id, True, None, HOY)

    # C5: resumen solo aprobados
    res = H.resumen_proyecto(admin, proy.id)
    check('C5 resumen aprobados', (res['filas'], res['total']),
          ([(ana.id, 'Ana Torres', 3.0), (luis.id, 'Luis Soto', 4.0)], 7.0))

    # C6: cierre válido y bloqueo
    H.cerrar_proyecto(admin, proy.id, HOY)
    try:
        H.registrar_horas(ana_s, ana.id, proy.id, FECHA, 1, 'Nuevo')
        check('C6 bloqueo tras cierre', 'aceptado', 'denegado')
    except ValueError as e:
        check('C6 bloqueo tras cierre', str(e), 'El proyecto está cerrado: no admite cambios en sus registros.')

    # C7: después del cierre no se corrige un rechazado
    try:
        H.corregir_mi_registro(ana_s, a2.id, FECHA, 3, 'Intento')
        check('C7 corrección tras cierre', 'aceptado', 'denegado')
    except ValueError as e:
        check('C7 corrección tras cierre', str(e), 'El proyecto está cerrado: no admite cambios en sus registros.')

    print(f"Motor: {obtener_motor()}")
    print('Preparación terminada.')


def verificar():
    # C8: proceso nuevo, mismos datos
    registros = {r.id: r for r in RegistroTiempoDAO.listar()}
    rech = [r for r in registros.values() if r.estado == 'rechazado']
    check('C8 estado rechazado persiste', [r.motivo_rechazo for r in rech], ['Sin evidencia'])
    proy = ProyectoDAO.listar()[0]
    check('C8 proyecto cerrado persiste', (proy.estado, proy.fecha_cierre), ('cerrado', HOY))
    check('C8 total aprobado persiste', H.resumen_proyecto(
        UsuarioDAO.buscar_por_nombre('admin') if hasattr(UsuarioDAO, 'buscar_por_nombre') else
        Usuario('admin', 'x', 1, rol='admin'), proy.id)['total'], 7.0)


if __name__ == '__main__':
    fase = sys.argv[1] if len(sys.argv) > 1 else 'preparar'
    preparar() if fase == 'preparar' else verificar()
    fallas = [c for c, ok in resultados if not ok]
    print(f"Total: {len(resultados)} verificaciones, fallas: {len(fallas)}")
    sys.exit(1 if fallas else 0)
