---
title: "Informe técnico — EcoTech Flex, Unidad 4"
subtitle: "Evolución de EcoTech: revisión, corrección y cierre de horas"
author: "Luckas Araya (ATEZ) — INACAP La Serena"
date: "Diciembre de 2026"
lang: es
toc-title: "Índice"
---

| | |
|---|---|
| **Asignatura** | TI3021 Programación Orientada a Objeto Seguro |
| **Evaluación** | Formativa N.º 3 — Unidad 4 «Evolución de EcoTech» |
| **Docente** | Javier Ahumada |
| **Estudiante** | Luckas Araya, alias ATEZ (trabajo individual; el equipo admite hasta 2 integrantes) |
| **Carrera** | Analista Programador, primer año, INACAP La Serena |
| **Repositorio** | https://github.com/AtezDev/Ecotech_Poos_Flex — rama `u4-evolucion` |
| **Tablero Jira** | proyecto «ecotech» (clave EC), épica EC-1, historias EC-2 a EC-7, sprint «Sprint 1 · Unidad 4» |
| **Commit de inicio de la Unidad 4** | `44d2b67` |
| **Commit de este informe** | ver anexo C (se registra al entregar) |
| **Fecha de entrega** | jueves 17 de diciembre de 2026 |

# 1. Resumen ejecutivo

EcoTech Flex es una aplicación de consola en Python que gestiona empleados, departamentos, proyectos y registros de tiempo, con cuentas de usuario protegidas con bcrypt y dos motores de base de datos (SQLite y MySQL/MariaDB).

En la Unidad 4 la aplicación evoluciona para que las horas que registra un empleado **no cuenten automáticamente**: pasan por una revisión.

- Todo registro nuevo entra como `pendiente`.
- El administrador lo **aprueba** o lo **rechaza con un motivo** de 1 a 500 caracteres.
- El empleado ve el estado y el motivo, y puede **corregir** un registro `rechazado` mientras el proyecto siga activo; al reenviarlo vuelve a `pendiente`.
- Un registro `aprobado` no puede ser modificado por el empleado.
- El administrador **cierra** un proyecto solo cuando no quedan registros pendientes; un proyecto cerrado no admite cambios, pero sí consultas.
- El **resumen** de un proyecto suma únicamente las horas aprobadas, por empleado y en total.
- Todos los estados, motivos y cierres **persisten** en la base de datos y sobreviven a un reinicio.

**Resultado verificable (ejecutado el 16-dic-2026):**

| Verificación | Resultado |
|---|---|
| Suite completa (`pytest`) | **253 pruebas aprobadas**, 80 subpruebas |
| Pruebas de la Unidad 4 (`tests/test_unidad4.py`) | **23 aprobadas** (casos C1 a C9, flujo P1, migración, scripts SQL, cuentas demo) |
| Humo SQLite y MariaDB 10.11 con reinicio | 10/10 en preparación y 3/3 en verificación, en ambos motores |
| 18 escenarios de Jira ejecutados contra el código | **18/18 correctos** (`docs/U4/evidencia/verificar_escenarios_jira.py`) |

# 2. Contexto y alcance

## 2.1 Punto de partida

Hasta la Unidad 3 la aplicación permitía registrar horas directamente y el resumen sumaba todo. No existía ningún estado, ni revisión, ni cierre de proyectos.

## 2.2 Qué cambia en la Unidad 4

| Aspecto | Versión base | Ampliación Unidad 4 |
|---|---|---|
| Estado de un registro | No existe | `pendiente`, `aprobado`, `rechazado` |
| Revisión | No existe | El administrador aprueba o rechaza con motivo |
| Corrección | Edición libre | Solo el propietario corrige un `rechazado` de un proyecto activo |
| Proyecto | Sin estado | `activo` o `cerrado`, con fecha de cierre |
| Resumen | Suma de todas las horas | Solo horas `aprobado`, por empleado y total |
| Trazabilidad | Ninguna | Se guarda quién revisó y cuándo |

## 2.3 Tres procesos de negocio

| Proceso | Tipo | Participantes | Resultado |
|---|---|---|---|
| **P1** Registro de horas | Existente, ajustado | Empleado, sistema | Registro `pendiente` |
| **P2** Revisión y corrección | Nuevo | Administrador, empleado, sistema | `aprobado`, o `rechazado` que el empleado corrige y reenvía |
| **P3** Cierre y resumen | Nuevo | Administrador, sistema | Proyecto `cerrado` y resumen de horas aprobadas |

## 2.4 Fuera de alcance

Interfaz gráfica, historial completo de versiones de cada registro, notificaciones, y revisión por pares (el trabajo es individual). Ver sección 15.

