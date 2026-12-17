---
title: "INFORME TÉCNICO"
subtitle: "Evolución de EcoTech Flex: revisión, corrección y cierre de horas"
lang: es
toc-title: "Índice"
---

| Campo | Información |
|---|---|
| **Asignatura** | TI3021 · Programación Orientada a Objeto Seguro |
| **Evaluación** | Formativa N.º 3 · Unidad 4 «Evolución de EcoTech» |
| **Docente** | Javier Ahumada |
| **Estudiante** | Luckas André Araya Mancilla (alias ATEZ) · trabajo individual |
| **Carrera / sede** | Analista Programador · INACAP La Serena |
| **Repositorio** | https://github.com/AtezDev/Ecotech_Poos_Flex |
| **Rama de la unidad** | `u4-evolucion` |
| **Pull Request** | {{PR_URL}} |
| **Tablero Jira** | {{JIRA_URL}} |
| **Commit de referencia** | {{HEAD_HASH}} |
| **Fecha de entrega** | jueves 17 de diciembre de 2026 |
| **Alcance** | 15 RF, 10 RNF, 6 historias, 3 procesos BPMN, 18 escenarios, persistencia SQLite y MariaDB |

*Estudiante: Luckas André Araya Mancilla · Carrera: Analista Programador · Sede: INACAP La Serena.*

# Resumen ejecutivo {.unnumbered}

EcoTech Flex es una aplicación de consola en Python que gestiona empleados, departamentos, proyectos y registros de tiempo. Usa persistencia en SQLite y en MySQL/MariaDB, autenticación con contraseñas protegidas con bcrypt y una organización por capas (presentación, servicios, dominio y persistencia).

En la Unidad 4 la aplicación evoluciona para que las horas registradas por un empleado **no cuenten automáticamente**, sino que pasen por una revisión:

- Todo registro nuevo entra en estado `pendiente`.
- El administrador lo **aprueba** o lo **rechaza con un motivo** de 1 a 500 caracteres.
- El empleado ve el estado y el motivo, y puede **corregir** un registro `rechazado` mientras el proyecto siga activo; al reenviarlo vuelve a `pendiente`.
- Un registro `aprobado` no puede ser modificado por el empleado y conserva quién lo revisó y cuándo.
- El administrador **cierra** un proyecto solo cuando no quedan registros pendientes; un proyecto cerrado no admite cambios, pero sí consultas.
- El **resumen** suma únicamente las horas aprobadas, por empleado y en total.
- Estados, motivos y cierres **persisten** en la base y sobreviven a un reinicio.

**Resultados verificados el 16 de diciembre de 2026 (ver sección 11):**

| Verificación | Resultado |
|---|---|
| Suite completa (`pytest`) | 253 pruebas aprobadas, 80 subpruebas |
| Pruebas de la Unidad 4 (`tests/test_unidad4.py`) | 23 aprobadas |
| Prueba de humo con reinicio, SQLite y MariaDB 10.11 | 10/10 en preparación y 3/3 en verificación, en ambos motores |
| Escenarios de Jira ejecutados contra el código | 18/18 correctos |

**Cumplimiento de lo solicitado para la evaluación:**

| Solicitud | Dónde se cumple |
|---|---|
| Informe técnico con detalle completo | Este documento |
| Flujos BPMN correctos (P1, P2 y P3) | Sección 6 y carpeta `02_Diagramas` |
| Casos de uso, UML de clases y modelo de datos | Secciones 7 y 8, y carpeta `02_Diagramas` |
| Programa funcionando y explicable | Secciones 9 y 18; código en `07_Codigo_fuente` |
| Semillas de datos | Sección 18 |
| Planificación en Jira (épica, historias, escenarios, sprint de dos semanas) | Sección 12 y carpeta `03_Jira` |
| Historial de commits y Pull Request | Secciones 12 y 13 |
| Uso de IA declarado con exactitud | Sección 16 |

# Antecedentes, problema y alcance

## Punto de partida

Al comenzar la Unidad 4 el proyecto ya contaba con funcionalidades desarrolladas y evaluadas en etapas anteriores: CRUD de empleados, departamentos y proyectos, cuentas con roles, registro de tiempo, asignación de empleados a proyectos, consumo de APIs y persistencia en dos motores. La actividad consistió en analizar la solución existente y ampliarla según las instrucciones de la evaluación, no en construir una aplicación desde cero.

En la versión previa los registros de tiempo no tenían un ciclo de aprobación y el resumen podía contar horas sin ninguna revisión administrativa.

## Problema

Sin revisión, un empleado podía registrar horas y estas entraban directamente a los totales del proyecto, sin que nadie las verificara, sin poder rechazarlas con una explicación y sin cierre formal del proyecto. El resumen no era confiable.

## Alcance de la evolución

| Aspecto | Versión base | Unidad 4 |
|---|---|---|
| Estado de un registro | No existe | `pendiente`, `aprobado`, `rechazado` |
| Revisión | No existe | El administrador aprueba o rechaza con motivo |
| Corrección | Edición libre | Solo el propietario corrige un `rechazado` de un proyecto activo |
| Proyecto | Sin estado | `activo` o `cerrado`, con fecha de cierre |
| Resumen | Suma de todas las horas | Solo horas `aprobado`, por empleado y total |
| Trazabilidad | Ninguna | Se guarda quién revisó y cuándo |
| Bases antiguas | — | Migración idempotente de columnas |

## Tres procesos de negocio

| Proceso | Tipo | Participantes | Resultado |
|---|---|---|---|
| **P1** Registro de horas | Existente, ajustado | Empleado, sistema | Registro `pendiente` |
| **P2** Revisión y corrección | Nuevo | Administrador, empleado, sistema | `aprobado`, o `rechazado` que el empleado corrige y reenvía |
| **P3** Cierre y resumen | Nuevo | Administrador, sistema | Proyecto `cerrado` y resumen de horas aprobadas |

## Fuera de alcance

Interfaz gráfica, historial completo de versiones de cada registro, notificaciones y revisión por pares (el trabajo es individual). Ver sección 17.

# Objetivos

**Objetivo general:** evolucionar EcoTech Flex para incorporar un proceso controlado de registro, revisión, corrección y cierre de horas trabajadas, manteniendo la integridad de los datos y la separación de responsabilidades.

**Objetivos específicos:**

1. Definir requerimientos funcionales y no funcionales trazables a historias de usuario.
2. Modelar los procesos con BPMN y la estructura con casos de uso, UML de clases y modelo de datos.
3. Implementar las reglas de estado en el dominio y los permisos en los servicios.
4. Persistir estados y metadatos de revisión en SQLite y MariaDB, con migración de bases existentes.
5. Proteger las operaciones según rol y propiedad del dato.
6. Validar el comportamiento con pruebas automatizadas, escenarios y una prueba de humo con reinicio.
7. Documentar la planificación (Jira), las decisiones técnicas y el uso de inteligencia artificial.

# Requerimientos funcionales

Se definieron 15 requerimientos funcionales, vinculados a las historias HU01 a HU06. En Jira son las tareas EC-26 a EC-40.

