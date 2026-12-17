from dominio.registro_tiempo import RegistroTiempo
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from presentacion.menu_comun import (eliminar_con_confirmacion, validar_horas,
                                     validar_texto_obligatorio)
from presentacion.menu_empleado import (solicitar, solicitar_fecha,
                                        solicitar_id_de, tipos_errores_bd)
from presentacion.menu_horas import describir_con_estado, menu_revision
from servicios import horas as servicio


def describir(registro):
    return f"{describir_con_estado(registro)} | Empleado: {registro.empleado.id}"


def crear_registro(usuario=None):
    id_empleado = solicitar_id_de("empleado")
    id_proyecto = solicitar_id_de("proyecto")
    IntegrityError, OperationalError = tipos_errores_bd()
    fecha = solicitar("Fecha (AAAA-MM-DD)", solicitar_fecha)
    horas = solicitar("Horas", validar_horas)
    tarea = solicitar("Tarea", validar_texto_obligatorio)
    if usuario is not None:
        # Con sesión, las reglas (asignación, proyecto abierto, permisos) viven en el servicio.
        try:
            registro = servicio.registrar_horas(usuario, id_empleado, id_proyecto,
                                                fecha, horas, tarea)
        except (ValueError, PermissionError) as error:
            print(f"No se pudo registrar: {error}")
        except OperationalError:
            print("No se pudo conectar o completar el registro.")
        else:
            print(f"Registro de tiempo guardado. ID: {registro.id} (estado: pendiente)")
        return
    try:
        empleado = EmpleadoDAO.buscar_por_id(id_empleado)
        proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
        if empleado is None or proyecto is None:
            print("El empleado o el proyecto no existe.")
            return
        registro = RegistroTiempo(fecha, horas, tarea)
        registro.registrarTiempo(fecha, horas, tarea, empleado, proyecto)
        RegistroTiempoDAO.insertar(registro)
    except ValueError as error:
        print(f"No se pudo registrar: {error}")
    except IntegrityError:
        print("No se pudo registrar: revisa las restricciones de la BD.")
    except OperationalError:
        print("No se pudo conectar o completar el registro.")
    else:
        print(f"Registro de tiempo guardado. ID: {registro.id}")


def listar_registros():
    _, OperationalError = tipos_errores_bd()
    try:
        registros = RegistroTiempoDAO.listar()
    except OperationalError:
        print("No se pudo consultar la base de datos.")
    else:
        if not registros:
            print("Todavía no hay registros de tiempo.")
        for registro in registros:
            print(describir(registro))


def buscar_registro():
    id_registro = solicitar_id_de("registro de tiempo")
    _, OperationalError = tipos_errores_bd()
    try:
        registro = RegistroTiempoDAO.buscar_por_id(id_registro)
    except OperationalError:
        print("No se pudo consultar la base de datos.")
    else:
        if registro is None:
            print("No existe registro de tiempo con ese ID.")
        else:
            print(describir(registro))


def _actualizar_campo(id_registro, usuario, campo, pedir, mensaje):
    """Actualiza un campo. Con sesión usa el servicio (bloquea proyectos cerrados)."""
    IntegrityError, OperationalError = tipos_errores_bd()
    try:
        registro = RegistroTiempoDAO.buscar_por_id(id_registro)
        if registro is None:
            print("No existe registro de tiempo con ese ID.")
            return
        nuevo = pedir()
        if usuario is not None:
            servicio.modificar_registro_admin(usuario, id_registro, **{campo: nuevo})
            print(f"{mensaje} actualizado correctamente.")
            return
        if campo == "fecha":
            cambio = registro.cambiarFecha(nuevo)
        elif campo == "horas":
            cambio = registro.cambiarHorasTrabajadas(nuevo)
        else:
            cambio = registro.cambiarDescripcionTarea(nuevo)
        if not cambio:
            print("Valor no válido; no hubo cambios.")
            return
        filas = RegistroTiempoDAO.actualizar(registro)
    except (ValueError, PermissionError) as error:
        print(f"No se pudo actualizar: {error}")
    except IntegrityError:
        print("No se pudo actualizar: revisa las restricciones de la BD.")
    except OperationalError:
        print("No se pudo completar la actualización.")
    else:
        if filas == 1:
            print(f"{mensaje} actualizado correctamente.")
        else:
            print("No hubo cambios en la BD; consulta el ID otra vez.")


def actualizar_fecha_registro(usuario=None):
    _actualizar_campo(solicitar_id_de("registro de tiempo"), usuario, "fecha",
                      lambda: solicitar("Fecha (AAAA-MM-DD)", solicitar_fecha), "Fecha (AAAA-MM-DD)")


def actualizar_horas_registro(usuario=None):
    _actualizar_campo(solicitar_id_de("registro de tiempo"), usuario, "horas",
                      lambda: solicitar("Horas", validar_horas), "Horas")


def actualizar_tarea_registro(usuario=None):
    _actualizar_campo(solicitar_id_de("registro de tiempo"), usuario, "tarea",
                      lambda: solicitar("Tarea", validar_texto_obligatorio), "Tarea")


def eliminar_registro(usuario=None):
    if usuario is None:
        eliminar_con_confirmacion("registro de tiempo", RegistroTiempoDAO.buscar_por_id,
                                  RegistroTiempoDAO.eliminar)
    else:
        eliminar_con_confirmacion("registro de tiempo", RegistroTiempoDAO.buscar_por_id,
                                  lambda id_r: servicio.eliminar_registro_admin(usuario, id_r))


def menu_registros_tiempo(usuario=None):
    while True:
        print("\n--- ECOTECH: REGISTROS DE TIEMPO ---")
        print("1. Registrar\n2. Listar\n3. Buscar por ID")
        print("4. Actualizar fecha\n5. Actualizar horas\n6. Actualizar tarea")
        print("7. Eliminar")
        if usuario is not None:
            print("8. Revisión y cierre de proyectos")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            crear_registro(usuario)
        elif opcion == "2":
            listar_registros()
        elif opcion == "3":
            buscar_registro()
        elif opcion == "4":
            actualizar_fecha_registro(usuario)
        elif opcion == "5":
            actualizar_horas_registro(usuario)
        elif opcion == "6":
            actualizar_tarea_registro(usuario)
        elif opcion == "7":
            eliminar_registro(usuario)
        elif opcion == "8" and usuario is not None:
            menu_revision(usuario)
        elif opcion == "0":
            break
        else:
            print("Elige una opción válida.")