# 3. Metodología y gestión del trabajo

## 3.1 Organización individual

El trabajo es individual. Se usó Jira para el backlog y Git/GitHub para el código y la documentación.

## 3.2 Jira

- **Épica EC-1**: «Revisión, corrección y cierre de horas».
- **Historias EC-2 a EC-7** (HU01 a HU06), cada una con tres subtareas de escenario: ideal, completado y no completado. El texto de cada escenario, con código ejecutable y salida esperada, está en `docs/U4/JIRA_ESCENARIOS_CON_CODIGO.md`.
- **Requerimientos RF01–RF15 y RNF01–RNF10** como tareas vinculadas a las historias, con etiquetas RF/RNF en cada historia.
- **Tareas técnicas** (9), con estado y evidencia.
- **Sprint 1 · Unidad 4**, con meta: *Incorporar revisión, corrección y cierre de horas en EcoTech con persistencia en SQLite y MariaDB.*

| Historia | Jira | Requerimientos |
|---|---|---|
| HU01 Registrar mis horas en un proyecto asignado | EC-2 | RF01, RF02, RF03 |
| HU02 Ver el motivo de un rechazo y corregirlo | EC-3 | RF06, RF07, RF08 |
| HU03 Aprobado inmutable para el empleado | EC-4 | RF09, RNF09 |
| HU04 Aprobar o rechazar pendientes | EC-5 | RF04, RF05, RF06, RNF03 |
| HU05 Cerrar un proyecto sin pendientes | EC-6 | RF10, RF11, RF12 |
| HU06 Ver el total aprobado por empleado | EC-7 | RF13 |

## 3.3 Git y GitHub