| ID | Requerimiento | Prioridad | Implementado en |
|---|---|---|---|
| RF01 | Todo registro de tiempo nuevo entra en estado `pendiente`. | Alta | `RegistroTiempo`, `registrar_horas` |
| RF02 | Solo se registran horas si el empleado está asignado al proyecto. | Alta | `RegistroTiempoDAO.insertar`, `validar_acceso_proyecto` |
| RF03 | El empleado solo registra horas propias; el administrador puede registrar por cualquiera. | Alta | `validar_acceso_proyecto` |
| RF04 | El administrador lista los registros pendientes. | Media | `listar_pendientes` |
| RF05 | El administrador aprueba un pendiente de un proyecto activo. | Alta | `revisar_registro`, `marcar_aprobado` |
| RF06 | El administrador rechaza un pendiente indicando motivo (1 a 500 caracteres). | Alta | `revisar_registro`, `marcar_rechazado` |
| RF07 | El empleado ve el estado y, si corresponde, el motivo de sus registros. | Alta | `mis_registros`, menú «Mis horas» |
| RF08 | El empleado corrige un `rechazado` con el proyecto activo; vuelve a `pendiente`. | Alta | `corregir_mi_registro`, `corregir_y_reenviar` |
| RF09 | Un `aprobado` no lo edita el empleado; conserva revisor y fecha. | Alta | `corregir_mi_registro`, `marcar_aprobado` |
| RF10 | El administrador cierra un proyecto solo si no tiene pendientes. | Alta | `cerrar_proyecto`, `Proyecto.cerrar` |
| RF11 | Un proyecto cerrado no admite altas, edición, eliminación, corrección ni revisión. | Alta | `_proyecto_activo` en `servicios/horas.py` |
| RF12 | Las consultas siguen disponibles en proyectos cerrados. | Media | `mis_registros`, `resumen_proyecto` |
| RF13 | El resumen suma solo horas `aprobado` por empleado y total (0 si no hay). | Alta | `resumen_proyecto`, `horas_aprobadas_por_empleado` |
| RF14 | Estados y motivos persisten y sobreviven a un reinicio. | Alta | `creacion_bd.py`, DAO |
| RF15 | Las bases de unidades anteriores se migran sin perder datos. | Media | `agregar_columnas_unidad4` |

# Requerimientos no funcionales

Se definieron 10 requerimientos no funcionales, orientados a seguridad, portabilidad, mantenibilidad y confiabilidad. En Jira son las tareas EC-41 a EC-50.

| ID | Requerimiento | Cómo se cumple |
|---|---|---|
| RNF01 | Contraseñas solo como hash bcrypt. | `servicios/autenticacion.py` (`crear_hash`) |
| RNF02 | Toda consulta usa parámetros. | DAO con `?` (SQLite) y `%s` (MySQL) |
| RNF03 | Los permisos se comprueban en servicios, no solo en el menú. | `exigir_admin`, `exigir_sesion` |
| RNF04 | El mismo código funciona en SQLite y MariaDB. | `persistencia/conexion.py` elige el motor por variable de entorno |
| RNF05 | Los secretos van en `.env`, fuera del repositorio. | `.env.example` versionado; `.env` ignorado |
| RNF06 | Los errores no revelan detalles internos de la base. | `MSG_NO_GUARDADO`; `tests/test_errores_seguros.py` |
| RNF07 | Las reglas de estado se prueban sin menú. | Pruebas unitarias sobre dominio y servicios |
| RNF08 | El esquema y la migración son idempotentes. | `CREATE TABLE IF NOT EXISTS` y migración condicional |
| RNF09 | Cada cambio de estado deja quién revisó y cuándo. | Columnas `revisado_por`, `fecha_revision` |
| RNF10 | El README explica instalación y migración. | `Readme.md`, sección 15 |

# Historias de usuario y trazabilidad

## Historias

El backlog contempla una épica (EC-1 «Ecotech U4 - Evolucion») y seis historias. Cada historia tiene tres escenarios, registrados como subtareas: **ideal**, **completado** y **no completado**.

| Historia | Jira | Requerimientos | Descripción |
|---|---|---|---|
| HU01 | EC-2 | RF01, RF02, RF03 | Registrar mis horas en un proyecto asignado |
| HU02 | EC-3 | RF06, RF07, RF08 | Ver el motivo de un rechazo y corregirlo |
| HU03 | EC-4 | RF09, RNF09 | Aprobado inmutable para el empleado |
| HU04 | EC-5 | RF04, RF05, RF06, RNF03 | Aprobar o rechazar registros pendientes |
| HU05 | EC-6 | RF10, RF11, RF12 | Cerrar un proyecto sin pendientes |
| HU06 | EC-7 | RF13 | Ver el total aprobado por empleado |

## Escenarios (18)

Los escenarios se ejecutan contra el código real con `docs/U4/evidencia/verificar_escenarios_jira.py` (18/18 correctos). Resumen:

| Escenario | Qué comprueba | Resultado esperado |
|---|---|---|
| HU01 ideal | Empleada asignada registra en proyecto activo | `Registro enviado para revisión. ID: 1 (estado: pendiente)` |
| HU01 completado | El registro aparece como pendiente, sin motivo ni revisor | `pendiente None None 4.0` |
| HU01 no completado | Proyecto inexistente, cerrado, sin asignación, horas en cero, falla al guardar | Mensajes claros y nada guardado |
| HU02 ideal | La empleada ve el rechazo con su motivo | `rechazado \| Falta descripción` |
| HU02 completado | Corrige y reenvía; vuelve a pendiente limpio | `pendiente 5.0 None None` |
| HU02 no completado | Corregir un pendiente o con proyecto cerrado | `Solo puedes corregir registros rechazados.` / proyecto cerrado |
| HU03 ideal | Aprobado con revisor y fecha | `aprobado admin 2026-12-14` |
| HU03 completado | Las horas aprobadas suman en el resumen | Total `0.0` → `4.0` |
| HU03 no completado | La empleada intenta editar un aprobado | `Los registros aprobados no se pueden editar.` |
| HU04 ideal | El admin aprueba un pendiente | `Registro 1 marcado como aprobado.` |
| HU04 completado | Rechazo con motivo de 500 caracteres | Motivo guardado completo |
| HU04 no completado | Sin motivo, 501 caracteres, empleado que revisa | `Un rechazo necesita motivo...` / `Acción solo para administrador.` |
| HU05 ideal | Cierre sin pendientes | `cerrado 2026-12-15` |
| HU05 completado | Cierre con un solo rechazado; consultas disponibles | `1 0.0` |
| HU05 no completado | Cierre con pendiente y doble cierre | `No se puede cerrar...` / `El proyecto ya está cerrado.` |
| HU06 ideal | Total por empleado y general | Ana 3.0 h, Luis 4.0 h, total 7.0 h |
| HU06 completado | Sin horas aprobadas | `Sin horas aprobadas...`, total 0.0 h |
| HU06 no completado | Empleado pide el resumen; proyecto inexistente | `Acción solo para administrador.` / `El proyecto no existe.` |

El código y la salida de cada escenario están en el anexo B.

## Matriz de trazabilidad

