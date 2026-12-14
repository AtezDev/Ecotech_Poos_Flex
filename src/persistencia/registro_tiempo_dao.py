from datetime import date
from dominio.registro_tiempo import RegistroTiempo
from persistencia.conexion import abrir_conexion, obtener_motor
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.empleado_proyecto_dao import EmpleadoProyectoDAO
from persistencia.proyecto_dao import ProyectoDAO

COLUMNAS = ("id, fecha, horas_trabajadas, descripcion_tarea, empleado_id, proyecto_id, "
            "estado, motivo_rechazo, revisado_por, fecha_revision")


def _marcador():
    return "?" if obtener_motor() == "sqlite" else "%s"


def _fecha_o_none(valor):
    return None if valor is None else date.fromisoformat(str(valor))


class RegistroTiempoDAO:
    @staticmethod
    def insertar(registro):
        if registro.empleado is None or registro.proyecto is None:
            raise ValueError("El registro necesita un empleado y un proyecto.")
        if registro.empleado.id is None or registro.proyecto.id is None:
            raise ValueError("Primero debes guardar el empleado y el proyecto.")
        if registro.id is not None:
            raise ValueError("Este registro ya fue guardado.")

        # Sin FK compuesta, la asignación se valida aquí y en el servicio.
        if not EmpleadoProyectoDAO.existe_asignacion(registro.empleado.id, registro.proyecto.id):
            raise ValueError("El empleado no está asignado al proyecto.")

        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            m = _marcador()
            sql = ("INSERT INTO registro_tiempo "
                   "(fecha, horas_trabajadas, descripcion_tarea, empleado_id, proyecto_id, "
                   "estado, motivo_rechazo, revisado_por, fecha_revision) "
                   f"VALUES ({m}, {m}, {m}, {m}, {m}, {m}, {m}, {m}, {m})")
            valores = (registro.fecha.isoformat(), registro.horasTrabajadas,
                       registro.descripcionTarea, registro.empleado.id,
                       registro.proyecto.id, registro.estado, registro.motivo_rechazo,
                       registro.revisado_por,
                       registro.fecha_revision.isoformat() if registro.fecha_revision else None)
            cursor.execute(sql, valores)
            nuevo_id = cursor.lastrowid
            conexion.commit()
            registro.id = nuevo_id
            return registro
        finally:
            conexion.close()

    @staticmethod
    def reconstruir(fila):
        (id_registro, fecha, horas, tarea, id_empleado, id_proyecto,
         estado, motivo, revisor, fecha_revision) = fila
        registro = RegistroTiempo(date.fromisoformat(str(fecha)), float(horas), tarea,
                                  id=id_registro, estado=estado, motivo_rechazo=motivo,
                                  revisado_por=revisor,
                                  fecha_revision=_fecha_o_none(fecha_revision))
        registro.empleado = EmpleadoDAO.buscar_por_id(id_empleado)
        registro.proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
        return registro

    @staticmethod
    def _consultar(sql, parametros=()):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, parametros)
            return cursor.fetchall()
        finally:
            conexion.close()

    @staticmethod
    def listar():
        filas = RegistroTiempoDAO._consultar(
            f"SELECT {COLUMNAS} FROM registro_tiempo ORDER BY id")
        return [RegistroTiempoDAO.reconstruir(fila) for fila in filas]

    @staticmethod
    def listar_por_estado(estado):
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            f"SELECT {COLUMNAS} FROM registro_tiempo WHERE estado = {m} ORDER BY id",
            (estado,))
        return [RegistroTiempoDAO.reconstruir(fila) for fila in filas]

    @staticmethod
    def listar_por_empleado(id_empleado):
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            f"SELECT {COLUMNAS} FROM registro_tiempo WHERE empleado_id = {m} ORDER BY id",
            (id_empleado,))
        return [RegistroTiempoDAO.reconstruir(fila) for fila in filas]

    @staticmethod
    def listar_por_proyecto(id_proyecto):
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            f"SELECT {COLUMNAS} FROM registro_tiempo WHERE proyecto_id = {m} ORDER BY id",
            (id_proyecto,))
        return [RegistroTiempoDAO.reconstruir(fila) for fila in filas]

    @staticmethod
    def contar_pendientes(id_proyecto):
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            "SELECT COUNT(*) FROM registro_tiempo "
            f"WHERE proyecto_id = {m} AND estado = 'pendiente'", (id_proyecto,))
        return int(filas[0][0])

    @staticmethod
    def horas_aprobadas_por_empleado(id_proyecto):
        # Solo cuentan los registros aprobados; rechazados y pendientes no suman.
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            "SELECT empleado_id, SUM(horas_trabajadas) FROM registro_tiempo "
            f"WHERE proyecto_id = {m} AND estado = 'aprobado' "
            "GROUP BY empleado_id ORDER BY empleado_id", (id_proyecto,))
        return [(fila[0], float(fila[1])) for fila in filas]

    @staticmethod
    def buscar_por_id(id_registro):
        m = _marcador()
        filas = RegistroTiempoDAO._consultar(
            f"SELECT {COLUMNAS} FROM registro_tiempo WHERE id = {m}", (id_registro,))
        if not filas:
            return None
        return RegistroTiempoDAO.reconstruir(filas[0])

    @staticmethod
    def _ejecutar(sql, valores):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, valores)
            filas = cursor.rowcount
            conexion.commit()
            return filas
        finally:
            conexion.close()

    @staticmethod
    def actualizar(registro):
        """Guarda fecha, horas, tarea y todo el estado de revisión."""
        if registro.id is None:
            raise ValueError("Primero debes guardar el registro.")
        m = _marcador()
        sql = (f"UPDATE registro_tiempo SET fecha = {m}, horas_trabajadas = {m}, "
               f"descripcion_tarea = {m}, estado = {m}, motivo_rechazo = {m}, "
               f"revisado_por = {m}, fecha_revision = {m} WHERE id = {m}")
        valores = (registro.fecha.isoformat(), registro.horasTrabajadas,
                   registro.descripcionTarea, registro.estado, registro.motivo_rechazo,
                   registro.revisado_por,
                   registro.fecha_revision.isoformat() if registro.fecha_revision else None,
                   registro.id)
        return RegistroTiempoDAO._ejecutar(sql, valores)

    @staticmethod
    def eliminar(id_registro):
        m = _marcador()
        return RegistroTiempoDAO._ejecutar(
            f"DELETE FROM registro_tiempo WHERE id = {m}", (id_registro,))
