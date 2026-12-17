"""Ejecuta los 18 escenarios de docs/U4/JIRA_ESCENARIOS_CON_CODIGO.md y compara la salida.

Cada escenario corre en una base SQLite vacía y nueva. Uso:
  PYTHONPATH=src python docs/U4/evidencia/verificar_escenarios_jira.py
"""
import contextlib
import io
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'src'))

FECHA = date(2026, 12, 1)
CLAVE = 'Clave segura de prueba 2026'
DOC = RAIZ / 'docs' / 'U4' / 'JIRA_ESCENARIOS_CON_CODIGO.md'


def preparar_entorno(ruta_bd):
    os.environ['DB_ENGINE'] = 'sqlite'
    os.environ['DB_NAME'] = ruta_bd
    from dominio.empleado import Empleado
    from dominio.proyecto import Proyecto
    from dominio.usuario import Usuario
    from persistencia.creacion_bd import crear_tablas
    from persistencia.empleado_dao import EmpleadoDAO
    from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO
    from persistencia.proyecto_dao import ProyectoDAO
    from persistencia.usuario_dao import UsuarioDAO
    from servicios import horas as H
    from servicios.autenticacion import crear_hash

    crear_tablas()
    ana_e = EmpleadoDAO.insertar(Empleado('Ana Torres', 'La Serena', '+56912345678', 'ana@ecotech.cl', FECHA, 950000))
    luis_e = EmpleadoDAO.insertar(Empleado('Luis Soto', 'Coquimbo', '+56987654321', 'luis@ecotech.cl', FECHA, 800000))
    jefa = EmpleadoDAO.insertar(Empleado('Admin Sistema', 'La Serena', '+56900000000', 'admin@ecotech.cl', FECHA, 1500000))
    p1 = ProyectoDAO.insertar(Proyecto('EcoTech', 'Gestión', FECHA))
    ProyectoDAO.insertar(Proyecto('Sin asignar', 'Proyecto 2', FECHA))
    EmpleadoProyectoDAO.asignar(ana_e, p1)
    EmpleadoProyectoDAO.asignar(luis_e, p1)

    def cuenta(emp, nombre, rol):
        return UsuarioDAO.insertar(Usuario(nombre, crear_hash(CLAVE), emp.id, rol=rol))

    return {'date': date, 'H': H, 'FECHA': FECHA,
            'admin': cuenta(jefa, 'admin', 'admin'),
            'ana': cuenta(ana_e, 'ana', 'empleado'),
            'luis': cuenta(luis_e, 'luis', 'empleado')}


def leer_escenarios():
    texto = DOC.read_text(encoding='utf-8')
    partes = re.split(r'^### (HU0\d · Escenario \w+(?: \w+)?)\s*$', texto, flags=re.M)
    escenarios = []
    for i in range(1, len(partes), 2):
        titulo, cuerpo = partes[i], partes[i + 1]
        codigo = re.search(r'```python\n(.*?)```', cuerpo, re.S)
        salida = re.search(r'Salida esperada:\n```\n(.*?)```', cuerpo, re.S)
        escenarios.append((titulo, codigo.group(1), salida.group(1).strip()))
    return escenarios


def main():
    escenarios = leer_escenarios()
    fallas = 0
    for titulo, codigo, esperado in escenarios:
        with tempfile.TemporaryDirectory() as tmp:
            espacio = preparar_entorno(str(Path(tmp) / 'esc.db'))
            buffer = io.StringIO()
            try:
                with contextlib.redirect_stdout(buffer):
                    exec(codigo, espacio)
                obtenido = buffer.getvalue().strip()
                ok = obtenido == esperado
            except Exception as error:  # el escenario no debe lanzar excepciones sin capturar
                obtenido = f'EXCEPCIÓN {type(error).__name__}: {error}'
                ok = False
        print(f"[{'OK' if ok else 'FALLA'}] {titulo}")
        if not ok:
            fallas += 1
            print('  esperado:', esperado.replace('\n', ' / '))
            print('  obtenido:', obtenido.replace('\n', ' / '))
    print(f'{len(escenarios) - fallas}/{len(escenarios)} escenarios OK')
    return 1 if fallas else 0


if __name__ == '__main__':
    sys.exit(main())