| Historia | Requerimientos | Caso de uso | Proceso | Servicio | Prueba |
|---|---|---|---|---|---|
| HU01 | RF01, RF02, RF03 | CU-01 | P1 | `validar_acceso_proyecto`, `registrar_horas` | `test_c9_*`, `TestFlujoP1`, `test_empleado_no_puede_registrar_por_otro` |
| HU02 | RF06, RF07, RF08 | CU-03, CU-04 | P2 | `mis_registros`, `corregir_mi_registro` | `test_c2_*`, `test_c7_*` |
| HU03 | RF09 | CU-03 | P2 | `corregir_mi_registro` | `test_c3_*` |
| HU04 | RF04, RF05, RF06 | CU-02 | P2 | `listar_pendientes`, `revisar_registro` | `test_c1_*`, `test_rechazo_sin_motivo_*`, `test_motivo_de_500_*` |
| HU05 | RF10, RF11, RF12 | CU-05 | P3 | `cerrar_proyecto` | `test_c4_*`, `test_c6_*`, `test_c7_*` |
| HU06 | RF13 | CU-06 | P3 | `resumen_proyecto` | `test_c5_*`, `test_c5b_*` |
| (todas) | RF14, RF15 | — | — | `crear_tablas`, `agregar_columnas_unidad4` | `test_c8_*`, migración, scripts SQL |

# Modelamiento de procesos (BPMN)

Los diagramas oficiales están en la carpeta `02_Diagramas` (archivos editables de draw.io: `BPMN_P1`, `BPMN_P2` y `BPMN_P3`). Los mensajes de cada flujo coinciden con los del programa.

## P1 · Registro de horas

El empleado elige el proyecto **primero**. El sistema valida tres cosas, en este orden, antes de pedir ningún otro dato: que el proyecto exista, que esté activo y que el empleado esté asignado. Solo entonces pide fecha, horas y tarea, valida los datos y guarda el registro como `pendiente`. Si el guardado falla, el mensaje no confirma un éxito.

{{FIG:BPMN_P1|p1|Proceso P1: registro de horas|70}}

**En el código:** `menu_horas.registrar_mis_horas` (pregunta) → `servicios.horas.validar_acceso_proyecto` (las tres validaciones) → `registrar_horas` (datos y guardado) → `RegistroTiempoDAO.insertar` (SQL).

## P2 · Revisión y corrección

El administrador elige un registro pendiente. Si el proyecto está cerrado no puede revisarlo. Si aprueba, queda `aprobado` con revisor y fecha. Si rechaza, debe indicar un motivo de 1 a 500 caracteres. El empleado consulta estado y motivo y, si el registro está `rechazado` y el proyecto sigue activo, lo corrige y lo reenvía; vuelve a `pendiente` sin motivo ni revisor.

{{FIG:BPMN_P2|p2a|Proceso P2 (a): revisión del administrador|66}}

{{FIG2:p2b|Proceso P2 (b): corrección del empleado (esquema de apoyo)|75}}

**En el código:** `servicios.horas.revisar_registro` y `corregir_mi_registro`; transiciones en `RegistroTiempo.marcar_aprobado`, `marcar_rechazado` y `corregir_y_reenviar`.

## P3 · Cierre y resumen

El administrador solicita cerrar un proyecto. El sistema comprueba que exista, que no esté ya cerrado y que no tenga pendientes. Si todo está bien lo cierra y guarda la fecha de cierre. El resumen suma solo las horas aprobadas, por empleado y en total.

{{FIG:BPMN_P3|p3|Proceso P3: cierre y resumen|66}}

**En el código:** `servicios.horas.cerrar_proyecto` y `resumen_proyecto`; `RegistroTiempoDAO.contar_pendientes` y `horas_aprobadas_por_empleado`.

## Máquina de estados de un registro

![Estados de un registro de tiempo](img/estados.png){width=70%}

| Estado actual | Acción | Quién | Condición | Estado siguiente |
|---|---|---|---|---|
| (nuevo) | Registrar horas | Empleado | Proyecto activo y asignado | `pendiente` |
| `pendiente` | Aprobar | Admin | Proyecto activo | `aprobado` |
| `pendiente` | Rechazar con motivo | Admin | Motivo de 1 a 500; proyecto activo | `rechazado` |
| `rechazado` | Corregir y reenviar | Empleado propietario | Proyecto activo | `pendiente` |
| `aprobado` | Editar | Empleado | — | **Denegado** |
| cualquiera | Cambiar | Cualquiera | Proyecto cerrado | **Denegado** |

# Casos de uso y diagrama de clases

## Casos de uso

El diagrama identifica dos actores, **Empleado** y **Administrador**.

{{FIG:CASOS_DE_USO_U4|—|Diagrama de casos de uso|85}}

| Caso | Actor | Resumen |
|---|---|---|
| CU-01 Registrar horas | Empleado | Valida proyecto, asignación y datos; guarda como `pendiente` |
| CU-02 Revisar registro | Administrador | Aprueba o rechaza con motivo |
| CU-03 Corregir registro rechazado | Empleado | Corrige y reenvía; vuelve a `pendiente` |
| CU-04 Consultar mis registros | Empleado | Ve estado y motivo; disponible también con proyecto cerrado |
| CU-05 Cerrar proyecto | Administrador | Cierra si no hay pendientes |
| CU-06 Ver resumen de horas aprobadas | Administrador | Suma solo aprobados por empleado y total |

Los cuadros de descripción completos (actores, precondiciones, postcondiciones, flujo y excepciones) están en el anexo C.

## Diagrama de clases

{{FIG:UML_CLASES_U4_p1|—|Diagrama de clases UML (página 1)|90}}

{{FIG:UML_CLASES_U4_p2|—|Diagrama de clases UML (página 2)|90}}

{{FIG:UML_CLASES_U4_p3|—|Diagrama de clases UML (página 3)|90}}

| Clase / módulo | Atributos relevantes | Métodos relevantes |
|---|---|---|
| `RegistroTiempo` | `fecha`, `horasTrabajadas`, `descripcionTarea`, `estado`, `motivo_rechazo`, `revisado_por`, `fecha_revision` | `validarHoras`, `validarMotivo`, `validarTarea`, `registrarTiempo`, `marcar_aprobado`, `marcar_rechazado`, `corregir_y_reenviar` |
| `Proyecto` | `nombre`, `descripcion`, `fechaInicio`, `estado`, `fecha_cierre` | `validarNombre`, `validarDescripcion`, `esta_cerrado`, `cerrar` |
| `Usuario` | `nombre_usuario`, `password_hash`, `empleado_id`, `rol` | validación de rol y clave |
| `RegistroTiempoDAO` | — | `insertar`, `actualizar`, `listar_por_estado`, `listar_por_empleado`, `contar_pendientes`, `horas_aprobadas_por_empleado` |
| `ProyectoDAO`, `EmpleadoProyectoDAO` | — | `insertar`, `buscar_por_id`, `actualizar`, `asignar`, `existe_asignacion`, `desasignar` |
| `servicios/horas.py` | — | `validar_acceso_proyecto`, `registrar_horas`, `mis_registros`, `corregir_mi_registro`, `listar_pendientes`, `revisar_registro`, `cerrar_proyecto`, `resumen_proyecto` |
| `servicios/permisos.py` | — | `exigir_sesion`, `exigir_admin` |

# Modelo de datos y persistencia

