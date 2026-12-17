-- Migración Unidad 4 para bases SQLite creadas antes de los estados.
-- crear_tablas() aplica esto automáticamente de forma idempotente.
-- Ejecutar una sola vez: si la columna ya existe, SQLite devuelve error "duplicate column name".
ALTER TABLE proyecto ADD COLUMN estado TEXT NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo', 'cerrado'));
ALTER TABLE proyecto ADD COLUMN fecha_cierre TEXT;
ALTER TABLE registro_tiempo ADD COLUMN estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'aprobado', 'rechazado'));
ALTER TABLE registro_tiempo ADD COLUMN motivo_rechazo TEXT;
ALTER TABLE registro_tiempo ADD COLUMN revisado_por TEXT;
ALTER TABLE registro_tiempo ADD COLUMN fecha_revision TEXT;
