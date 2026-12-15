-- Migración Unidad 4 para bases MySQL / MariaDB creadas antes de los estados.
-- crear_tablas() aplica esto automáticamente de forma idempotente.
ALTER TABLE proyecto ADD COLUMN estado VARCHAR(10) NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo', 'cerrado'));
ALTER TABLE proyecto ADD COLUMN fecha_cierre DATE;
ALTER TABLE registro_tiempo ADD COLUMN estado VARCHAR(12) NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'aprobado', 'rechazado'));
ALTER TABLE registro_tiempo ADD COLUMN motivo_rechazo VARCHAR(500);
ALTER TABLE registro_tiempo ADD COLUMN revisado_por VARCHAR(40);
ALTER TABLE registro_tiempo ADD COLUMN fecha_revision DATE;