## Modelo físico

{{FIG:MODELO_BD_U4_FISICO|er|Modelo físico de la base de datos|90}}

El modelo físico tiene ocho tablas: `departamento`, `empleado`, `usuario`, `proyecto`, `empleado_proyecto`, `registro_tiempo`, `indicador` y `clima`. Los scripts de creación y migración para ambos motores están en `05_Base_de_datos` y su contenido en el anexo D.

## Decisiones de diseño

| Decisión | Razón |
|---|---|
| `registro_tiempo` tiene claves foráneas **directas** a `empleado` y `proyecto`. | La revisión pidió que el registro dependa directamente de ambas entidades y no de una clave compuesta hacia la tabla puente. |
| `empleado_proyecto` se mantiene para la asignación (clave primaria compuesta). | Representa la relación N:M entre empleado y proyecto. |
| La asignación se valida explícitamente en el servicio **y** en el DAO. | Sin clave compuesta, la regla debe ser explícita y no depender solo de la base. |
| `estado` con `CHECK (estado IN (...))` en `proyecto` y `registro_tiempo`. | La base también rechaza estados inválidos aunque falle el código. |
| `motivo_rechazo` es `VARCHAR(500)` en MySQL. | Coincide con el límite de 500 caracteres del dominio. |
| Desasignar con registros del par queda bloqueado. | Evita registros que quedarían sin asignación. |

## Campos agregados en la Unidad 4

| Tabla | Columna | Tipo | Descripción |
|---|---|---|---|
| `proyecto` | `estado` | `activo` / `cerrado` | Estado del proyecto |
| `proyecto` | `fecha_cierre` | fecha | Fecha en que se cerró |
| `registro_tiempo` | `estado` | `pendiente` / `aprobado` / `rechazado` | Estado de la revisión |
| `registro_tiempo` | `motivo_rechazo` | texto, máx. 500 | Motivo del rechazo |
| `registro_tiempo` | `revisado_por` | texto | Quién revisó |
| `registro_tiempo` | `fecha_revision` | fecha | Cuándo se revisó |

## Migración idempotente

`creacion_bd.agregar_columnas_unidad4` consulta las columnas existentes (`PRAGMA table_info` en SQLite, `SHOW COLUMNS` en MySQL) y agrega solo las que faltan con `ALTER TABLE ... ADD COLUMN`. Se puede ejecutar varias veces sin dañar datos. Una prueba construye una base antigua con un registro, migra dos veces y comprueba que el registro conserva sus datos y recibe estado `pendiente`.

{{CODE:src/persistencia/creacion_bd.py:agregar_columnas_unidad4}}

**Limitación conocida:** en bases antiguas la clave foránea compuesta de `registro_tiempo` sigue existiendo, porque SQLite no permite eliminar una restricción con `ALTER`. Es compatible: el servicio ya exige la asignación antes de guardar.

# Arquitectura e implementación

## Capas

![Arquitectura por capas](img/capas.png){width=90%}

| Capa | Carpeta | Responsabilidad | Regla de oro |
|---|---|---|---|
| Presentación | `src/presentacion/` | Pide datos y muestra mensajes | No contiene reglas de negocio ni SQL |
| Servicios | `src/servicios/` | Permisos y reglas de la Unidad 4 | Todo permiso se comprueba aquí |
| Dominio | `src/dominio/` | Objetos, validaciones y transiciones de estado | No conoce la base de datos |
| Persistencia | `src/persistencia/` | DAO con SQL parametrizado; conexión; creación y migración del esquema | Es la única capa que conoce la base |

`src/main.py` solo coordina: prepara las tablas y arranca el menú de acceso.

**Por qué esta separación:** si cambia una regla («un rechazo exige motivo») se cambia en un lugar; si cambia el motor (SQLite → MariaDB) solo cambia `conexion.py` y el marcador de parámetros; si cambia el menú, las reglas no se tocan. Además permite probar las reglas sin menú (RNF07).

## Recorrido de una solicitud: registrar horas

1. `menu_horas.registrar_mis_horas(usuario)` pide el ID del proyecto.
2. Llama `servicios.horas.validar_acceso_proyecto(usuario, usuario.empleado_id, id_proyecto)`, que verifica sesión, propiedad, existencia del empleado, que el proyecto exista y esté activo, y que exista la asignación.
3. Si todo pasa, el menú pide fecha, horas y tarea y llama `registrar_horas`.
4. `registrar_horas` crea `RegistroTiempo(fecha, horas, tarea)`: el constructor valida fecha, horas mayores que cero y tarea de 1 a 500 caracteres.
5. `RegistroTiempoDAO.insertar` revisa otra vez la asignación y ejecuta un `INSERT` parametrizado con estado `pendiente`.
6. Si el `INSERT` falla, el servicio lanza `RuntimeError("No se pudo guardar el registro. No se confirma éxito.")`, sin exponer el detalle de la base.

## Código de los servicios

El siguiente código es el que está en el repositorio (extraído automáticamente del archivo fuente al generar este informe).

### Validar acceso al proyecto

{{CODE:src/servicios/horas.py:validar_acceso_proyecto}}

### Registrar horas

{{CODE:src/servicios/horas.py:registrar_horas}}

### Corregir un registro propio

{{CODE:src/servicios/horas.py:corregir_mi_registro}}

### Revisar (aprobar o rechazar)

{{CODE:src/servicios/horas.py:revisar_registro}}

### Cerrar un proyecto

{{CODE:src/servicios/horas.py:cerrar_proyecto}}

### Resumen de horas aprobadas

{{CODE:src/servicios/horas.py:resumen_proyecto}}

### Comprobar que el proyecto está activo

{{CODE:src/servicios/horas.py:_proyecto_activo}}

## Código del dominio

### Transiciones de estado de `RegistroTiempo`

{{CODE:src/dominio/registro_tiempo.py:RegistroTiempo.marcar_aprobado}}

{{CODE:src/dominio/registro_tiempo.py:RegistroTiempo.marcar_rechazado}}

{{CODE:src/dominio/registro_tiempo.py:RegistroTiempo.corregir_y_reenviar}}

### Cierre de `Proyecto`

{{CODE:src/dominio/proyecto.py:Proyecto.cerrar}}

## Código de persistencia (DAO)

{{CODE:src/persistencia/registro_tiempo_dao.py:RegistroTiempoDAO.contar_pendientes}}

{{CODE:src/persistencia/registro_tiempo_dao.py:RegistroTiempoDAO.horas_aprobadas_por_empleado}}

## Dónde vive cada regla

| Regla | Dónde se aplica | Por qué ahí |
|---|---|---|
| Horas mayores que cero, fecha válida, tarea de 1 a 500 | `RegistroTiempo` (dominio) | Es una propiedad del objeto: no debería existir un registro inválido |
| Un rechazo necesita motivo de 1 a 500 | `marcar_rechazado` y `revisar_registro` | El dominio protege la transición; el servicio da el mensaje |
| Solo el administrador revisa, cierra y ve el resumen | `servicios/permisos.py` (`exigir_admin`) | El menú puede olvidar ocultar una opción; el servicio no |
| Solo el propietario corrige | `_exigir_propietario_o_admin` | Un empleado no puede tocar registros ajenos |
| Un aprobado no se edita | `corregir_mi_registro` | Garantiza la confianza del resumen |
| Proyecto cerrado no admite cambios | `_proyecto_activo`, invocado en cada operación de escritura | Una sola función evita olvidar la regla |
| No cerrar con pendientes | `cerrar_proyecto` + `contar_pendientes` | La cuenta la hace la base; la decisión, el servicio |
| El resumen suma solo aprobados | `horas_aprobadas_por_empleado` | `WHERE estado = 'aprobado'` agrupado por empleado |

