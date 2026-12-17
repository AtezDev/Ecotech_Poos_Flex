from persistencia.conexion import abrir_conexion, obtener_motor


def agregar_columna_rol(cursor, motor):
    if motor == "sqlite":
        cursor.execute("PRAGMA table_info(usuario)")
        columnas = {fila[1] for fila in cursor.fetchall()}
    else:
        cursor.execute("SHOW COLUMNS FROM usuario")
        columnas = {fila[0] for fila in cursor.fetchall()}

    if "rol" in columnas:
        return

    cursor.execute(
        "ALTER TABLE usuario ADD COLUMN rol "
        + ("TEXT NOT NULL DEFAULT 'empleado' CHECK (rol IN ('admin', 'empleado'))"
           if motor == "sqlite"
           else "VARCHAR(20) NOT NULL DEFAULT 'empleado' CHECK (rol IN ('admin', 'empleado'))")
    )
    marcador = "?" if motor == "sqlite" else "%s"
    cursor.execute(
        f"UPDATE usuario SET rol = {marcador} WHERE nombre_usuario = {marcador}",
        ("admin", "admin")
    )


def agregar_columnas_unidad4(cursor, motor):
    """Migración idempotente: agrega estados y motivos a bases ya creadas.

    Las bases antiguas conservan la FK compuesta de registro_tiempo (SQLite no
    permite quitarla con ALTER). Esa FK sigue siendo válida porque el servicio
    exige la asignación antes de guardar un registro.
    """
    nuevas = {
        "proyecto": {
            "estado": ("TEXT NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo', 'cerrado'))"
                       if motor == "sqlite" else
                       "VARCHAR(10) NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo', 'cerrado'))"),
            "fecha_cierre": "TEXT" if motor == "sqlite" else "DATE",
        },
        "registro_tiempo": {
            "estado": ("TEXT NOT NULL DEFAULT 'pendiente' "
                       "CHECK (estado IN ('pendiente', 'aprobado', 'rechazado'))"
                       if motor == "sqlite" else
                       "VARCHAR(12) NOT NULL DEFAULT 'pendiente' "
                       "CHECK (estado IN ('pendiente', 'aprobado', 'rechazado'))"),
            "motivo_rechazo": "TEXT" if motor == "sqlite" else "VARCHAR(500)",
            "revisado_por": "TEXT" if motor == "sqlite" else "VARCHAR(40)",
            "fecha_revision": "TEXT" if motor == "sqlite" else "DATE",
        },
    }
    for tabla, columnas_nuevas in nuevas.items():
        if motor == "sqlite":
            cursor.execute(f"PRAGMA table_info({tabla})")
            existentes = {fila[1] for fila in cursor.fetchall()}
        else:
            cursor.execute(f"SHOW COLUMNS FROM {tabla}")
            existentes = {fila[0] for fila in cursor.fetchall()}
        for columna, definicion in columnas_nuevas.items():
            if columna not in existentes:
                cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}")


