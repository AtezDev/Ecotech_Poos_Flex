# Backlog e iteración — Unidad 4

El backlog oficial del equipo vive en Jira. Este documento deja registro de lo implementado en el repositorio.

## Backlog de la iteración (estimación en horas)

| Tarea | Historia | Estimación | Estado |
|-------|----------|-----------|--------|
| Esquema: FKs directas, columnas de estado y migración | HU01–HU06 | 3 h | Hecho |
| Dominio: estados y transiciones (`RegistroTiempo`, `Proyecto`) | HU01–HU05 | 2 h | Hecho |
| DAO: consultas de estado, pendientes y horas aprobadas | HU04, HU06 | 2 h | Hecho |
| Servicio `servicios/horas.py` con permisos | HU01–HU06 | 3 h | Hecho |
| Menús: «Mis horas» (empleado) y «Revisión y cierre» (admin) | HU01–HU06 | 2 h | Hecho |
| Pruebas C1–C9 y migración | Todas | 2 h | Hecho |
| Humo en SQLite y MariaDB con reinicio | Todas | 1 h | Hecho |
| Documentación (requisitos, pruebas, ficha, diagramas) | Todas | 2 h | En curso |

Las estimaciones son del equipo para esta iteración; no son mediciones.

## Bitácora

- **2026-12-14:** se reimplementó la Unidad 4 en la rama `u4-evolucion`, creada desde `main` del paquete entregado. Se preservó el diagrama de base de datos (FK directas en `registro_tiempo`, tabla `empleado_proyecto` para la asignación).
- **2026-12-14:** se agregó el script de humo `docs/U4/evidencia/smoke_u4.py` para validar el flujo en SQLite y MariaDB.
- **Clase 1 y 2:** completar por el equipo con las fechas y decisiones de cada clase.