## Mensajes que ve el usuario

| Situación | Mensaje |
|---|---|
| Proyecto inexistente | `El proyecto no existe.` |
| Proyecto cerrado | `El proyecto está cerrado: no admite cambios en sus registros.` |
| Empleado no asignado | `El empleado no está asignado al proyecto.` |
| Horas no válidas | `Las horas deben ser mayores que cero.` |
| Registro guardado | `Registro enviado para revisión. ID: <n> (estado: pendiente)` |
| Falla al guardar | `No se pudo guardar el registro. No se confirma éxito.` |
| Corregir un aprobado | `Los registros aprobados no se pueden editar.` |
| Corregir algo no rechazado | `Solo puedes corregir registros rechazados.` |
| Rechazo sin motivo | `Un rechazo necesita motivo (máximo 500 caracteres).` |
| Revisión exitosa | `Registro <n> marcado como aprobado.` / `... rechazado.` |
| Cierre con pendientes | `No se puede cerrar: hay N registro(s) pendiente(s).` |
| Cierre ya cerrado | `El proyecto ya está cerrado.` |
| Cierre exitoso | `Proyecto cerrado el <fecha>.` |
| Empleado en acción de admin | `Acción solo para administrador.` |

# Seguridad y control de acceso

| Control | Qué hace | Dónde |
|---|---|---|
| Hash bcrypt | La contraseña nunca se guarda en texto plano; se guarda un hash con sal | `servicios/autenticacion.py` |
| SQL parametrizado | Los datos viajan como parámetros, no concatenados: evita inyección SQL | Todos los DAO |
| Roles `admin` y `empleado` | Cada acción exige el rol correcto | `servicios/permisos.py` |
| Propiedad del dato | El empleado opera solo sobre sus registros | `_exigir_propietario_o_admin` |
| Estados protegidos | Aprobado inmutable; proyecto cerrado sin cambios | `servicios/horas.py` |
| Secretos fuera del código | `.env` no se versiona; solo `.env.example` | `.gitignore`, `conexion.py` |
| Errores sin detalles | La base nunca muestra su mensaje interno al usuario | `registrar_horas`, `main.py` |
| Límites de entrada | Nombre 100, descripción 500, tarea 500, motivo 500 | Dominio |
| Claves de demostración | Salen de variables de entorno, nunca del código | `semillas.py` |

**Por qué el permiso va en servicios y no en el menú:** si solo el menú oculta una opción, cualquier otro código que llame la función pasaría sin control. Al ponerlo en el servicio, el control existe sin importar quién lo llame. Las pruebas C1, C3, C7 y C9 comprueban accesos denegados llamando directamente a los servicios.

# Pruebas y resultados

## Resultados

| Comando | Resultado |
|---|---|
| `python -m pytest -q` | 253 aprobadas, 80 subpruebas |
| `DB_ENGINE=sqlite PYTHONPATH=src python -m unittest tests.test_unidad4` | 23 aprobadas |
| `PYTHONPATH=src python docs/U4/evidencia/verificar_escenarios_jira.py` | 18/18 escenarios correctos |
| `docs/U4/evidencia/smoke_u4.py preparar` y `verificar` en SQLite y MariaDB 10.11 | 10/10 y 3/3 |

## Casos mínimos de la evaluación

| Caso | Qué se comprueba | Prueba |
|---|---|---|
| C1 Propietario | Un empleado no corrige ni opera sobre registros ajenos | `test_c1_propietario_solo_ve_y_edita_lo_suyo` |
| C2 Rechazo y corrección | Sin motivo no se rechaza; con motivo sí; la corrección vuelve a `pendiente` | `test_c2_rechazo_con_motivo_y_correccion_vuelve_a_pendiente` |
| C3 Aprobado inmutable | El empleado no puede editar un aprobado | `test_c3_aprobado_es_inmutable_para_el_empleado` |
| C4 Cierre con pendientes | El cierre se rechaza; el proyecto sigue activo | `test_c4_no_se_cierra_con_pendientes` |
| C5 Resumen | Solo suma aprobados; sin aprobados da 0 | `test_c5_resumen_suma_solo_aprobados`, `test_c5b_resumen_sin_aprobados_es_cero` |
| C6 Cierre válido | Cierra, bloquea cambios y permite consultas | `test_c6_cierre_valido_bloquea_cambios_y_permite_consultas` |
| C7 Después del cierre | No se corrige un rechazado | `test_c7_despues_del_cierre_no_se_corrige_un_rechazado` |
| C8 Persistencia | Estado y motivo persisten al reconectar | `test_c8_estado_persiste_tras_reconectar` |
| C9 Asignación | Registrar sin asignación se rechaza en servicio y DAO | `test_c9_registro_exige_asignacion` |

Pruebas adicionales: flujo P1 (`TestFlujoP1`: proyecto inexistente, cerrado, no asignado, acceso correcto y fallo de guardado sin detalles), motivo de 500 caracteres como máximo, migración de una base antigua, scripts SQL y cuentas de demostración idempotentes. El listado completo de las 23 pruebas de la Unidad 4 está en el anexo E.

**Nota sobre dos cifras:** la prueba unitaria C5 usa 2 h (Ana) y 4 h (Luis), total 6.0 h; el script de humo usa 3 h y 4 h, total 7.0 h. Son datos distintos de dos ejecuciones distintas; ambas comprueban lo mismo.

## Capturas de evidencia

![Salida de la suite completa](img/salida_suite_sqlite.png){width=95%}

![Salida de las pruebas de la Unidad 4](img/salida_unidad4_sqlite.png){width=95%}

![Verificación tras reiniciar, SQLite](img/sqlite_verificar.png){width=95%}

![Verificación tras reiniciar, MariaDB 10.11](img/mariadb_verificar.png){width=95%}

# Gestión del trabajo: Jira y GitHub

## Jira

El trabajo fue individual. Jira se usó para planificar la unidad con la estructura pedida en la actividad: una épica, historias, escenarios como subtareas, tareas de requisitos y técnicas, y un sprint de dos semanas. Tablero: {{JIRA_URL}}

| Elemento | Jira | Cantidad | Detalle |
|---|---|---|---|
| Épica | EC-1 | 1 | Ecotech U4 - Evolucion |
| Historias | EC-2 a EC-7 | 6 | HU01 a HU06, con etiquetas de requisitos |
| Subtareas de escenarios | EC-8 a EC-25 | 18 | Ideal, completado y no completado de cada historia |
| Requisitos funcionales | EC-26 a EC-40 | 15 | RF01 a RF15 |
| Requisitos no funcionales | EC-41 a EC-50 | 10 | RNF01 a RNF10 |
| Tareas técnicas | EC-51 a EC-59 | 9 | TT1 a TT9, etiqueta `tecnica` |
| Sprint | EC Sprint 1 - unidad 4 | 1 | 16 al 30 de diciembre de 2026 |

