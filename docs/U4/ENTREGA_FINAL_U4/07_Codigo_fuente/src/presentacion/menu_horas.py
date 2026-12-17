"""Menús de la Unidad 4: horas del empleado y revisión del administrador.

Las reglas viven en servicios.horas; aquí solo se pide datos y se muestran mensajes.
"""
from presentacion.menu_comun import confirmar, validar_horas, validar_texto_obligatorio
from presentacion.menu_empleado import solicitar, solicitar_fecha, solicitar_id_de
from servicios import horas as servicio


def describir_con_estado(registro):
    texto = registro.mostrar_datos()
    if registro.estado == "rechazado" and registro.motivo_rechazo:
        texto += f" | Motivo: {registro.motivo_rechazo}"
    if registro.proyecto is not None:
        texto += f" | Proyecto: {registro.proyecto.nombre}"
    return texto


def _mostrar_error(error):
    print(f"No se pudo completar: {error}")


def registrar_mis_horas(usuario):
    # Flujo P1: primero el proyecto (existe, activo y asignado), después los datos.
    id_proyecto = solicitar_id_de("proyecto")
    try:
        servicio.validar_acceso_proyecto(usuario, usuario.empleado_id, id_proyecto)
    except (ValueError, PermissionError) as error:
        _mostrar_error(error)
        return
    fecha = solicitar("Fecha (AAAA-MM-DD)", solicitar_fecha)
    horas = solicitar("Horas", validar_horas)
    tarea = solicitar("Tarea", validar_texto_obligatorio)
    try:
        registro = servicio.registrar_horas(usuario, usuario.empleado_id, id_proyecto,
                                            fecha, horas, tarea)
    except (ValueError, PermissionError, RuntimeError) as error:
        _mostrar_error(error)
    else:
        print(f"Registro enviado para revisión. ID: {registro.id} (estado: pendiente)")


def ver_mis_registros(usuario):
    registros = servicio.mis_registros(usuario)
    if not registros:
        print("Todavía no tienes registros de tiempo.")
    for registro in registros:
        print(describir_con_estado(registro))


def corregir_mi_registro(usuario):
    id_registro = solicitar_id_de("registro de tiempo")
    fecha = solicitar("Fecha (AAAA-MM-DD)", solicitar_fecha)
    horas = solicitar("Horas", validar_horas)
    tarea = solicitar("Tarea", validar_texto_obligatorio)
    try:
        servicio.corregir_mi_registro(usuario, id_registro, fecha, horas, tarea)
    except (ValueError, PermissionError) as error:
        _mostrar_error(error)
    else:
        print("Registro corregido y reenviado: vuelve a estado pendiente.")


def menu_mis_horas(usuario):
    while True:
        print("\n--- MIS HORAS ---")
        print("1. Registrar horas\n2. Ver mis registros y estados")
        print("3. Corregir registro rechazado\n0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            registrar_mis_horas(usuario)
        elif opcion == "2":
            ver_mis_registros(usuario)
        elif opcion == "3":
            corregir_mi_registro(usuario)
        elif opcion == "0":
            break
        else:
            print("Elige una opción entre 0 y 3.")


# --- Administrador ----------------------------------------------------------

def ver_pendientes(usuario):
    try:
        pendientes = servicio.listar_pendientes(usuario)
    except PermissionError as error:
        _mostrar_error(error)
        return
    if not pendientes:
        print("No hay registros pendientes.")
    for registro in pendientes:
        print(describir_con_estado(registro))


def revisar(usuario):
    id_registro = solicitar_id_de("registro de tiempo")
    aprobar = confirmar("¿Aprobar el registro? (n para rechazar)")
    motivo = None
    if not aprobar:
        motivo = solicitar("Motivo del rechazo (máximo 500 caracteres)", validar_texto_obligatorio)
    try:
        registro = servicio.revisar_registro(usuario, id_registro, aprobar, motivo)
    except (ValueError, PermissionError) as error:
        _mostrar_error(error)
    else:
        print(f"Registro {registro.id} marcado como {registro.estado}.")


def mostrar_resumen(usuario):
    id_proyecto = solicitar_id_de("proyecto")
    try:
        resumen = servicio.resumen_proyecto(usuario, id_proyecto)
    except (ValueError, PermissionError) as error:
        _mostrar_error(error)
        return
    print("Resumen de horas aprobadas:")
    if not resumen["filas"]:
        print("  Sin horas aprobadas en este proyecto.")
    for id_empleado, nombre, horas in resumen["filas"]:
        print(f"  Empleado {id_empleado} ({nombre}): {horas} h")
    print(f"  Total aprobado: {resumen['total']} h")


def cerrar(usuario):
    id_proyecto = solicitar_id_de("proyecto")
    try:
        proyecto = servicio.cerrar_proyecto(usuario, id_proyecto)
    except (ValueError, PermissionError) as error:
        _mostrar_error(error)
    else:
        print(f"Proyecto cerrado el {proyecto.fecha_cierre}.")


def menu_revision(usuario):
    while True:
        print("\n--- REVISIÓN Y CIERRE (ADMIN) ---")
        print("1. Ver pendientes\n2. Aprobar o rechazar")
        print("3. Resumen de horas aprobadas\n4. Cerrar proyecto\n0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            ver_pendientes(usuario)
        elif opcion == "2":
            revisar(usuario)
        elif opcion == "3":
            mostrar_resumen(usuario)
        elif opcion == "4":
            cerrar(usuario)
        elif opcion == "0":
            break
        else:
            print("Elige una opción entre 0 y 4.")
