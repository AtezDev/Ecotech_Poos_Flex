-- Esquema EcoTech Flex Unidad 4 — MySQL / MariaDB
-- Generado desde src/persistencia/creacion_bd.py (no editar a mano).

CREATE TABLE IF NOT EXISTS departamento (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(100) NOT NULL,
                    gerente_id INT,
                    FOREIGN KEY (gerente_id) REFERENCES empleado(id)
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS proyecto (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(100) NOT NULL,
                    descripcion TEXT NOT NULL,
                    fecha_inicio DATE NOT NULL,
                    estado VARCHAR(10) NOT NULL DEFAULT 'activo'
                        CHECK (estado IN ('activo', 'cerrado')),
                    fecha_cierre DATE
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS empleado (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre VARCHAR(80) NOT NULL,
                    direccion VARCHAR(200) NOT NULL,
                    telefono VARCHAR(30) NOT NULL,
                    correo VARCHAR(150) NOT NULL,
                    fecha_inicio_contrato DATE NOT NULL,
                    salario DECIMAL(12,2) NOT NULL,
                    departamento_id INT,
                    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS empleado_proyecto (
                    empleado_id INT NOT NULL,
                    proyecto_id INT NOT NULL,
                    PRIMARY KEY (empleado_id, proyecto_id),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
                    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS registro_tiempo (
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
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS usuario (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
                    password_hash VARCHAR(100) NOT NULL,
                    empleado_id INT NOT NULL UNIQUE,
                    rol VARCHAR(20) NOT NULL DEFAULT 'empleado'
                        CHECK (rol IN ('admin', 'empleado')),
                    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS indicador (
                    codigo VARCHAR(10) NOT NULL,
                    fecha CHAR(10) NOT NULL,
                    valor DOUBLE NOT NULL,
                    PRIMARY KEY (codigo, fecha)
                ) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS clima (
                    ciudad VARCHAR(60) NOT NULL,
                    fecha VARCHAR(20) NOT NULL,
                    temperatura DOUBLE NOT NULL,
                    humedad DOUBLE NOT NULL,
                    estado VARCHAR(60) NOT NULL,
                    PRIMARY KEY (ciudad, fecha)
                ) ENGINE=InnoDB;