**Meta del sprint:** *Incorporar revisión, corrección y cierre de horas en EcoTech con persistencia en SQLite y MariaDB.*

**Sobre el sprint:** conforme a la instrucción de la actividad, el sprint se configuró como un ejercicio de planificación de dos semanas. No representa una medición del tiempo real de desarrollo. Las tareas técnicas TT1 a TT8 están en estado *Listo* y por eso Jira no las cuenta como actividades abiertas del sprint (32 actividades: 6 historias, 15 RF, 10 RNF y TT9, que está *En curso*). Las subtareas de escenarios figuran en *Por hacer* en el tablero; su verificación real está en el script de escenarios (18/18).

![Historias de usuario en el sprint](img/jira_historias.png){width=95%}

![Requisitos funcionales en el sprint](img/jira_rf.png){width=95%}

![Requisitos no funcionales en el sprint](img/jira_rnf.png){width=95%}

![Sprint creado: nombre, fechas, meta y 32 actividades](img/jira_sprint.png){width=95%}

![Tablero del sprint](img/jira_tablero.png){width=75%}

## GitHub

- Rama de trabajo `u4-evolucion`, creada desde `main`.
- El PR #1 fusionó la primera parte de la unidad en `main`. Los commits posteriores (integración de validaciones y sesión, flujo P1 corregido, diagramas, capturas de Jira e informe) llegan a `main` mediante un segundo Pull Request: {{PR_URL}}
- La rama `mejoras-validacion-y-sesion` se integró en `u4-evolucion` (límites de largo y cierre de sesión), resolviendo los conflictos a mano y volviendo a ejecutar la suite completa.
- La rama `gerente-fk` **no** se fusionó: usa el gerente como texto (diseño anterior) y `main` ya tiene `gerente_id` como clave foránea.
- **Declaración:** en unidades anteriores `main` recibió pushes directos antes de adoptar el flujo por Pull Request. No se reescribió el historial.

# Auditoría de cambios (historial de commits)

Historial de la Unidad 4, desde el commit `44d2b67` hasta el commit de referencia. La columna *Autor* es la que Git registró en cada commit.

{{COMMITS}}

{{COMMIT_RESUMEN}}

# Bitácora de trabajo en clases

**Clase 1 · Análisis y modelamiento inicial.** Antes de comenzar los diagramas revisé el estado de la aplicación que ya había desarrollado y evaluado en unidades anteriores. Como el proyecto tenía funcionalidades avanzadas, consulté al docente sobre cómo iniciar la actividad. Su orientación fue comenzar por el modelo de base de datos y continuar con los diagramas que representaran la estructura y el comportamiento del sistema. A partir de ello trabajé en el diagrama de base de datos, el diagrama de casos de uso y el diagrama de clases.

En esa etapa ya estaba implementada la funcionalidad CRUD de asignación de empleados a proyectos. Tenía identificada la regla de que un empleado debía estar asignado a un proyecto antes de registrar horas. Sin embargo, el flujo completo del registro todavía requería mayor precisión. La estructura de roles y la condición de asignación ya estaban contempladas, pero el modelamiento del proceso debía afinarse con la orientación del docente.

**Clase 2 · Refinamiento y planificación.** Se revisaron y ajustaron los diagramas, se profundizó en el flujo de los procesos y se comenzó a organizar el trabajo en Jira mediante historias, tareas y subtareas. También se integraron mejoras al proyecto y al código.

**Clase 3 · Cierre, pruebas y defensa.** Corresponde a la entrega, la comprobación de resultados y la defensa individual. Antes de la entrega se corrigieron los diagramas BPMN, el de clases, el modelo de datos y el de casos de uso; se completó la planificación en Jira con sus capturas; y se preparó el Pull Request.

**Sesiones de implementación registradas en Git:**

| Fecha | Trabajo (según los commits) |
|---|---|
| 2026-12-01 | Mejoras de validación de entradas y cierre de sesión (rama `mejoras-validacion-y-sesion`) |
| 2026-12-14 | Reimplementación de la Unidad 4 en `u4-evolucion`; prueba de humo para SQLite y MariaDB |
| 2026-12-15 | Estados, servicios, pruebas, flujo P1 corregido, integración de validaciones, documentación y diagramas |
| 2026-12-16 | Informe técnico, escenarios de Jira con código verificado y guía de defensa |
| 2026-12-17 | Diagramas corregidos por el estudiante, capturas de Jira e informe final |

# Revisión crítica y decisiones técnicas

## Sugerencia de IA que se modificó: clave foránea compuesta

**Sugerencia:** mantener una clave foránea compuesta `(empleado_id, proyecto_id)` en `registro_tiempo` hacia `empleado_proyecto`, porque «garantiza la asignación en la base».

| Aspecto | Clave compuesta | Claves directas + validación explícita |
|---|---|---|
| Garantiza la asignación | Sí, desde la base | Sí, desde servicio y DAO |
| Dependencia del registro | De la tabla puente | Directa de empleado y proyecto |
| Cumple la revisión pedida | No | Sí |
| Protege el estado del proyecto | No (igual había que bloquearlo) | Se bloquea con `_proyecto_activo` |
| Desasignar con registros | Lo impide la base | Lo impide una comprobación explícita |

**Decisión:** claves directas más comprobación explícita de asignación en el DAO y el servicio. **Pruebas que la respaldan:** `test_26_direct_fk_registro_tiempo`, `test_c9_registro_exige_asignacion`, `test_no_se_puede_desasignar_con_registros_del_par`. **Costo asumido:** la regla de asignación depende del código y no solo de la base; se compensa con la comprobación en dos capas y con pruebas.

## Otras correcciones detectadas en la revisión

| Hallazgo | Corrección |
|---|---|
| El flujo P1 inicial pedía datos antes de validar proyecto y asignación | Se corrigió el código y el BPMN; se agregaron pruebas (`TestFlujoP1`) |
| Los diagramas BPMN P2/P3 y el modelo físico generados tenían figuras superpuestas y caracteres mal codificados | Se regeneraron y luego el estudiante los revisó y refinó en draw.io |
| Los ejemplos de código de los escenarios de Jira usaban funciones que no existen en el proyecto | Se reescribieron contra el código real y se creó un script que ejecuta los 18 escenarios y compara la salida |
| Una rama paralela con límites de largo y cierre de sesión | Se integró resolviendo los conflictos a mano y se volvió a ejecutar la suite |
| La rama `gerente-fk` usa el gerente como texto | No se fusionó: `main` ya tiene `gerente_id` como clave foránea |

# Uso de inteligencia artificial

Esta sección declara el uso de IA en la Unidad 4 de forma verificable. El uso en las unidades 1 a 3 está en `docs/USO_DE_IA_Y_DECISIONES.md`.

## Herramientas

- **Claude** (Anthropic): herramienta principal de la Unidad 4, en sesiones con acceso al repositorio. Propuso y escribió código, pruebas, documentos y esquemas de apoyo.
- **ChatGPT** (OpenAI): se solicitó un borrador de informe; se usó solo como referencia de estructura y no como base de este documento.

