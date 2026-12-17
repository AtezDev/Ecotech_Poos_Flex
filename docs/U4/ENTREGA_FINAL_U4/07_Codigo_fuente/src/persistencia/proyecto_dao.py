from datetime import date
from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_motor


class ProyectoDAO:
    @staticmethod
    def insertar(proyecto):
        if proyecto.id is not None:
            raise ValueError("Este proyecto ya fue guardado.")

        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            marcador = "?" if obtener_motor() == "sqlite" else "%s"
            sql = ("INSERT INTO proyecto (nombre, descripcion, fecha_inicio, estado, fecha_cierre) "
                   f"VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador})")
            valores = (proyecto.nombre, proyecto.descripcion, proyecto.fechaInicio.isoformat(),
                       proyecto.estado,
                       proyecto.fecha_cierre.isoformat() if proyecto.fecha_cierre else None)
            cursor.execute(sql, valores)
            nuevo_id = cursor.lastrowid
            conexion.commit()
            proyecto.id = nuevo_id
            return proyecto
        finally:
            conexion.close()

    @staticmethod
    def listar():
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute("SELECT id, nombre, descripcion, fecha_inicio, estado, fecha_cierre "
                           "FROM proyecto ORDER BY id")
            filas = cursor.fetchall()
        finally:
            conexion.close()
        return [ProyectoDAO._reconstruir(fila) for fila in filas]

    @staticmethod
    def _reconstruir(fila):
        id_proyecto, nombre, descripcion, fecha, estado, cierre = fila
        return Proyecto(nombre, descripcion, date.fromisoformat(str(fecha)), id=id_proyecto,
                        estado=estado,
                        fecha_cierre=date.fromisoformat(str(cierre)) if cierre else None)

    @staticmethod
    def buscar_id_por_nombre(nombre):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            marcador = "?" if obtener_motor() == "sqlite" else "%s"
            cursor.execute(
                f"SELECT id FROM proyecto WHERE nombre = {marcador}",
                (nombre,)
            )
            fila = cursor.fetchone()
        finally:
            conexion.close()
        if fila is None:
            return None
        return fila[0]

    @staticmethod
    def buscar_por_id(id_proyecto):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            marcador = "?" if obtener_motor() == "sqlite" else "%s"
            sql = ("SELECT id, nombre, descripcion, fecha_inicio, estado, fecha_cierre "
                   f"FROM proyecto WHERE id = {marcador}")
            cursor.execute(sql, (id_proyecto,))
            fila = cursor.fetchone()
        finally:
            conexion.close()
        if fila is None:
            return None
        return ProyectoDAO._reconstruir(fila)

    @staticmethod
    def actualizar(proyecto):
        if proyecto.id is None:
            raise ValueError("Primero debes guardar el proyecto.")
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            marcador = "?" if obtener_motor() == "sqlite" else "%s"
            sql = (f"UPDATE proyecto SET nombre = {marcador}, descripcion = {marcador}, "
                   f"fecha_inicio = {marcador}, estado = {marcador}, fecha_cierre = {marcador} "
                   f"WHERE id = {marcador}")
            valores = (proyecto.nombre, proyecto.descripcion,
                       proyecto.fechaInicio.isoformat(), proyecto.estado,
                       proyecto.fecha_cierre.isoformat() if proyecto.fecha_cierre else None,
                       proyecto.id)
            cursor.execute(sql, valores)
            filas = cursor.rowcount
            conexion.commit()
            return filas
        finally:
            conexion.close()

    @staticmethod
    def eliminar(id_proyecto):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            marcador = "?" if obtener_motor() == "sqlite" else "%s"
            cursor.execute(f"DELETE FROM proyecto WHERE id = {marcador}", (id_proyecto,))
            filas = cursor.rowcount
            conexion.commit()
            return filas
        finally:
            conexion.close()
