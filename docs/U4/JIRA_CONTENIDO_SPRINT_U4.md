# Jira — contenido para copiar (proyecto ecotech, plantilla Scrum)

## A. Sprint

- Nombre: **Sprint 1 · Unidad 4**
- Duración: 2 semanas (fechas del tablero; ajusta a hoy 15-dic y entrega jueves 17-dic, o usa el sprint de 2 semanas que pide el profesor).
- Meta del sprint: *Incorporar revisión, corrección y cierre de horas en EcoTech con persistencia en SQLite y MariaDB.*

## B. Épicas (opcional, ayuda a ordenar)

| Épica | Historias |
|-------|-----------|
| Registro y corrección de horas | HU01, HU02, HU03 |
| Revisión y cierre de proyectos | HU04, HU05, HU06 |
| Base de datos y calidad | RNF y RF14–RF15 |

## C. Historias (tipo: Historia)

Para cada una: **Resumen**, **Descripción** (criterio de aceptación), **Prioridad**, **Responsable** = tu nombre, **Etiquetas** = RF/RNF relacionados.

### HU01 — Registrar mis horas en un proyecto asignado
- Descripción: como empleado, quiero registrar mis horas en un proyecto asignado para que el administrador las revise.
- Criterio: el registro nuevo queda `pendiente`; si no estoy asignado, se rechaza.
- Prioridad: Alta · Etiquetas: RF01, RF02, RF03
- Evidencia: `test_c9_registro_exige_asignacion`, `test_empleado_no_puede_registrar_por_otro`

### HU02 — Ver el motivo de un rechazo y corregirlo
- Descripción: como empleado, quiero ver por qué un registro fue rechazado para corregirlo.
- Criterio: veo estado y motivo; corrijo solo un `rechazado` de proyecto activo; al reenviar vuelve a `pendiente`.
- Prioridad: Alta · Etiquetas: RF06, RF07, RF08
- Evidencia: `test_c2_rechazo_con_motivo_y_correccion_vuelve_a_pendiente`

### HU03 — Aprobado inmutable para el empleado
- Descripción: como empleado, quiero que mis horas aprobadas no cambien para que el resumen sea confiable.
- Criterio: el empleado no puede modificar un `aprobado`; se conserva revisor y fecha.
- Prioridad: Alta · Etiquetas: RF09, RNF09
- Evidencia: `test_c3_aprobado_es_inmutable_para_el_empleado`

### HU04 — Aprobar o rechazar registros pendientes
- Descripción: como administrador, quiero aprobar o rechazar registros pendientes con motivo.
- Criterio: solo admin; rechazo exige motivo de 1 a 500 caracteres; solo proyectos activos.
- Prioridad: Alta · Etiquetas: RF04, RF05, RF06, RNF03
- Evidencia: `test_c1_propietario_solo_ve_y_edita_lo_suyo`, `test_rechazo_sin_motivo_no_altera_el_registro`, `test_motivo_de_500_caracteres_es_el_maximo`

### HU05 — Cerrar un proyecto sin pendientes
- Descripción: como administrador, quiero cerrar un proyecto solo cuando no queden pendientes.
- Criterio: el cierre se rechaza con pendientes; sin pendientes cierra y bloquea cambios; las consultas siguen disponibles.
- Prioridad: Alta · Etiquetas: RF10, RF11, RF12
- Evidencia: `test_c4_no_se_cierra_con_pendientes`, `test_c6_cierre_valido_bloquea_cambios_y_permite_consultas`, `test_c7_despues_del_cierre_no_se_corrige_un_rechazado`

### HU06 — Ver el total aprobado por empleado
- Descripción: como administrador, quiero ver el total aprobado por empleado de un proyecto.
- Criterio: suma solo `aprobado`; 0 si no hay; excluye pendientes y rechazados.
- Prioridad: Alta · Etiquetas: RF13
- Evidencia: `test_c5_resumen_suma_solo_aprobados`, `test_c5b_resumen_sin_aprobados_es_cero`

## D. Tareas técnicas (tipo: Tarea, dentro de cada historia o sueltas en el sprint)

| Tarea | Historia | Responsable | Estado |
|-------|----------|-------------|--------|
| Esquema con FK directas y columnas de estado | HU01–HU06 | Luckas | Hecho |
| Dominio de estados (`RegistroTiempo`, `Proyecto`) | HU01–HU05 | Luckas | Hecho |
| DAO de consultas de estado y horas aprobadas | HU04, HU06 | Luckas | Hecho |
| Servicio `servicios/horas.py` con permisos | HU01–HU06 | Luckas | Hecho |
| Menús «Mis horas» y «Revisión y cierre» | HU01–HU06 | Luckas | Hecho |
| Migración idempotente y scripts SQL | RF14, RF15 | Luckas | Hecho |
| Pruebas C1–C9 y smoke en SQLite y MariaDB | Todas | Luckas | Hecho |
| Capturas de pruebas | Todas | Luckas | Hecho |
| Documentación: ficha, pruebas, diagramas | Todas | Luckas | En curso |

## E. Requerimientos no funcionales (épica o tareas, tipo: Tarea)

RNF01 hash bcrypt · RNF02 SQL parametrizado · RNF03 permisos en servicios · RNF04 SQLite y MariaDB · RNF05 secretos en `.env` · RNF06 errores sin detalles internos · RNF07 pruebas sin menú · RNF08 esquema idempotente · RNF09 quién revisó y cuándo · RNF10 README con instalación y migración.

Cada RNF se crea como tarea con el criterio de la tabla de `REQUERIMIENTOS_U4.md` y como evidencia el archivo o prueba que lo cumple.