def crear_tablas():
    # Primero comprobamos el esquema: no debemos sobrescribir la base vieja.
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        motor = obtener_motor()

        # Las seis tablas representan las clases y relaciones implementadas.
        columnas_requeridas = {
            "departamento": {"id", "nombre", "gerente_id"},
            "proyecto": {"id", "nombre", "descripcion", "fecha_inicio"},
            "empleado": {"id", "nombre", "direccion", "telefono", "correo",
                         "fecha_inicio_contrato", "salario", "departamento_id"},
            "empleado_proyecto": {"empleado_id", "proyecto_id"},
            "registro_tiempo": {"id", "fecha", "horas_trabajadas", "descripcion_tarea",
                                "empleado_id", "proyecto_id"},
            "usuario": {"id", "nombre_usuario", "password_hash", "empleado_id"}
        }
        if motor == "mysql":
            cursor.execute("SHOW TABLES")
            tablas_existentes = {fila[0] for fila in cursor.fetchall()}

        for tabla, necesarias in columnas_requeridas.items():
            if motor == "sqlite":
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tabla,))
                existe = cursor.fetchone() is not None
                if existe:
                    cursor.execute(f"PRAGMA table_info({tabla})")
                    columnas = {fila[1] for fila in cursor.fetchall()}
            else:
                existe = tabla in tablas_existentes
                if existe:
                    cursor.execute(f"SHOW COLUMNS FROM {tabla}")
                    columnas = {fila[0] for fila in cursor.fetchall()}
            if existe and not necesarias.issubset(columnas):
                faltantes = ", ".join(sorted(necesarias - columnas))
                raise ValueError(
                    f"La tabla {tabla} tiene un esquema incompatible. Faltan: {faltantes}. "
                    "Usa una base nueva o planifica una migración independiente."
                )

        # CREATE TABLE IF NOT EXISTS permite ejecutar este paso varias veces.
        if motor == "sqlite":
            tablas = [
                """CREATE TABLE IF NOT EXISTS departamento (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    gerente_id INTEGER,
                    FOREIGN KEY (gerente_id) REFERENCES empleado(id)
                )""",
                """CREATE TABLE IF NOT EXISTS proyecto (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    fecha_inicio TEXT NOT NULL,
                    estado TEXT NOT NULL DEFAULT 'activo'
                        CHECK (estado IN ('activo', 'cerrado')),
                    fecha_cierre TEXT
                )""",
                """CREATE TABLE IF NOT EXISTS empleado (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    direccion TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    correo TEXT NOT NULL,
                    fecha_inicio_contrato TEXT NOT NULL,
                    salario REAL NOT NULL,
                    departamento_id INTEGER,
                    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
                )""",
                """CREATE TABLE IF NOT EXISTS empleado_proyecto (
                    empleado_id INTEGER NOT NULL,
                    proyecto_id INTEGER NOT NULL,
                    PRIMARY KEY (empleado_id, proyecto_id),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                )""",
                """CREATE TABLE IF NOT EXISTS registro_tiempo (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    horas_trabajadas REAL NOT NULL,
                    descripcion_tarea TEXT NOT NULL,
                    empleado_id INTEGER NOT NULL,
                    proyecto_id INTEGER NOT NULL,
                    estado TEXT NOT NULL DEFAULT 'pendiente'
                        CHECK (estado IN ('pendiente', 'aprobado', 'rechazado')),
                    motivo_rechazo TEXT,
                    revisado_por TEXT,
                    fecha_revision TEXT,
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                )""",
                """CREATE TABLE IF NOT EXISTS usuario (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_usuario TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    empleado_id INTEGER NOT NULL UNIQUE,
                    rol TEXT NOT NULL DEFAULT 'empleado'
                        CHECK (rol IN ('admin', 'empleado')),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
                )""",
                """CREATE TABLE IF NOT EXISTS indicador (
                    codigo TEXT NOT NULL,
                    fecha TEXT NOT NULL,
                    valor REAL NOT NULL,
                    PRIMARY KEY (codigo, fecha)
                )""",
                """CREATE TABLE IF NOT EXISTS clima (
                    ciudad TEXT NOT NULL,
                    fecha TEXT NOT NULL,
                    temperatura REAL NOT NULL,
                    humedad REAL NOT NULL,
                    estado TEXT NOT NULL,
                    PRIMARY KEY (ciudad, fecha)
                )"""
            ]
        else:
            tablas = [
                """CREATE TABLE IF NOT EXISTS departamento (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(100) NOT NULL,
                    gerente_id INT,
                    FOREIGN KEY (gerente_id) REFERENCES empleado(id)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS proyecto (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(100) NOT NULL,
                    descripcion TEXT NOT NULL,
                    fecha_inicio DATE NOT NULL,
                    estado VARCHAR(10) NOT NULL DEFAULT 'activo'
                        CHECK (estado IN ('activo', 'cerrado')),
                    fecha_cierre DATE
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS empleado (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(80) NOT NULL,
                    direccion VARCHAR(200) NOT NULL,
                    telefono VARCHAR(30) NOT NULL,
                    correo VARCHAR(150) NOT NULL,
                    fecha_inicio_contrato DATE NOT NULL,
                    salario DECIMAL(12,2) NOT NULL,
                    departamento_id INT,
                    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS empleado_proyecto (
                    empleado_id INT NOT NULL,
                    proyecto_id INT NOT NULL,
                    PRIMARY KEY (empleado_id, proyecto_id),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS registro_tiempo (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    fecha DATE NOT NULL,
                    horas_trabajadas FLOAT NOT NULL,
                    descripcion_tarea TEXT NOT NULL,
                    empleado_id INT NOT NULL,
                    proyecto_id INT NOT NULL,
                    estado VARCHAR(12) NOT NULL DEFAULT 'pendiente'
                        CHECK (estado IN ('pendiente', 'aprobado', 'rechazado')),
                    motivo_rechazo VARCHAR(500),
                    revisado_por VARCHAR(40),
                    fecha_revision DATE,
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS usuario (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
                    password_hash VARCHAR(100) NOT NULL,
                    empleado_id INT NOT NULL UNIQUE,
                    rol VARCHAR(20) NOT NULL DEFAULT 'empleado'
                        CHECK (rol IN ('admin', 'empleado')),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS indicador (
                    codigo VARCHAR(10) NOT NULL,
                    fecha CHAR(10) NOT NULL,
                    valor DOUBLE NOT NULL,
                    PRIMARY KEY (codigo, fecha)
                ) ENGINE=InnoDB""",
                """CREATE TABLE IF NOT EXISTS clima (
                    ciudad VARCHAR(60) NOT NULL,
                    fecha VARCHAR(20) NOT NULL,
                    temperatura DOUBLE NOT NULL,
                    humedad DOUBLE NOT NULL,
                    estado VARCHAR(60) NOT NULL,
                    PRIMARY KEY (ciudad, fecha)
                ) ENGINE=InnoDB"""
            ]

        # Ejecutamos el SQL y confirmamos la creación con commit().
        # departamento y empleado se apuntan entre sí (gerente_id y departamento_id).
        # En MySQL apagamos un momento la revisión para poder crear la primera tabla.
        if motor == "mysql":
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for sql in tablas:
            cursor.execute(sql)
        if motor == "mysql":
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        # Bases creadas en la unidad 2 no tienen la columna rol: la agregamos
        # y asignamos el rol admin a la cuenta reservada existente.
        agregar_columna_rol(cursor, motor)
        agregar_columnas_unidad4(cursor, motor)

        conexion.commit()
    finally:
        # finally cierra la conexión, incluso cuando algún SQL produce error.
        conexion.close()


if __name__ == "__main__":
    crear_tablas()
    print("Tablas preparadas.")
