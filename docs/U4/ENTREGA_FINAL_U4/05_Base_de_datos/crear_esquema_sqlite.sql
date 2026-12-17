-- Esquema EcoTech Flex Unidad 4 — SQLite
-- Generado desde src/persistencia/creacion_bd.py (no editar a mano).

CREATE TABLE IF NOT EXISTS departamento (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    gerente_id INTEGER,
                    FOREIGN KEY (gerente_id) REFERENCES empleado(id)
                );

CREATE TABLE IF NOT EXISTS proyecto (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    fecha_inicio TEXT NOT NULL,
                    estado TEXT NOT NULL DEFAULT 'activo'
                        CHECK (estado IN ('activo', 'cerrado')),
                    fecha_cierre TEXT
                );

CREATE TABLE IF NOT EXISTS empleado (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    direccion TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    correo TEXT NOT NULL,
                    fecha_inicio_contrato TEXT NOT NULL,
                    salario REAL NOT NULL,
                    departamento_id INTEGER,
                    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
                );

CREATE TABLE IF NOT EXISTS empleado_proyecto (
                    empleado_id INTEGER NOT NULL,
                    proyecto_id INTEGER NOT NULL,
                    PRIMARY KEY (empleado_id, proyecto_id),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                );

CREATE TABLE IF NOT EXISTS registro_tiempo (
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
                );

CREATE TABLE IF NOT EXISTS usuario (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_usuario TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    empleado_id INTEGER NOT NULL UNIQUE,
                    rol TEXT NOT NULL DEFAULT 'empleado'
                        CHECK (rol IN ('admin', 'empleado')),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
                );

CREATE TABLE IF NOT EXISTS indicador (
                    codigo TEXT NOT NULL,
                    fecha TEXT NOT NULL,
                    valor REAL NOT NULL,
                    PRIMARY KEY (codigo, fecha)
                );

CREATE TABLE IF NOT EXISTS clima (
                    ciudad TEXT NOT NULL,
                    fecha TEXT NOT NULL,
                    temperatura REAL NOT NULL,
                    humedad REAL NOT NULL,
                    estado TEXT NOT NULL,
                    PRIMARY KEY (ciudad, fecha)
                );
