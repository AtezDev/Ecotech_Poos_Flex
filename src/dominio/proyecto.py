from datetime import date


class Proyecto:
    MAX_NOMBRE = 100        # Coincide con VARCHAR(100) en MySQL.
    MAX_DESCRIPCION = 500   # Límite propio para mantener textos razonables.

    def __init__(self, nombre, descripcion, fechaInicio, id=None):
        # Vista UML: nombre, descripción y fecha de inicio de tipo date.
        if not self.validarNombre(nombre):
            raise ValueError("El nombre del proyecto es obligatorio (máximo 100 caracteres).")
        if not self.validarDescripcion(descripcion):
            raise ValueError("La descripción es obligatoria (máximo 500 caracteres).")
        if type(fechaInicio) is not date:
            raise ValueError("La fecha del proyecto debe ser un date válido.")
        self.id = id
        self.nombre = nombre.strip()
        self.descripcion = descripcion.strip()
        self.fechaInicio = fechaInicio

    @staticmethod
    def validarNombre(nombre):
        return isinstance(nombre, str) and 0 < len(nombre.strip()) <= Proyecto.MAX_NOMBRE

    @staticmethod
    def validarDescripcion(descripcion):
        return (isinstance(descripcion, str)
                and 0 < len(descripcion.strip()) <= Proyecto.MAX_DESCRIPCION)

    def obtenerNombre(self):
        return self.nombre

    def cambiarNombre(self, nuevoNombre):
        if not self.validarNombre(nuevoNombre):
            return False
        self.nombre = nuevoNombre.strip()
        return True

    def obtenerDescripcion(self):
        return self.descripcion

    def cambiarDescripcion(self, nuevaDescripcion):
        if not self.validarDescripcion(nuevaDescripcion):
            return False
        self.descripcion = nuevaDescripcion.strip()
        return True

    def obtenerFechaInicio(self):
        return self.fechaInicio

    def cambiarFechaInicio(self, nuevaFecha):
        if type(nuevaFecha) is not date:
            return False
        self.fechaInicio = nuevaFecha
        return True

    def mostrar_datos(self):
        return (f"ID: {self.id} | Proyecto: {self.nombre} | "
                f"Descripción: {self.descripcion} | Inicio: {self.fechaInicio}")
