from datetime import date
from dominio.empleado import Empleado
from dominio.proyecto import Proyecto


class RegistroTiempo:
    # Estados de la Unidad 4: pendiente -> aprobado | rechazado -> (corregido) pendiente.
    ESTADOS = ("pendiente", "aprobado", "rechazado")
    MAX_MOTIVO = 500
    MAX_TAREA = 500  # Límite para la descripción de la tarea.

    def __init__(self, fecha, horasTrabajadas, descripcionTarea, id=None,
                 estado="pendiente", motivo_rechazo=None, revisado_por=None,
                 fecha_revision=None):
        # El UML exige una fecha, horas y descripción de tarea.
        if type(fecha) is not date:
            raise ValueError("La fecha del registro debe ser un date válido.")
        if not self.validarHoras(horasTrabajadas):
            raise ValueError("Las horas deben ser mayores que cero.")
        if not self.validarTarea(descripcionTarea):
            raise ValueError("La tarea es obligatoria (máximo 500 caracteres).")
        if estado not in self.ESTADOS:
            raise ValueError("Estado de registro no válido.")
        self.id = id
        self.fecha = fecha
        self.horasTrabajadas = float(horasTrabajadas)
        self.descripcionTarea = descripcionTarea.strip()
        self.empleado = None
        self.proyecto = None
        self.estado = estado
        self.motivo_rechazo = motivo_rechazo
        self.revisado_por = revisado_por
        self.fecha_revision = fecha_revision

    @staticmethod
    def validarHoras(horas):
        return (isinstance(horas, (int, float))
                and not isinstance(horas, bool) and 0 < horas < float("inf"))

    @classmethod
    def validarMotivo(cls, motivo):
        return (isinstance(motivo, str) and 0 < len(motivo.strip()) <= cls.MAX_MOTIVO)

    def obtenerFecha(self):
        return self.fecha

    def cambiarFecha(self, nuevaFecha):
        if type(nuevaFecha) is not date:
            return False
        self.fecha = nuevaFecha
        return True

    def obtenerHorasTrabajadas(self):
        return self.horasTrabajadas

    def cambiarHorasTrabajadas(self, nuevasHoras):
        if not self.validarHoras(nuevasHoras):
            return False
        self.horasTrabajadas = float(nuevasHoras)
        return True

    def obtenerDescripcionTarea(self):
        return self.descripcionTarea

    @classmethod
    def validarTarea(cls, tarea):
        return isinstance(tarea, str) and 0 < len(tarea.strip()) <= cls.MAX_TAREA

    def cambiarDescripcionTarea(self, nuevaDescripcion):
        if not self.validarTarea(nuevaDescripcion):
            return False
        self.descripcionTarea = nuevaDescripcion.strip()
        return True

    def registrarTiempo(self, fecha, horasTrabajadas, descripcionTarea,
                        empleado, proyecto):
        if type(fecha) is not date or not self.validarHoras(horasTrabajadas):
            return False
        if not self.validarTarea(descripcionTarea):
            return False
        if not isinstance(empleado, Empleado) or not isinstance(proyecto, Proyecto):
            return False
        self.fecha = fecha
        self.horasTrabajadas = float(horasTrabajadas)
        self.descripcionTarea = descripcionTarea.strip()
        self.empleado = empleado
        self.proyecto = proyecto
        return True

    # --- Transiciones de estado (Unidad 4) ---
    def marcar_aprobado(self, revisor, fecha_revision):
        if self.estado != "pendiente":
            raise ValueError("Solo se aprueban registros pendientes.")
        if not isinstance(revisor, str) or not revisor.strip():
            raise ValueError("Falta el responsable de la revisión.")
        if type(fecha_revision) is not date:
            raise ValueError("La fecha de revisión debe ser un date válido.")
        self.estado = "aprobado"
        self.revisado_por = revisor.strip()
        self.fecha_revision = fecha_revision
        self.motivo_rechazo = None

    def marcar_rechazado(self, revisor, motivo, fecha_revision):
        if self.estado != "pendiente":
            raise ValueError("Solo se rechazan registros pendientes.")
        if not self.validarMotivo(motivo):
            raise ValueError("Un rechazo necesita motivo (máximo 500 caracteres).")
        if not isinstance(revisor, str) or not revisor.strip():
            raise ValueError("Falta el responsable de la revisión.")
        if type(fecha_revision) is not date:
            raise ValueError("La fecha de revisión debe ser un date válido.")
        self.estado = "rechazado"
        self.motivo_rechazo = motivo.strip()
        self.revisado_por = revisor.strip()
        self.fecha_revision = fecha_revision

    def corregir_y_reenviar(self, fecha, horasTrabajadas, descripcionTarea):
        if self.estado != "rechazado":
            raise ValueError("Solo se corrigen registros rechazados.")
        if type(fecha) is not date or not self.validarHoras(horasTrabajadas):
            raise ValueError("Fecha u horas no válidas.")
        if not isinstance(descripcionTarea, str) or not descripcionTarea.strip():
            raise ValueError("La tarea es obligatoria.")
        self.fecha = fecha
        self.horasTrabajadas = float(horasTrabajadas)
        self.descripcionTarea = descripcionTarea.strip()
        self.estado = "pendiente"
        self.motivo_rechazo = None
        self.revisado_por = None
        self.fecha_revision = None

    def mostrar_datos(self):
        return (f"ID: {self.id} | Fecha: {self.fecha} | "
                f"Horas: {self.horasTrabajadas} | Tarea: {self.descripcionTarea} | "
                f"Estado: {self.estado}")