## Quién hizo qué, según el historial de Git

{{COMMIT_AUTORIA}}

La mayor parte del código y de la documentación de la Unidad 4 fue escrita por la IA a pedido del estudiante, y esos commits quedaron registrados a nombre de Claude. El estudiante hizo personalmente la corrección de los diagramas (BPMN, clases, base de datos y casos de uso), subió las capturas de Jira y efectuó los commits y pushes que figuran a su nombre.

## Qué decidió y verificó el estudiante

| Decisión o verificación | Evidencia |
|---|---|
| Trabajar de forma individual y definir el alcance de la entrega | Datos de la entrega |
| Exigir que el flujo P1 valide proyecto, estado activo y asignación **antes** de pedir fecha, horas y tarea, y que haya mensaje si falla el guardado | `menu_horas.py`, `horas.py`, BPMN P1 y `TestFlujoP1` |
| Exigir coherencia entre BPMN, código y documentación, y sin figuras superpuestas | Regeneración y posterior corrección propia de los diagramas |
| Revisar, corregir y refinar él mismo los diagramas BPMN, de clases, de base de datos y de casos de uso | Commits `49eda97` y `6ce4be9` |
| Montar y completar el backlog y el sprint en Jira, y subir las capturas | Tablero EC y commit `124024b` |
| Exigir que su autoría no se confunda con la de la IA y que el uso de IA se declare con exactitud | Esta sección |

## Cómo se revisó el trabajo de la IA

La revisión está en la sección 15: cada hallazgo (flujo P1, diagramas, ejemplos de Jira, clave foránea compuesta, ramas) tiene su corrección y su prueba. Los ejemplos de código de los escenarios se verificaron ejecutándolos contra una base vacía.

## Qué debe poder explicar el estudiante sin ayuda

Todas las reglas de la sección 9, el recorrido completo de una solicitud, por qué cada permiso va en el servicio, la diferencia entre `?` y `%s`, qué es un hash bcrypt, qué hace la migración idempotente y por qué se eligieron claves foráneas directas. La preparación está en `06_Documentacion/DEFENSA_U4.md`. El uso de IA no reemplaza esa responsabilidad.

# Limitaciones y mejoras futuras

| Limitación | Efecto | Posible mejora |
|---|---|---|
| Interfaz de consola | Uso poco amigable | Interfaz web o gráfica |
| Sin historial de versiones de un registro | Al corregir, el motivo anterior se borra | Tabla de historial de revisiones (auditoría) |
| Sin revisión por pares | Trabajo individual | Revisión de un compañero en el Pull Request |
| Bases antiguas conservan la FK compuesta | Convive con la validación explícita | Recrear la tabla en una migración mayor |
| La revisión no es concurrente | Dos administradores podrían revisar el mismo registro casi a la vez | Bloqueo optimista con una columna de versión |
| El empleado no puede cancelar un pendiente | Tiene que esperar la revisión | Estado `cancelado` |
| Subtareas de Jira en *Por hacer* | El tablero no refleja la verificación real | Cerrarlas al completar cada escenario |

# Cómo ejecutar y demostrar

## Instalación

```bash
pip install -r requirements.txt
cp .env.example .env        # editar: ADMIN_PASSWORD y DEMO_EMPLEADO_PASSWORD (claves propias)
PYTHONPATH=src python src/main.py
```