- Rama de trabajo `u4-evolucion`, creada desde `main`. Los cambios de la Unidad 4 llegan a `main` mediante Pull Request.
- Pull Request de `u4-evolucion` hacia `main` (el PR #1 fusionó la primera parte; el PR final reúne los commits posteriores).
- Los mensajes de commit describen el cambio. El historial completo se puede revisar con `git log 44d2b67..HEAD`.
- **Declaración:** antes de adoptar el flujo por PR, `main` recibió pushes directos en unidades anteriores. No se reescribió el historial.

# 4. Requerimientos

## 4.1 Requerimientos funcionales

| ID | Requerimiento | Prioridad | Implementado en |
|---|---|---|---|
| RF01 | Todo registro de tiempo nuevo entra en estado `pendiente`. | Alta | `RegistroTiempo`, `registrar_horas` |
| RF02 | Solo se registran horas si el empleado está asignado al proyecto. | Alta | `RegistroTiempoDAO.insertar`, `validar_acceso_proyecto` |
| RF03 | El empleado solo registra horas propias; el administrador puede registrar por cualquiera. | Alta | `validar_acceso_proyecto` |
| RF04 | El administrador lista los registros pendientes. | Media | `listar_pendientes` |
| RF05 | El administrador aprueba un pendiente de un proyecto activo. | Alta | `revisar_registro`, `marcar_aprobado` |
| RF06 | El administrador rechaza un pendiente indicando motivo (1 a 500 caracteres). | Alta | `revisar_registro`, `marcar_rechazado` |
| RF07 | El empleado ve el estado y, si corresponde, el motivo de sus registros. | Alta | `mis_registros`, `describir_con_estado` |
| RF08 | El empleado corrige un `rechazado` con el proyecto activo; vuelve a `pendiente`. | Alta | `corregir_mi_registro`, `corregir_y_reenviar` |
| RF09 | Un `aprobado` no lo edita el empleado; conserva revisor y fecha. | Alta | `corregir_mi_registro`, `marcar_aprobado` |
| RF10 | El administrador cierra un proyecto solo si no tiene pendientes. | Alta | `cerrar_proyecto`, `Proyecto.cerrar` |
| RF11 | Un proyecto cerrado no admite altas, edición, eliminación, corrección ni revisión. | Alta | `_proyecto_activo` en `servicios/horas.py` |
| RF12 | Las consultas siguen disponibles en proyectos cerrados. | Media | `mis_registros`, `resumen_proyecto` |
| RF13 | El resumen suma solo horas `aprobado` por empleado y total (0 si no hay). | Alta | `resumen_proyecto`, `horas_aprobadas_por_empleado` |
| RF14 | Estados y motivos persisten y sobreviven a un reinicio. | Alta | `creacion_bd.py`, DAO |
| RF15 | Las bases de unidades anteriores se migran sin perder datos. | Media | `agregar_columnas_unidad4` |

## 4.2 Requerimientos no funcionales

| ID | Requerimiento | Cómo se cumple |
|---|---|---|
| RNF01 | Contraseñas solo como hash bcrypt. | `servicios/autenticacion.py` (`crear_hash`) |
| RNF02 | Toda consulta usa parámetros. | DAO con `?` (SQLite) y `%s` (MySQL) |
| RNF03 | Los permisos se comprueban en servicios, no solo en el menú. | `exigir_admin`, `exigir_sesion` |
| RNF04 | El mismo código funciona en SQLite y MariaDB. | `persistencia/conexion.py` elige el motor por variable de entorno |
| RNF05 | Los secretos van en `.env`, fuera del repositorio. | `.env.example` versionado; `.env` ignorado |
| RNF06 | Los errores no revelan detalles internos de la base. | `MSG_NO_GUARDADO`; captura de `DataError` en `main.py` |
| RNF07 | Las reglas de estado se prueban sin menú. | Pruebas unitarias sobre dominio y servicios |
| RNF08 | El esquema es idempotente. | `CREATE TABLE IF NOT EXISTS` y migración condicional |
| RNF09 | Cada cambio de estado deja quién revisó y cuándo. | Columnas `revisado_por`, `fecha_revision` |
| RNF10 | El README explica instalación y migración. | `Readme.md`, sección 15 |

# 5. Modelado de procesos (BPMN)

Los diagramas oficiales están en `docs/U4/diagramas/` (archivos draw.io: `BPMN_P1`, `BPMN_P2`, `BPMN_P3`). Las figuras de esta sección son versiones de apoyo generadas desde la lógica del código para explicar el flujo en el informe; los mensajes coinciden con los del programa.

## 5.1 P1 — Registro de horas

El empleado elige el proyecto **primero**. El sistema valida tres cosas, en este orden, antes de pedir ningún dato más: que el proyecto exista, que esté activo y que el empleado esté asignado. Solo entonces pide fecha, horas y tarea, valida los datos y guarda. Si el guardado falla, el mensaje no confirma un éxito.

![Flujo P1: registro de horas](img/p1.png){width=72%}

**Dónde está en el código:** `menu_horas.registrar_mis_horas` (pregunta) → `servicios.horas.validar_acceso_proyecto` (las tres validaciones) → `registrar_horas` (datos y guardado) → `RegistroTiempoDAO.insertar` (SQL).

## 5.2 P2 — Revisión y corrección

El administrador elige un registro pendiente. Si el proyecto está cerrado, no puede revisarlo. Si aprueba, queda `aprobado` con revisor y fecha. Si rechaza, exige motivo de 1 a 500 caracteres. El empleado consulta el estado y el motivo y, si el registro está `rechazado` y el proyecto sigue activo, lo corrige y reenvía; vuelve a `pendiente`.

![Flujo P2 (a): revisión del administrador](img/p2a.png){width=72%}

![Flujo P2 (b): corrección del empleado](img/p2b.png){width=80%}

**Dónde está en el código:** `servicios.horas.revisar_registro` y `corregir_mi_registro`; transiciones en `RegistroTiempo.marcar_aprobado`, `marcar_rechazado` y `corregir_y_reenviar`.

## 5.3 P3 — Cierre y resumen

El administrador solicita cerrar un proyecto. El sistema comprueba que exista, que no esté ya cerrado y que no tenga pendientes. Si todo está bien, lo cierra con fecha de cierre. El resumen suma solo las horas aprobadas.

![Flujo P3: cierre y resumen](img/p3.png){width=72%}

**Dónde está en el código:** `servicios.horas.cerrar_proyecto` y `resumen_proyecto`; `RegistroTiempoDAO.contar_pendientes` y `horas_aprobadas_por_empleado`.

## 5.4 Máquina de estados de un registro

![Estados de un registro de tiempo](img/estados.png){width=75%}

| Estado actual | Acción | Quién | Condición | Estado siguiente |
|---|---|---|---|---|
| (nuevo) | Registrar horas | Empleado | Proyecto activo y asignado | `pendiente` |
| `pendiente` | Aprobar | Admin | Proyecto activo | `aprobado` |
| `pendiente` | Rechazar con motivo | Admin | Motivo de 1 a 500; proyecto activo | `rechazado` |
| `rechazado` | Corregir y reenviar | Empleado propietario | Proyecto activo | `pendiente` |
| `aprobado` | Editar | Empleado | — | **Denegado** |
| cualquiera | Cambiar | Cualquiera | Proyecto cerrado | **Denegado** |

# 6. Casos de uso

Diagrama en `docs/U4/diagramas/CASOS_DE_USO_U4.drawio`; cuadros de descripción completos en `docs/U4/CUADROS_DESCRIPCION_CU_U4.md`.

| Caso | Actor | Resumen |
|---|---|---|
| CU-01 Registrar horas | Empleado | Valida proyecto, asignación y datos; guarda como `pendiente` |
| CU-02 Revisar registro | Administrador | Aprueba o rechaza con motivo |
| CU-03 Corregir registro rechazado | Empleado | Corrige y reenvía; vuelve a `pendiente` |
| CU-04 Consultar mis registros | Empleado | Ve estado y motivo; disponible también con proyecto cerrado |
| CU-05 Cerrar proyecto | Administrador | Cierra si no hay pendientes |
| CU-06 Ver resumen de horas aprobadas | Administrador | Suma solo aprobados por empleado y total |

Los casos de apoyo (verificar pendientes, ingresar motivo, aprobado no editable) están descritos en el documento de cuadros, con la tabla de trazabilidad requisito → caso de uso → clase → prueba.

# 7. Arquitectura y diseño

## 7.1 Capas

![Arquitectura por capas](img/capas.png){width=90%}

| Capa | Carpeta | Responsabilidad | Regla de oro |
|---|---|---|---|
| Presentación | `src/presentacion/` | Pide datos y muestra mensajes | No contiene reglas de negocio ni SQL |
| Servicios | `src/servicios/` | Permisos y reglas de la Unidad 4 | Todo permiso se comprueba aquí |
| Dominio | `src/dominio/` | Objetos, validaciones y transiciones de estado | No conoce la base de datos |
| Persistencia | `src/persistencia/` | DAO con SQL parametrizado; conexión; creación y migración del esquema | Es la única capa que conoce la base |

`src/main.py` solo coordina: prepara las tablas y arranca el menú de acceso.

**Por qué esta separación:** si cambia la regla («un rechazo exige motivo»), se cambia en un lugar; si cambia el motor (SQLite → MariaDB), solo cambia `conexion.py` y el marcador de parámetros; si cambia el menú, las reglas no se tocan. Además permite probar las reglas sin menú (RNF07).

## 7.2 Clases principales de la Unidad 4

| Clase / módulo | Atributos relevantes | Métodos relevantes |
|---|---|---|
| `RegistroTiempo` (`dominio/registro_tiempo.py`) | `fecha`, `horasTrabajadas`, `descripcionTarea`, `empleado`, `proyecto`, `estado`, `motivo_rechazo`, `revisado_por`, `fecha_revision` | `validarHoras`, `validarMotivo`, `validarTarea`, `registrarTiempo`, `marcar_aprobado`, `marcar_rechazado`, `corregir_y_reenviar` |
| `Proyecto` (`dominio/proyecto.py`) | `nombre`, `descripcion`, `fechaInicio`, `estado`, `fecha_cierre` | `validarNombre`, `validarDescripcion`, `esta_cerrado`, `cerrar` |
| `Usuario` (`dominio/usuario.py`) | `nombre_usuario`, `password_hash`, `empleado_id`, `rol` | validación de rol y clave |
| `RegistroTiempoDAO` | — | `insertar`, `actualizar`, `listar_por_estado`, `listar_por_empleado`, `contar_pendientes`, `horas_aprobadas_por_empleado` |
| `ProyectoDAO` | — | `insertar`, `buscar_por_id`, `actualizar` |
| `EmpleadoProyectoDAO` | — | `asignar`, `existe_asignacion`, `desasignar` |
| `servicios/horas.py` | — | `validar_acceso_proyecto`, `registrar_horas`, `mis_registros`, `corregir_mi_registro`, `listar_pendientes`, `revisar_registro`, `cerrar_proyecto`, `resumen_proyecto` |
| `servicios/permisos.py` | — | `exigir_sesion`, `exigir_admin` |

El diagrama UML de clases oficial está en `docs/U4/diagramas/UML_CLASES_U4.drawio`.

# 8. Base de datos

## 8.1 Modelo

![Modelo relacional de la Unidad 4 (tablas relevantes; el modelo físico completo, con las 8 tablas, está en `MODELO_BD_U4_FISICO.drawio`)](img/er.png){width=95%}

El modelo físico completo tiene ocho tablas: `departamento`, `empleado`, `usuario`, `proyecto`, `empleado_proyecto`, `registro_tiempo`, `indicador` y `clima`. Los scripts de creación están en `docs/U4/scripts/` para ambos motores.

## 8.2 Decisiones de diseño

| Decisión | Razón |
|---|---|
| `registro_tiempo` tiene claves foráneas **directas** a `empleado` y `proyecto`. | La revisión pidió que el registro dependa directamente de ambas entidades y no de una clave compuesta hacia la tabla puente. |
| `empleado_proyecto` se mantiene para la asignación (clave primaria compuesta). | Representa la relación N:M entre empleado y proyecto. |
| La asignación se valida explícitamente en el servicio **y** en el DAO. | Al no haber clave compuesta, la regla debe ser explícita y no depender de la base. |
| `estado` con `CHECK (estado IN (...))` en proyecto y registro. | La base también rechaza estados inválidos, aunque falle el código. |
| `motivo_rechazo` es `VARCHAR(500)` en MySQL. | Coincide con el límite de 500 caracteres del dominio. |
| Desasignar con registros del par queda bloqueado. | Evita registros que quedarían sin asignación. |

## 8.3 Migración idempotente

`creacion_bd.agregar_columnas_unidad4` consulta las columnas existentes (`PRAGMA table_info` en SQLite, `SHOW COLUMNS` en MySQL) y agrega solo las que faltan con `ALTER TABLE ... ADD COLUMN`. Se puede ejecutar varias veces sin dañar datos. Una prueba construye una base antigua con un registro, migra dos veces y comprueba que el registro conserva sus datos y recibe estado `pendiente`.

**Limitación conocida:** en bases antiguas la clave foránea compuesta de `registro_tiempo` sigue existiendo, porque SQLite no permite eliminar una restricción con `ALTER`. Es compatible: el servicio ya exige la asignación antes de guardar.

# 9. Implementación explicada

Esta sección sigue el recorrido de una solicitud, de la pantalla a la base de datos.

## 9.1 Menú → servicio → dominio → DAO

Ejemplo, el empleado registra horas (opción 5 → «Mis horas» → 1):

1. `menu_horas.registrar_mis_horas(usuario)` pide el ID del proyecto.
2. Llama `servicios.horas.validar_acceso_proyecto(usuario, usuario.empleado_id, id_proyecto)`:
   - `exigir_sesion(usuario)`: hay sesión válida.
   - Si no es admin, el empleado solo puede registrar sus propias horas (`PermissionError`).
   - El empleado existe.
   - `_proyecto_activo`: el proyecto existe y no está cerrado.
   - `EmpleadoProyectoDAO.existe_asignacion`: el empleado está asignado.
3. Si todo pasa, el menú pide fecha, horas y tarea y llama `registrar_horas`.
4. `registrar_horas` crea `RegistroTiempo(fecha, horas, tarea)`; el constructor valida que la fecha sea `date`, las horas mayores que cero y la tarea de 1 a 500 caracteres. Después `registrarTiempo` asocia empleado y proyecto.
5. `RegistroTiempoDAO.insertar` revisa otra vez la asignación y ejecuta un `INSERT` parametrizado con estado `pendiente`.
6. Si el `INSERT` falla por cualquier causa, el servicio lanza `RuntimeError("No se pudo guardar el registro. No se confirma éxito.")` sin exponer el detalle de la base.

## 9.2 Dónde vive cada regla

| Regla | Dónde se aplica | Por qué ahí |
|---|---|---|
| Horas mayores que cero, fecha válida, tarea de 1 a 500 | `RegistroTiempo` (dominio) | Es una propiedad del objeto: no debería existir un registro inválido |
| Un rechazo necesita motivo de 1 a 500 | `RegistroTiempo.marcar_rechazado` y `revisar_registro` | El dominio protege la transición; el servicio da el mensaje al usuario |
| Solo el administrador revisa, cierra y ve el resumen | `servicios/permisos.py` (`exigir_admin`) | El menú puede olvidar ocultar una opción; el servicio no |
| Solo el propietario corrige | `_exigir_propietario_o_admin` | Un empleado no puede tocar registros ajenos |
| Un aprobado no se edita | `corregir_mi_registro` | Garantiza la confianza del resumen |
| Proyecto cerrado no admite cambios | `_proyecto_activo`, invocado en cada operación de escritura | Una sola función evita olvidar la regla en alguna ruta |
| No cerrar con pendientes | `cerrar_proyecto` + `contar_pendientes` | La cuenta la hace la base; la decisión, el servicio |
| El resumen suma solo aprobados | `horas_aprobadas_por_empleado` | `WHERE estado = 'aprobado' GROUP BY empleado_id` |

## 9.3 Mensajes que ve el usuario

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
| Corrección exitosa | `Registro corregido y reenviado: vuelve a estado pendiente.` |
| Rechazo sin motivo | `Un rechazo necesita motivo (máximo 500 caracteres).` |
| Revisión exitosa | `Registro <n> marcado como aprobado.` / `... rechazado.` |
| Cierre con pendientes | `No se puede cerrar: hay N registro(s) pendiente(s).` |
| Cierre ya cerrado | `El proyecto ya está cerrado.` |
| Cierre exitoso | `Proyecto cerrado el <fecha>.` |
| Empleado en acción de admin | `Acción solo para administrador.` |

# 10. Seguridad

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

# 11. Pruebas y evidencia

## 11.1 Resultados

| Comando | Resultado |
|---|---|
| `python -m pytest -q` | 253 aprobadas, 80 subpruebas |
| `DB_ENGINE=sqlite PYTHONPATH=src python -m unittest tests.test_unidad4` | 23 aprobadas |
| `PYTHONPATH=src python docs/U4/evidencia/verificar_escenarios_jira.py` | 18/18 escenarios correctos |
| `docs/U4/evidencia/smoke_u4.py preparar` / `verificar` en SQLite y MariaDB 10.11 | 10/10 y 3/3 |

## 11.2 Casos mínimos de la evaluación

| Caso | Qué se comprueba | Prueba |
|---|---|---|
| C1 Propietario | Un empleado no corrige ni ve acciones sobre registros ajenos | `test_c1_propietario_solo_ve_y_edita_lo_suyo` |
| C2 Rechazo y corrección | Sin motivo no se rechaza; con motivo sí; la corrección vuelve a `pendiente` | `test_c2_rechazo_con_motivo_y_correccion_vuelve_a_pendiente` |
| C3 Aprobado inmutable | El empleado no puede editar un aprobado | `test_c3_aprobado_es_inmutable_para_el_empleado` |
| C4 Cierre con pendientes | El cierre se rechaza; el proyecto sigue activo | `test_c4_no_se_cierra_con_pendientes` |
| C5 Resumen | Solo suma aprobados; sin aprobados da 0 | `test_c5_resumen_suma_solo_aprobados`, `test_c5b_resumen_sin_aprobados_es_cero` |
| C6 Cierre válido | Cierra, bloquea cambios y permite consultas | `test_c6_cierre_valido_bloquea_cambios_y_permite_consultas` |
| C7 Después del cierre | No se corrige un rechazado | `test_c7_despues_del_cierre_no_se_corrige_un_rechazado` |
| C8 Persistencia | Estado y motivo persisten al reconectar | `test_c8_estado_persiste_tras_reconectar` |
| C9 Asignación | Registrar sin asignación se rechaza en servicio y DAO | `test_c9_registro_exige_asignacion` |

Pruebas adicionales: flujo P1 (`TestFlujoP1`: proyecto inexistente, cerrado, no asignado, acceso correcto y fallo de guardado sin detalles), motivo de 500 caracteres como máximo, migración de una base antigua, scripts SQL y cuentas de demostración idempotentes.

**Nota sobre dos cifras:** la prueba unitaria C5 usa 2 h (Ana) y 4 h (Luis), total 6.0 h; el script de humo usa 3 h y 4 h, total 7.0 h. Son datos distintos de dos ejecuciones distintas; ambas comprueban lo mismo.

## 11.3 Capturas

![Salida de la suite completa](../evidencia/capturas/salida_suite_sqlite.png){width=90%}

![Salida de las pruebas de la Unidad 4](../evidencia/capturas/salida_unidad4_sqlite.png){width=90%}

![Verificación tras reiniciar, en SQLite](../evidencia/capturas/sqlite_verificar.png){width=90%}

![Verificación tras reiniciar, en MariaDB](../evidencia/capturas/mariadb_verificar.png){width=90%}

# 12. Cómo ejecutar y demostrar

## 12.1 Instalación

```bash
pip install -r requirements.txt
cp .env.example .env        # editar: ADMIN_PASSWORD y DEMO_EMPLEADO_PASSWORD (claves propias)
PYTHONPATH=src python src/main.py
```

Con MariaDB, definir en `.env` `DB_ENGINE=mysql`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`. No se cambia ninguna línea de código.

## 12.2 Semillas

En el menú de acceso, la opción de semillas crea departamentos y empleados ficticios, la cuenta `admin` (con `ADMIN_PASSWORD`) y las cuentas `ana` y `luis` (con `DEMO_EMPLEADO_PASSWORD`). Es idempotente: ejecutarla dos veces no duplica datos. **Las semillas no crean proyectos**: hay que crear uno en el menú Proyectos y asignarle empleados en Asignaciones.

## 12.3 Guion de demostración (8 minutos)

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

# 13. Uso de inteligencia artificial y decisiones del estudiante

Esta sección declara el uso de IA en la Unidad 4 de forma verificable. El uso de IA en las unidades 1 a 3 (ChatGPT) está en `docs/USO_DE_IA_Y_DECISIONES.md`.

## 13.1 Herramienta y modalidad

En la Unidad 4 se trabajó con **Claude** (Anthropic), en sesiones de conversación con acceso al repositorio. Claude propuso y escribió código, pruebas, documentos y diagramas; el estudiante fijó los requisitos de cada paso, revisó los resultados, pidió correcciones y decidió qué se incorporaba.

## 13.2 Quién hizo qué, según el historial de Git

El historial de la rama (`git log 6222d77^..HEAD --format='%h %an %s'`) muestra la autoría real de cada commit:

| Commits | Autor registrado | Contenido |
|---|---|---|
| `6222d77` a `5c54f35` (20 commits, incluidos los de la rama integrada `mejoras-validacion-y-sesion`) | Claude (`noreply@anthropic.com`) | Implementación de estados, servicios, pruebas, documentación, scripts y generación de diagramas |
| `49eda97` | A T E Z (cuenta del estudiante) | Corrección de los diagramas UML y de casos de uso, editados por el estudiante |
| `c51d328` | A T E Z (cuenta del estudiante) | Fusión de su trabajo con la rama remota |

Esto significa que **la mayor parte del código y la documentación de la Unidad 4 fue escrita por la IA**, a pedido del estudiante, y que los commits quedaron registrados a nombre de la IA. El estudiante hizo personalmente la edición de los diagramas UML y de casos de uso, y los commits `49eda97` y `c51d328`.

## 13.3 Qué decidió y verificó el estudiante

| Decisión o verificación | Evidencia |
|---|---|
| Trabajar de forma individual y definir el alcance de la entrega | Ficha técnica, sección 1 |
| Exigir que el flujo P1 valide proyecto, estado activo y asignación **antes** de pedir fecha, horas y tarea, y que haya mensaje si falla el guardado | Cambio en `menu_horas.py`, `horas.py`, BPMN P1 y pruebas `TestFlujoP1` |
| Exigir coherencia entre BPMN, código y documentación, y sin figuras superpuestas en los diagramas | Regeneración de BPMN P2, P3 y modelo físico |
| Revisar y editar él mismo los diagramas UML y de casos de uso | Commit `49eda97` |
| Montar el backlog en Jira (épica, historias, subtareas, sprint) | Tablero EC |
| Exigir que su autoría no se confunda con la de la IA y que el uso de IA se declare con exactitud | Esta sección |

## 13.4 Cómo se revisó el trabajo de la IA

| Hallazgo | Corrección |
|---|---|
| El flujo P1 inicial pedía datos antes de validar proyecto y asignación | Se corrigió el código y el BPMN; se agregaron pruebas |
| Los diagramas BPMN P2/P3 y el modelo físico tenían figuras superpuestas y caracteres mal codificados | Se regeneraron con comprobación de solapes y UTF-8 |
| Los fragmentos de código de los escenarios de Jira usaban nombres de funciones que no existen en el proyecto | Se reescribieron contra el código real y se creó un script que ejecuta los 18 escenarios y compara la salida |
| Se había considerado mantener una clave foránea compuesta en `registro_tiempo` | Se rechazó la sugerencia (ver sección 14) |
| Una rama paralela (`mejoras-validacion-y-sesion`) con límites de largo y cierre de sesión | Se integró resolviendo los conflictos a mano y se volvió a ejecutar la suite |
| La rama `gerente-fk` usa un diseño antiguo del gerente como texto | No se fusionó: `main` ya tiene `gerente_id` como clave foránea |

## 13.5 Qué debe poder explicar el estudiante sin ayuda

Todas las reglas de la sección 9.2, el recorrido completo de una solicitud (9.1), por qué cada permiso va en el servicio, la diferencia entre `?` y `%s`, qué es un hash bcrypt, qué hace la migración idempotente y por qué se eligieron claves foráneas directas. La preparación para la defensa está en `docs/U4/DEFENSA_U4.md`.

# 14. Revisión crítica de una sugerencia de IA

**Sugerencia:** mantener una clave foránea compuesta `(empleado_id, proyecto_id)` en `registro_tiempo` hacia `empleado_proyecto`, porque «garantiza la asignación en la base».

**Análisis:**

| Aspecto | Clave compuesta | Claves directas + validación explícita |
|---|---|---|
| Garantiza la asignación | Sí, desde la base | Sí, desde servicio y DAO |
| Dependencia del registro | De la tabla puente | Directa de empleado y proyecto |
| Cumple la revisión pedida | No | Sí |
| Protege el estado del proyecto | No (igual había que bloquearlo) | Se bloquea con `_proyecto_activo` |
| Desasignar con registros | Lo impide la base | Lo impide una comprobación explícita |

**Decisión:** se modifica la sugerencia: claves directas más comprobación explícita de asignación en el DAO y el servicio.

**Pruebas que respaldan la decisión:** `test_26_direct_fk_registro_tiempo`, `test_c9_registro_exige_asignacion`, `test_no_se_puede_desasignar_con_registros_del_par`.

**Costo asumido:** la regla de asignación ahora depende del código y no solo de la base. Se compensa con la comprobación en dos capas y con pruebas.

# 15. Limitaciones y mejoras

| Limitación | Efecto | Posible mejora |
|---|---|---|
| Interfaz de consola | Uso poco amigable | Interfaz web o gráfica |
| Sin historial de versiones de un registro | Al corregir, el motivo anterior se borra | Tabla de historial de revisiones |
| Sin revisión por pares | Trabajo individual | Revisión de un compañero en el PR |
| Bases antiguas conservan la FK compuesta | Convive con la validación explícita | Recrear la tabla en una migración mayor |
| La revisión no es concurrente | Dos administradores podrían revisar el mismo registro casi a la vez | Bloqueo optimista con una columna de versión |
| El empleado no puede cancelar un pendiente | Tiene que esperar la revisión | Estado `cancelado` |

# 16. Trazabilidad

| Historia | Requerimientos | Caso de uso | Proceso | Servicio | Prueba |
|---|---|---|---|---|---|
| HU01 | RF01, RF02, RF03 | CU-01 | P1 | `validar_acceso_proyecto`, `registrar_horas` | `test_c9_*`, `TestFlujoP1`, `test_empleado_no_puede_registrar_por_otro` |
| HU02 | RF06, RF07, RF08 | CU-03, CU-04 | P2 | `mis_registros`, `corregir_mi_registro` | `test_c2_*`, `test_c7_*` |
| HU03 | RF09 | CU-03 | P2 | `corregir_mi_registro` | `test_c3_*` |
| HU04 | RF04, RF05, RF06 | CU-02 | P2 | `listar_pendientes`, `revisar_registro` | `test_c1_*`, `test_rechazo_sin_motivo_*`, `test_motivo_de_500_*` |
| HU05 | RF10, RF11, RF12 | CU-05 | P3 | `cerrar_proyecto` | `test_c4_*`, `test_c6_*`, `test_c7_*` |
| HU06 | RF13 | CU-06 | P3 | `resumen_proyecto` | `test_c5_*`, `test_c5b_*` |
| (todas) | RF14, RF15 | — | — | `crear_tablas`, `agregar_columnas_unidad4` | `test_c8_*`, `TestMigracion`, `TestScriptsSQL` |

# Anexo A — Glosario

| Término | Significado |
|---|---|
| DAO | *Data Access Object*: clase que concentra el acceso a una tabla |
| Hash | Resumen irreversible de una contraseña; no se puede volver a la clave original |
| bcrypt | Algoritmo de hash con sal y costo ajustable, pensado para contraseñas |
| Idempotente | Se puede ejecutar varias veces con el mismo resultado final |
| FK | *Foreign key*: clave foránea; hace que un dato exista en otra tabla |
| Semilla | Datos iniciales ficticios para poder probar |
| BPMN | Notación para modelar procesos de negocio |
| PR | *Pull request*: propuesta de fusionar una rama en otra, con revisión |

# Anexo B — Archivos de la entrega

| Ruta | Contenido |
|---|---|
| `src/` | Código fuente por capas |
| `tests/` | 253 pruebas |
| `docs/U4/REQUERIMIENTOS_U4.md` | RF, RNF e historias |
| `docs/U4/CUADROS_DESCRIPCION_CU_U4.md` | Casos de uso y trazabilidad |
| `docs/U4/PRUEBAS_U4.md` | Pruebas C1 a C9 y correcciones |
| `docs/U4/JIRA_ESCENARIOS_CON_CODIGO.md` | 18 escenarios con código verificado |
| `docs/U4/diagramas/` | BPMN P1 a P3, casos de uso, UML, modelo físico |
| `docs/U4/scripts/` | SQL de creación y migración para SQLite y MySQL |
| `docs/U4/evidencia/` | Capturas, humo y verificador de escenarios |
| `docs/U4/DEFENSA_U4.md` | Preparación de la defensa |
| `docs/USO_DE_IA_Y_DECISIONES.md` | Uso de IA (unidades 1 a 3) |

# Anexo C — Registro de entrega

| Dato | Valor |
|---|---|
| Commit final | *(se completa con `git rev-parse --short HEAD` al entregar)* |
| Enlace del Pull Request | *(se completa al abrirlo)* |
| Enlace del tablero Jira | *(se completa al iniciar el sprint)* |
