"""Reglas de la Unidad 4: estados de registros de tiempo y cierre de proyectos.

Cada función recibe el usuario de la sesión y comprueba el permiso antes de
tocar la base de datos. La presentación solo llama a estas funciones.
"""
from datetime import date

from dominio.registro_tiempo import RegistroTiempo
from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_admin, exigir_sesion

MSG_PROYECTO_CERRADO = "El proyecto está cerrado: no admite cambios en sus registros."
MSG_NO_ASIGNADO = "El empleado no está asignado al proyecto."
MSG_APROBADO = "Los registros aprobados no se pueden editar."
MSG_SOLO_RECHAZADOS = "Solo puedes corregir registros rechazados."


def _es_admin(usuario):
    return usuario.rol == "admin"


def _proyecto_activo(id_proyecto):
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        raise ValueError("El proyecto no existe.")
    if proyecto.esta_cerrado():
        raise ValueError(MSG_PROYECTO_CERRADO)
    return proyecto


def _registro_existente(id_registro):
    registro = RegistroTiempoDAO.buscar_por_id(id_registro)
    if registro is None:
        raise ValueError("No existe registro de tiempo con ese ID.")
    return registro


def _exigir_propietario_o_admin(usuario, registro):
    if not _es_admin(usuario) and registro.empleado.id != usuario.empleado_id:
        raise PermissionError("Solo puedes operar sobre tus propios registros.")


# --- Empleado ---------------------------------------------------------------

MSG_NO_GUARDADO = "No se pudo guardar el registro. No se confirma éxito."


def validar_acceso_proyecto(usuario, id_empleado, id_proyecto):
    """Primer paso del flujo P1: el proyecto existe, está activo y el empleado está asignado.

    Se llama antes de pedir fecha, horas y tarea. Devuelve el proyecto y el empleado.
    """
    exigir_sesion(usuario)
    if not _es_admin(usuario) and id_empleado != usuario.empleado_id:
        raise PermissionError("Solo puedes registrar tus propias horas.")
    empleado = EmpleadoDAO.buscar_por_id(id_empleado)
    if empleado is None:
        raise ValueError("El empleado no existe.")
    proyecto = _proyecto_activo(id_proyecto)
    if not EmpleadoProyectoDAO.existe_asignacion(id_empleado, id_proyecto):
        raise ValueError(MSG_NO_ASIGNADO)
    return empleado, proyecto


def registrar_horas(usuario, id_empleado, id_proyecto, fecha, horas, tarea):
    empleado, proyecto = validar_acceso_proyecto(usuario, id_empleado, id_proyecto)

    registro = RegistroTiempo(fecha, horas, tarea)
    if not registro.registrarTiempo(fecha, horas, tarea, empleado, proyecto):
        raise ValueError("Datos de registro no válidos.")
    # Todo registro nuevo entra como pendiente (estado por defecto).
    try:
        return RegistroTiempoDAO.insertar(registro)
    except Exception:
        # RNF06: no se muestran detalles internos de la base al usuario.
        raise RuntimeError(MSG_NO_GUARDADO)


def mis_registros(usuario):
    exigir_sesion(usuario)
    return RegistroTiempoDAO.listar_por_empleado(usuario.empleado_id)


def corregir_mi_registro(usuario, id_registro, fecha, horas, tarea):
    exigir_sesion(usuario)
    registro = _registro_existente(id_registro)
    _exigir_propietario_o_admin(usuario, registro)
    _proyecto_activo(registro.proyecto.id)
    if registro.estado == "aprobado":
        raise PermissionError(MSG_APROBADO)
    if registro.estado != "rechazado":
        raise ValueError(MSG_SOLO_RECHAZADOS)

    registro.corregir_y_reenviar(fecha, horas, tarea)
    RegistroTiempoDAO.actualizar(registro)
    return registro


# --- Administrador: revisión, cierre y resumen --------------------------------

def listar_pendientes(usuario):
    exigir_admin(usuario)
    return RegistroTiempoDAO.listar_por_estado("pendiente")


def revisar_registro(usuario, id_registro, aprobar, motivo=None, hoy=None):
    exigir_admin(usuario)
    hoy = hoy or date.today()
    registro = _registro_existente(id_registro)
    _proyecto_activo(registro.proyecto.id)

    if aprobar:
        registro.marcar_aprobado(usuario.nombre_usuario, hoy)
    else:
        if not RegistroTiempo.validarMotivo(motivo):
            raise ValueError("Un rechazo necesita motivo (máximo 500 caracteres).")
        registro.marcar_rechazado(usuario.nombre_usuario, motivo, hoy)
    RegistroTiempoDAO.actualizar(registro)
    return registro


def modificar_registro_admin(usuario, id_registro, fecha=None, horas=None, tarea=None):
    exigir_admin(usuario)
    registro = _registro_existente(id_registro)
    _proyecto_activo(registro.proyecto.id)
    if fecha is not None and not registro.cambiarFecha(fecha):
        raise ValueError("Fecha no válida.")
    if horas is not None and not registro.cambiarHorasTrabajadas(horas):
        raise ValueError("Las horas deben ser mayores que cero.")
    if tarea is not None and not registro.cambiarDescripcionTarea(tarea):
        raise ValueError("La tarea es obligatoria.")
    RegistroTiempoDAO.actualizar(registro)
    return registro


def eliminar_registro_admin(usuario, id_registro):
    exigir_admin(usuario)
    registro = _registro_existente(id_registro)
    _proyecto_activo(registro.proyecto.id)
    return RegistroTiempoDAO.eliminar(id_registro)


def resumen_proyecto(usuario, id_proyecto):
    """Suma solo horas aprobadas por empleado y el total del proyecto."""
    exigir_admin(usuario)
    if ProyectoDAO.buscar_por_id(id_proyecto) is None:
        raise ValueError("El proyecto no existe.")
    filas = []
    total = 0.0
    for id_empleado, horas in RegistroTiempoDAO.horas_aprobadas_por_empleado(id_proyecto):
        empleado = EmpleadoDAO.buscar_por_id(id_empleado)
        nombre = empleado.nombre if empleado else str(id_empleado)
        filas.append((id_empleado, nombre, horas))
        total += horas
    return {"filas": filas, "total": total}


def cerrar_proyecto(usuario, id_proyecto, hoy=None):
    exigir_admin(usuario)
    hoy = hoy or date.today()
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        raise ValueError("El proyecto no existe.")
    if proyecto.esta_cerrado():
        raise ValueError("El proyecto ya está cerrado.")
    pendientes = RegistroTiempoDAO.contar_pendientes(id_proyecto)
    if pendientes > 0:
        raise ValueError(f"No se puede cerrar: hay {pendientes} registro(s) pendiente(s).")
    proyecto.cerrar(hoy)
    ProyectoDAO.actualizar(proyecto)
    return proyecto
