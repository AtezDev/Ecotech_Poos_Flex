
import os
from datetime import date

from dominio.departamento import Departamento
from dominio.empleado import Empleado

from persistencia.conexion import abrir_conexion, obtener_motor
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.usuario_dao import UsuarioDAO

from servicios.autenticacion import crear_cuenta


DEPARTAMENTOS = [
    ("Soporte", "ana.torres@ecotech.cl"),
    ("Desarrollo", "maria.perez@ecotech.cl"),
]

EMPLEADOS = [
    ("Ana Torres", "Av. del Mar 100, La Serena", "+56911110001",
     "ana.torres@ecotech.cl", date(2026, 3, 2), 950000, "Soporte"),

    ("Luis Soto", "Calle Prat 250, La Serena", "+56911110002",
     "luis.soto@ecotech.cl", date(2026, 4, 6), 880000, "Soporte"),

    ("María Pérez", "Los Carrera 45, Coquimbo", "+56911110003",
     "maria.perez@ecotech.cl", date(2026, 5, 4), 1100000, "Desarrollo"),
]

USUARIO_ADMIN = "admin"


def obtener_clave_admin_inicial():
    clave = os.getenv("ADMIN_PASSWORD")

    if not clave:
        raise ValueError(
            "Falta ADMIN_PASSWORD en tu archivo .env para crear el administrador."
        )

    return clave


def buscar_id_departamento(nombre):
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        cursor.execute(
            f"SELECT id FROM departamento WHERE nombre = {marcador}",
            (nombre,)
        )
        fila = cursor.fetchone()
    finally:
        conexion.close()

    if fila is None:
        return None

    return fila[0]


def buscar_id_empleado(correo):
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        cursor.execute(
            f"SELECT id FROM empleado WHERE correo = {marcador}",
            (correo,)
        )
        fila = cursor.fetchone()
    finally:
        conexion.close()

    if fila is None:
        return None

    return fila[0]


def asegurar_admin_inicial():
    # No modificar una cuenta admin que ya exista.
    if UsuarioDAO.buscar_por_nombre(USUARIO_ADMIN) is not None:
        return False

    empleados = EmpleadoDAO.listar()

    for empleado in empleados:
        cuenta = UsuarioDAO.buscar_por_empleado_id(empleado.id)

        if cuenta is None:
            clave = obtener_clave_admin_inicial()
            crear_cuenta(
                empleado.id,
                USUARIO_ADMIN,
                clave,
                rol="admin"
            )
            return True

    return False


# Cuentas de demostración para empleados (guía Unidad 4: un admin y dos empleados).
# La clave sale de DEMO_EMPLEADO_PASSWORD en .env: nunca se escribe en el código.
CUENTAS_EMPLEADO_DEMO = [
    ("ana", "ana.torres@ecotech.cl"),
    ("luis", "luis.soto@ecotech.cl"),
]


def asegurar_cuentas_empleado_demo():
    clave = os.getenv("DEMO_EMPLEADO_PASSWORD")
    if not clave:
        return 0

    creadas = 0
    for nombre_usuario, correo in CUENTAS_EMPLEADO_DEMO:
        if UsuarioDAO.buscar_por_nombre(nombre_usuario) is not None:
            continue
        id_empleado = buscar_id_empleado(correo)
        if id_empleado is None:
            continue
        if UsuarioDAO.buscar_por_empleado_id(id_empleado) is not None:
            continue
        crear_cuenta(id_empleado, nombre_usuario, clave, rol="empleado")
        creadas += 1
    return creadas


def cargar_semillas():
    empleados_nuevos = []
    departamentos_nuevos = 0

    for nombre, direccion, telefono, correo, fecha, salario, nombre_dep in EMPLEADOS:
        if buscar_id_empleado(correo) is None:
            empleado = Empleado(
                nombre, direccion, telefono, correo, fecha, salario
            )
            EmpleadoDAO.insertar(empleado)
            empleados_nuevos.append((empleado, nombre_dep))

    for nombre, correo_gerente in DEPARTAMENTOS:
        if buscar_id_departamento(nombre) is None:
            gerente = None
            id_gerente = buscar_id_empleado(correo_gerente)

            if id_gerente is not None:
                gerente = EmpleadoDAO.buscar_por_id(id_gerente)

            DepartamentoDAO.insertar(
                Departamento(nombre, gerente)
            )
            departamentos_nuevos += 1

    for empleado, nombre_dep in empleados_nuevos:
        id_departamento = buscar_id_departamento(nombre_dep)
        departamento = DepartamentoDAO.buscar_por_id(id_departamento)

        if departamento is not None:
            departamento.agregar_empleado(empleado)
            EmpleadoDAO.actualizar_departamento(empleado)


    asegurar_cuentas_empleado_demo()
    return departamentos_nuevos, len(empleados_nuevos)
