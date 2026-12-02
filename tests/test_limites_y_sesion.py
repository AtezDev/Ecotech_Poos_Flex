import contextlib
import io
import sqlite3
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

import main as programa
from dominio.departamento import Departamento
from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo
from presentacion.menu_comun import validar_nombre_corto, validar_texto_largo
from presentacion.menu_empleado import tipos_error_datos


def empleado_con(fecha):
    return Empleado('Ana', 'La Serena', '+56912345678', 'ana@ecotech.cl', fecha, 950000)


class TestLimitesDeTexto(unittest.TestCase):
    def test_01_departamento_acepta_100_y_rechaza_101(self):
        self.assertIsNotNone(Departamento('a' * 100))
        with self.assertRaises(ValueError):
            Departamento('a' * 101)

    def test_02_departamento_cambiar_nombre_respeta_limite(self):
        depto = Departamento('Ventas')
        self.assertFalse(depto.cambiarNombre('a' * 101))
        self.assertEqual(depto.obtenerNombre(), 'Ventas')

    def test_03_menu_nombre_corto_rechaza_mas_de_100(self):
        self.assertEqual(validar_nombre_corto('  Ventas  '), 'Ventas')
        with self.assertRaises(ValueError):
            validar_nombre_corto('a' * 101)

    def test_04_proyecto_nombre_y_descripcion_tienen_limite(self):
        hoy = date(2026, 12, 1)
        with self.assertRaises(ValueError):
            Proyecto('a' * 101, 'desc', hoy)
        with self.assertRaises(ValueError):
            Proyecto('Nombre', 'a' * 501, hoy)
        self.assertIsNotNone(Proyecto('a' * 100, 'a' * 500, hoy))

    def test_05_registro_tarea_tiene_limite(self):
        with self.assertRaises(ValueError):
            RegistroTiempo(date(2026, 12, 1), 2, 'a' * 501)
        registro = RegistroTiempo(date(2026, 12, 1), 2, 'Tarea')
        self.assertFalse(registro.cambiarDescripcionTarea('a' * 501))
        self.assertEqual(registro.obtenerDescripcionTarea(), 'Tarea')

    def test_06_menu_texto_largo_rechaza_mas_de_500(self):
        self.assertEqual(validar_texto_largo('x' * 500), 'x' * 500)
        with self.assertRaises(ValueError):
            validar_texto_largo('x' * 501)


class TestRangoDeFechaContrato(unittest.TestCase):
    def test_01_rechaza_anios_antes_de_2000(self):
        with self.assertRaises(ValueError):
            empleado_con(date(1000, 10, 10))
        with self.assertRaises(ValueError):
            empleado_con(date(1999, 12, 31))

    def test_02_acepta_desde_2000_y_hasta_hoy(self):
        self.assertIsNotNone(empleado_con(date(2000, 1, 1)))
        self.assertIsNotNone(empleado_con(date.today()))

    def test_03_rechaza_fecha_futura(self):
        with self.assertRaises(ValueError):
            empleado_con(date.today() + timedelta(days=1))


class TestErrorDeDatos(unittest.TestCase):
    def test_01_tipo_de_error_es_el_del_motor_activo(self):
        with mock.patch.dict('os.environ', {'DB_ENGINE': 'sqlite'}):
            self.assertIs(tipos_error_datos(), sqlite3.DataError)


class TestCerrarSesion(unittest.TestCase):
    def test_01_cerrar_sesion_vuelve_al_acceso_sin_cerrar_programa(self):
        usuario = mock.Mock(nombre_usuario='ana')
        with mock.patch('main.crear_tablas'), \
                mock.patch('main.menu_acceso', side_effect=[usuario, None]) as acceso, \
                mock.patch('main.mostrar_empleado_vinculado', return_value=True), \
                mock.patch('main.menu_principal') as principal, \
                mock.patch('sys.argv', ['main.py']), \
                contextlib.redirect_stdout(io.StringIO()):
            programa.main()
        self.assertEqual(acceso.call_count, 2)
        principal.assert_called_once_with(usuario)

    def test_02_error_de_datos_no_tumba_el_programa(self):
        usuario = mock.Mock(nombre_usuario='ana')
        salida = io.StringIO()
        with mock.patch('main.crear_tablas'), \
                mock.patch('main.menu_acceso', side_effect=[usuario, None]), \
                mock.patch('main.mostrar_empleado_vinculado', return_value=True), \
                mock.patch('main.menu_principal', side_effect=sqlite3.DataError('largo')), \
                mock.patch('sys.argv', ['main.py']), \
                contextlib.redirect_stdout(salida):
            programa.main()
        self.assertIn('demasiado largo', salida.getvalue())


if __name__ == '__main__':
    unittest.main()