Con MariaDB se definen en `.env`: `DB_ENGINE=mysql`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`. No se cambia ninguna línea de código.

## Semillas

En el menú de acceso, la opción de semillas crea departamentos y empleados ficticios, la cuenta `admin` (con `ADMIN_PASSWORD`) y las cuentas `ana` y `luis` (con `DEMO_EMPLEADO_PASSWORD`). Es idempotente: ejecutarla dos veces no duplica datos. **Las semillas no crean proyectos:** hay que crear uno en el menú Proyectos y asignarle empleados en Asignaciones.

## Guion de demostración (8 minutos)

| Paso | Quién | Acción | Resultado esperado |
|---|---|---|---|
| 1 | Admin | Crear proyecto «EcoTech» y asignar a `ana` y `luis` | Proyecto activo con dos asignados |
| 2 | `ana` | Mis horas → Registrar → proyecto 1, fecha, 4 h, tarea | `Registro enviado para revisión. ID: 1 (estado: pendiente)` |
| 3 | `ana` | Registrar en un proyecto sin asignación | `El empleado no está asignado al proyecto.` |
| 4 | Admin | Revisión → Ver pendientes → Rechazar el 1 sin motivo | `Un rechazo necesita motivo ...` |
| 5 | Admin | Rechazar el 1 con motivo | `Registro 1 marcado como rechazado.` |
| 6 | `ana` | Ver mis registros | Estado `rechazado` y el motivo |
| 7 | `ana` | Corregir el registro 1 | Vuelve a `pendiente` |
| 8 | Admin | Intentar cerrar el proyecto | `No se puede cerrar: hay 1 registro(s) pendiente(s).` |
| 9 | Admin | Aprobar el 1 | `marcado como aprobado` |
| 10 | `ana` | Intentar corregir el 1 | `Los registros aprobados no se pueden editar.` |
| 11 | Admin | Resumen | Ana 4.0 h; total 4.0 h |
| 12 | Admin | Cerrar el proyecto | `Proyecto cerrado el <fecha>.` |
| 13 | `ana` | Intentar registrar en el proyecto | `El proyecto está cerrado ...` |
| 14 | Todos | Cerrar el programa y abrirlo de nuevo | Estados, motivo y cierre siguen ahí |

# Conclusión

La Unidad 4 transforma el registro de horas en un proceso controlado: las horas se registran, se revisan, pueden rechazarse con motivo y corregirse por su propietario, y solo las aprobadas cuentan en el resumen. El cierre de proyectos impide modificaciones posteriores y mantiene disponibles las consultas.

El trabajo se apoya en requerimientos trazables, modelos BPMN y UML, una arquitectura por capas, persistencia compatible con dos motores y controles de seguridad aplicados en los servicios. Las pruebas, los escenarios y la prueba de humo con reinicio permiten demostrar casos positivos, negativos y de persistencia. La defensa explica qué hace la aplicación, por qué cada regla vive en su componente y cómo se comprobó.

# Cobertura de la pauta y la rúbrica

La Evaluación Formativa N.º 3 define ocho criterios (50 puntos grupales y 50 individuales, referenciales). La tabla indica dónde está la evidencia de cada uno; el nivel lo determina el docente.

| N.º | Criterio | Dónde está la evidencia |
|---|---|---|
| 1 | Análisis y requerimientos (10) | Secciones 1 a 4: tres procesos (P1 existente, P2 y P3 nuevos), 15 RF y 10 RNF con prioridad y aceptación |
| 2 | Modelos de la solución (15) | Secciones 6 a 8 y carpeta `02_Diagramas`: tres BPMN, casos de uso, UML de clases y modelo físico de BD con scripts para SQLite y MySQL |
| 3 | Implementación y persistencia (15) | Secciones 8, 9 y 11: capas dominio, persistencia y presentación; pruebas en SQLite y MariaDB con reinicio |
| 4 | Seguridad aplicada (5) | Sección 10: hash bcrypt, SQL parametrizado, permisos por rol y propietario, secretos en `.env` |
| 5 | Planificación y colaboración (5) | Secciones 12 y 13: Jira (épica, historias, RF/RNF, sprint), commits y Pull Request. El trabajo fue individual, por lo que no hay revisión de un compañero (ver sección 17) |
| 6 | Explicación de requerimientos y modelos (15) | Sección 5 (matriz requerimiento → modelo → código → dato) y `DEFENSA_U4.md` |
| 7 | Comprensión del código y sus resultados (30) | Secciones 9 y 11, escenarios (Anexo B) y guion de demostración (sección 18) |
| 8 | Revisión crítica de una sugerencia (5) | Sección 15: clave foránea compuesta propuesta por la IA, modificada y comprobada con prueba |

## Preguntas de comprobación de la clase

| Pregunta | Respuesta en EcoTech | Prueba |
|---|---|---|
| ¿Un empleado puede corregir horas de otra persona o aprobar las propias? | No. El servicio exige propietario o administrador y solo el administrador revisa | `test_unidad4.py` (acceso y propietario) |
| ¿Qué pasa al rechazar sin motivo o corregir un registro aprobado? | El rechazo sin motivo falla; el aprobado no se modifica por el empleado | Escenarios HU02 y HU03 |
| ¿Se puede cerrar un proyecto con pendientes? | No: «No se puede cerrar: hay N registro(s) pendiente(s).» | Escenario HU05 |
| ¿El resumen excluye rechazados y pendientes? | Sí, suma solo `aprobado`; sin aprobadas el total es 0 | Escenario HU06 |
| ¿El cierre bloquea cambios y se conserva al reiniciar? | Sí, y consultas siguen disponibles | Prueba de humo con reinicio |

# Tres principios aplicados a cada capa

| Capa | Encapsulamiento | Seguridad | Trazabilidad |
|---|---|---|---|
| Dominio | Cada registro valida y cambia su propio estado (`marcar_aprobado`, `marcar_rechazado`, `corregir_y_reenviar`) | Valida horas, tarea y motivo (1–500) | RF01–RF09 |
| Servicios | Reglas de permisos, propiedad y cierre en un solo lugar | Exigen sesión y rol antes de actuar | RF04–RF15, RNF03 |
| Persistencia | DAO con consultas parametrizadas, sin SQL en otras capas | `?` / `%s`, sin concatenar datos | RNF04, RNF05 |
| Presentación | Menús que solo piden datos y muestran mensajes | No decide permisos | RNF02 |

# Referencias {.unnumbered}

1. Material del docente de la asignatura TI3021 (carpeta `docs/material_profesor` del repositorio).
2. Enunciado de la Evaluación Formativa N.º 3, Unidad 4.
3. Repositorio: https://github.com/AtezDev/Ecotech_Poos_Flex
4. Tablero Jira: {{JIRA_URL}}
5. Documentación oficial de Python (`sqlite3`, `unittest`) y de bcrypt.

# Anexo A · Glosario {.unnumbered}

| Término | Significado |
|---|---|
| DAO | *Data Access Object*: clase que concentra el acceso a una tabla |
| Hash | Resumen irreversible de una contraseña; no se puede volver a la clave original |
| bcrypt | Algoritmo de hash con sal y costo ajustable, pensado para contraseñas |
| Idempotente | Se puede ejecutar varias veces con el mismo resultado final |
| FK | *Foreign key*: clave foránea; obliga a que un dato exista en otra tabla |
| Semilla | Datos iniciales ficticios para poder probar |
| BPMN | Notación para modelar procesos de negocio |
| PR | *Pull request*: propuesta de fusionar una rama en otra, con revisión |
| Sprint | Periodo de trabajo de duración fija en Scrum |

# Anexo B · Escenarios de Jira con código ejecutable {.unnumbered}

{{ANEXO:docs/U4/JIRA_ESCENARIOS_CON_CODIGO.md}}

# Anexo C · Cuadros de descripción de casos de uso {.unnumbered}

{{ANEXO:docs/U4/CUADROS_DESCRIPCION_CU_U4.md}}

# Anexo D · Scripts de base de datos {.unnumbered}

## SQLite

{{SQLFILE:docs/U4/scripts/crear_esquema_sqlite.sql}}

## MySQL / MariaDB

{{SQLFILE:docs/U4/scripts/crear_esquema_mysql.sql}}

# Anexo E · Pruebas automatizadas de la Unidad 4 {.unnumbered}

{{TESTS}}

# Anexo F · Registro de pruebas de la Unidad 4 {.unnumbered}

{{ANEXO:docs/U4/PRUEBAS_U4.md}}

# Anexo G · Contenido de la carpeta de entrega {.unnumbered}

| Carpeta | Contenido |
|---|---|
| `01_Informe` | Este informe en PDF y Word |
| `02_Diagramas` | BPMN P1, P2, P3, casos de uso, UML de clases y modelo físico (draw.io) |
| `03_Jira` | Capturas del backlog y del sprint, y enlace al tablero |
| `04_Evidencia_Pruebas` | Salidas de las pruebas, prueba de humo y verificador de escenarios |
| `05_Base_de_datos` | Scripts SQL para SQLite y MySQL/MariaDB |
| `06_Documentacion` | Requerimientos, cuadros de casos de uso, pruebas, ficha técnica, uso de IA y guía de defensa |
| `07_Codigo_fuente` | Código (`src`), pruebas (`tests`), README y archivos de configuración |

Repositorio completo: https://github.com/AtezDev/Ecotech_Poos_Flex (rama `u4-evolucion`).

# Anexo H · Requerimientos de la Unidad 4 (documento de trabajo) {.unnumbered}

{{ANEXO:docs/U4/REQUERIMIENTOS_U4.md}}

# Anexo I · Contenido del sprint en Jira {.unnumbered}

{{ANEXO:docs/U4/JIRA_CONTENIDO_SPRINT_U4.md}}

# Anexo J · Backlog y bitácora (documento de trabajo) {.unnumbered}

{{ANEXO:docs/U4/BACKLOG_Y_BITACORA_U4.md}}

# Anexo K · Ficha técnica de la Unidad 4 {.unnumbered}

{{ANEXO:docs/U4/FICHA_TECNICA_U4.md}}

# Anexo L · Uso de IA y decisiones del proyecto (historial completo) {.unnumbered}

{{ANEXO:docs/USO_DE_IA_Y_DECISIONES.md}}

# Anexo M · Idempotencia y duplicados {.unnumbered}

{{ANEXO:docs/IDEMPOTENCIA_Y_DUPLICADOS.md}}

# Anexo N · Guía de estudio: reportes y semillas {.unnumbered}

{{ANEXO:docs/GUIA_ESTUDIO_REPORTES_Y_SEMILLAS_ATEZ.md}}

# Anexo O · Estado de clases y guía clase por clase {.unnumbered}

{{ANEXO:docs/ESTADO_DE_CLASES.md}}

{{ANEXO:docs/GUIA_CLASE_POR_CLASE.md}}

# Anexo P · Defensa individual (preparación) {.unnumbered}

{{ANEXO:docs/U4/DEFENSA_U4.md}}
