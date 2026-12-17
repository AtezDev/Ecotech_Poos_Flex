# Requerimientos — Unidad 4 (EcoTech Flex)

Documento del equipo. Las reglas provienen de la evaluación formativa N.º 3 (Unidad 4).

## Requerimientos funcionales

| ID | Requerimiento | Prioridad | Implementado en |
|----|---------------|-----------|-----------------|
| RF01 | Todo registro de tiempo nuevo entra en estado `pendiente`. | Alta | `RegistroTiempo`, `servicios.horas.registrar_horas` |
| RF02 | Solo se registran horas si el empleado está asignado al proyecto. | Alta | `RegistroTiempoDAO.insertar`, `registrar_horas` |
| RF03 | El empleado solo registra horas propias (el admin puede registrar por cualquiera). | Alta | `registrar_horas` |
| RF04 | El administrador lista los registros pendientes. | Media | `listar_pendientes` |
| RF05 | El administrador aprueba un registro pendiente de un proyecto activo. | Alta | `revisar_registro`, `marcar_aprobado` |
| RF06 | El administrador rechaza un registro pendiente indicando motivo (1 a 500 caracteres). | Alta | `revisar_registro`, `marcar_rechazado` |
| RF07 | El empleado ve el estado y, si corresponde, el motivo de sus registros. | Alta | `mis_registros`, `menu_horas.describir_con_estado` |
| RF08 | El empleado corrige un registro `rechazado` mientras el proyecto esté activo; vuelve a `pendiente`. | Alta | `corregir_mi_registro`, `corregir_y_reenviar` |
| RF09 | Un registro `aprobado` no se edita por el empleado; conserva revisor y fecha de revisión. | Alta | `corregir_mi_registro`, `marcar_aprobado` |
| RF10 | El administrador cierra un proyecto solo si no tiene registros pendientes. | Alta | `cerrar_proyecto`, `Proyecto.cerrar` |
| RF11 | Un proyecto cerrado no admite registros nuevos, ni edición, eliminación, corrección o revisión de sus registros. | Alta | `servicios.horas` (`_proyecto_activo`) |
| RF12 | Las consultas siguen disponibles en proyectos cerrados. | Media | `mis_registros`, `resumen_proyecto`, listados |
| RF13 | El resumen por proyecto suma solo horas `aprobado` por empleado y el total (0 si no hay). | Alta | `resumen_proyecto`, `horas_aprobadas_por_empleado` |
| RF14 | Los estados y motivos persisten en la base y sobreviven a reiniciar la aplicación. | Alta | `creacion_bd.py`, DAO |
| RF15 | Las bases de unidades anteriores se migran sin perder datos. | Media | `agregar_columnas_unidad4` |

## Requerimientos no funcionales

| ID | Requerimiento |
|----|---------------|
| RNF01 | Las contraseñas se guardan solo como hash (bcrypt). |
| RNF02 | Toda consulta a la base usa parámetros (`?` en SQLite, `%s` en MySQL/MariaDB). |
| RNF03 | Las reglas de permiso se comprueban en la capa de servicios, no solo en el menú. |
| RNF04 | El mismo código funciona en SQLite y MariaDB (se elige con variables de entorno). |
| RNF05 | Los secretos (`DB_PASSWORD`, etc.) van en `.env`, que no se sube al repositorio. |
| RNF06 | Los mensajes de error no revelan detalles internos de la base. |
| RNF07 | Las reglas de estado se pueden probar sin menú (pruebas unitarias sobre dominio y servicios). |
| RNF08 | El esquema es idempotente: ejecutar `crear_tablas()` varias veces no daña datos. |
| RNF09 | Cada cambio de estado deja registro de quién revisó y cuándo. |
| RNF10 | La aplicación se explica en el README con instalación y migración. |

## Historias de usuario

- **HU01 (empleado):** como empleado, quiero registrar mis horas en un proyecto asignado para que el administrador las revise. (RF01–RF03)
- **HU02 (empleado):** como empleado, quiero ver por qué un registro fue rechazado para corregirlo. (RF06–RF08)
- **HU03 (empleado):** como empleado, quiero que mis horas aprobadas no cambien para que el resumen sea confiable. (RF09)
- **HU04 (administrador):** como administrador, quiero aprobar o rechazar registros pendientes con motivo. (RF04–RF06)
- **HU05 (administrador):** como administrador, quiero cerrar un proyecto solo cuando no queden pendientes. (RF10–RF11)
- **HU06 (administrador):** como administrador, quiero ver el total aprobado por empleado de un proyecto. (RF13)
