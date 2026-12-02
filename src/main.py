
import sys
from datetime import date

from dominio.empleado import Empleado
from dominio.departamento import Departamento
from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo

from persistencia.creacion_bd import crear_tablas
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO

from presentacion.menu_empleado import listar_empleados, tipos_error_datos, tipos_errores_bd
from presentacion.menu_principal import menu_principal
from presentacion.menu_usuario import (
    menu_acceso,
    mostrar_empleado_vinculado
)


CORREO_DEMO = "ana.demo@ecotech.cl"


def demostrar_relaciones():
    # Demo de clases anteriores. Se ejecuta SOLO con --demo.
    # Conserva Departamento, Proyecto, asociación N:M y RegistroTiempo.
    # Si ya se cargó, no vuelve a insertar nada.

    if EmpleadoDAO.buscar_id_por_correo(CORREO_DEMO) is not None:
        print("La demostración ya está cargada; no se duplicó ningún dato.")
        return

    id_departamento = DepartamentoDAO.buscar_id_por_nombre("Desarrollo")

    if id_departamento is None:
        departamento = Departamento("Desarrollo")
        DepartamentoDAO.insertar(departamento)
    else:
        departamento = DepartamentoDAO.buscar_por_id(id_departamento)

    id_proyecto = ProyectoDAO.buscar_id_por_nombre("EcoTech")

    if id_proyecto is None:
        proyecto = Proyecto(
            "EcoTech",
            "Gestión de empleados",
            date(2026, 11, 10)
        )
        ProyectoDAO.insertar(proyecto)
    else:
        proyecto = ProyectoDAO.buscar_por_id(id_proyecto)

    empleado = Empleado(
        "Ana Torres",
        "La Serena",
        "+56912345678",
        CORREO_DEMO,
        date(2026, 11, 10),
        950000
    )

    departamento.agregar_empleado(empleado)
    EmpleadoDAO.insertar(empleado, departamento)

    print("Departamento:", departamento.mostrar_datos())
    print("Proyecto:", proyecto.mostrar_datos())
    print("Empleado:", empleado.mostrar_datos())

    empleado.asignarAProyecto(proyecto)

    guardada = EmpleadoProyectoDAO.asignar(empleado, proyecto)

    print("Asignación Empleado-Proyecto:", guardada)
    print(
        "Proyectos del empleado:",
        EmpleadoProyectoDAO.listar_por_empleado(empleado.id)
    )
    print(
        "Empleados del proyecto:",
        EmpleadoProyectoDAO.listar_por_proyecto(proyecto.id)
    )

    registro = RegistroTiempo(
        date(2026, 11, 10),
        3.5,
        "Diseño del sistema"
    )

    registro.registrarTiempo(
        registro.fecha,
        registro.horasTrabajadas,
        registro.descripcionTarea,
        empleado,
        proyecto
    )

    RegistroTiempoDAO.insertar(registro)

    print("Registro:", registro.mostrar_datos())

    encontrado = EmpleadoDAO.buscar_por_id(empleado.id)

    print(
        "Buscar existente:",
        encontrado.mostrar_datos() if encontrado else None
    )
    print(
        "Buscar inexistente:",
        EmpleadoDAO.buscar_por_id(-1)
    )


def ejecutar_aplicacion():
    # Cerrar sesión vuelve a menu_acceso(); solo la opción 0 de acceso termina el programa.
    DataError = tipos_error_datos()

    while True:
        usuario_actual = menu_acceso()

        if usuario_actual is None:
            return

        print(f"Sesión: {usuario_actual.nombre_usuario}")

        if not mostrar_empleado_vinculado(usuario_actual):
            continue

        try:
            menu_principal(usuario_actual)
        except DataError:
            # Red de seguridad: la validación ya limita el largo, pero si algo llega
            # más largo que la columna, se avisa y se vuelve al acceso sin caer.
            print("Un dato es demasiado largo para la base. Vuelve a iniciar sesión e intenta con un texto más corto.")


def main():
    # main.py coordina: no hace validaciones de nombre
    # ni escribe instrucciones SQL.

    if len(sys.argv) > 2 or (
        len(sys.argv) == 2
        and sys.argv[1] not in ("--demo", "--listar")
    ):
        print("Uso: python src/main.py [--demo | --listar]")
        return

    IntegrityError, OperationalError = tipos_errores_bd()

    try:
        crear_tablas()

    except ValueError as error:
        print("No se pudo preparar la base: revisa ADMIN_PASSWORD y DB_* en .env.")
        return

    except (IntegrityError, OperationalError) as error:
        print("No se pudo preparar la base de datos. Revisa la configuración en .env.")
        return

    if len(sys.argv) == 2 and sys.argv[1] == "--demo":
        demostrar_relaciones()

    elif len(sys.argv) == 2 and sys.argv[1] == "--listar":
        listar_empleados()

    else:
        ejecutar_aplicacion()


if __name__ == "__main__":
    main()
