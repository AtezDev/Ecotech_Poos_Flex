# Ficha técnica — EcoTech Flex, Unidad 4

**Asignatura:** TI3021 Programación Orientada a Objeto Seguro
**Evaluación:** Formativa N.º 3 — Unidad 4 (docente: Javier Ahumada)
**Integrante:** Luckas Araya («ATEZ») — trabajo individual (equipo de un integrante, permitido hasta 2)
**Repositorio:** https://github.com/AtezDev/Ecotech_Poos_Flex — rama `u4-evolucion` (Pull Request pendiente hacia `main`)
**Jira:** *(pegar enlace del tablero)*
**Commit de inicio de Unidad 4:** `44d2b67` (act v6)
**Commit final:** *(pegar hash al entregar, con `git rev-parse --short HEAD`)*

## 1. Identificación y alcance

EcoTech Flex registra horas trabajadas por empleado en proyectos asignados. La versión base permitía registrar horas directamente. La ampliación de la Unidad 4 agrega revisión, corrección y cierre de proyectos, y un resumen de horas aprobadas.

**Diferencia entre versión base y ampliación**

| Aspecto | Versión base | Ampliación Unidad 4 |
|---------|--------------|---------------------|
| Estado de un registro | No existe | `pendiente`, `aprobado`, `rechazado` |
| Revisión | No existe | Administrador aprueba o rechaza con motivo |
| Corrección | Edición libre | Solo el propietario corrige un `rechazado` de proyecto activo |
| Proyecto | Sin estado | `activo` o `cerrado`, con fecha de cierre |
| Resumen | Suma de todas las horas | Solo horas `aprobado` por empleado y total |

**Tres procesos identificados**

| Proceso | Tipo | Participantes | Inicio | Decisiones | Resultado |
|---------|------|---------------|--------|------------|-----------|
| P1 Registro de horas | Existente, ajustado | Empleado, sistema | El empleado elige proyecto y registra horas | ¿Empleado asignado? ¿Horas válidas? | Registro `pendiente` |
| P2 Revisión y corrección | Nuevo | Administrador, empleado, sistema | El administrador revisa un pendiente | ¿Aprobar? ¿Motivo válido? ¿Proyecto activo? | `aprobado`, o `rechazado` que el empleado corrige y reenvía |
| P3 Cierre y resumen | Nuevo | Administrador, sistema | El administrador solicita cerrar el proyecto | ¿Hay pendientes? | Proyecto `cerrado` y resumen de horas aprobadas |

**Justificación.** P1 ya existe en la aplicación, pero debe incorporar el estado inicial. P2 responde a la necesidad de validar horas antes de reportarlas. P3 responde a la necesidad de cerrar un proyecto con datos consistentes y totales confiables.

Commit de inicio y final: ver encabezado. Enlaces: repositorio y Jira.

## 2. Requerimientos y diseño

- **RF y RNF:** `docs/U4/REQUERIMIENTOS_U4.md` — RF01–RF15, RNF01–RNF10 e historias HU01–HU06, cada una con prioridad y criterio de aceptación.
- **Casos de uso:** `docs/U4/diagramas/CASOS_DE_USO_U4.drawio` (administrador, empleado, límite del sistema, P1–P3). Cuadros de descripción en `docs/U4/CUADROS_DESCRIPCION_CU_U4.md`, con trazabilidad requisito → caso de uso → clase → prueba.
- **BPMN:** `BPMN_P1.drawio`, `BPMN_P2.drawio`, `BPMN_P3.drawio`, con inicio, fin, tareas, decisiones y responsables.
- **Clases UML:** `UML_CLASES_U4.drawio`, con atributos, métodos, relaciones y multiplicidades del código de la rama.
- **Base de datos:** `MODELO_BD_U4_FISICO.drawio`, con tipos, claves, relaciones y restricciones, y scripts en `docs/U4/scripts/` para SQLite y MySQL/MariaDB.

**Relación entre requerimiento, modelo, código y dato.** Por ejemplo, RF06 (rechazo con motivo) aparece en el BPMN de P2 como decisión «¿Motivo válido?», en el caso de uso CU-02, en `RegistroTiempo.marcar_rechazado` (dominio), en la columna `motivo_rechazo` de `registro_tiempo`, y en las pruebas `test_rechazo_sin_motivo_no_altera_el_registro` y `test_motivo_de_500_caracteres_es_el_maximo`.

## 3. Decisiones técnicas

| Decisión | Razón |
|----------|-------|
| `registro_tiempo` se relaciona directo con `empleado` y `proyecto`. | Pedido en la revisión: la asignación no debe ser una FK compuesta. |
| La tabla `empleado_proyecto` se mantiene para la asignación. | Representa la relación N:M del modelo. |
| La asignación se valida en el DAO y en el servicio. | Sin FK compuesta, la regla debe ser explícita. |
| Reglas de permiso en `servicios/horas.py`. | El menú no es la última barrera. |
| Migración idempotente de bases antiguas. | No perder datos de unidades anteriores. |
| Desasignar un empleado con registros queda bloqueado. | Evita registros huérfanos de asignación. |

**Arquitectura por capas.** `dominio` (estados y transiciones) → `persistencia` (DAO con SQL parametrizado) → `servicios` (permisos y reglas de la Unidad 4) → `presentacion` (menús). `main.py` solo arranca la aplicación. La instalación está en `Readme.md`, sección «Unidad 4».

## 4. Seguridad aplicada

- Contraseñas con hash bcrypt; nunca en texto plano.
- SQL parametrizado en todos los DAO.
- Roles `admin` y `empleado`; el servicio exige sesión y rol.
- Propietario: el empleado solo opera sobre sus registros.
- Estados protegidos: `aprobado` no se edita; proyecto cerrado no admite cambios.
- Secretos en `.env` (no versionado); solo `.env.example` está en el repositorio.
- Accesos denegados comprobados en `tests/test_unidad4.py` (C1, C3, C7, C9).

**Datos de demostración:** un administrador (`admin`, clave en `ADMIN_PASSWORD`) y dos empleados (`ana`, `luis`, clave en `DEMO_EMPLEADO_PASSWORD`). Datos ficticios; las claves viven solo en el entorno.

## 5. Pruebas y mejoras

Tabla completa en `docs/U4/PRUEBAS_U4.md`: caso, entrada, esperado, observado, corrección, motor y versión.

- Suite: 253 pruebas OK en SQLite 3.53.1 (Python 3.13.18).
- Humo: 10/10 y 3/3 en SQLite y MariaDB 10.11, con verificación en un proceso nuevo.

**Mejoras pendientes (no incluidas):** interfaz gráfica; historial completo de versiones (opcional en la guía).

## 6. Revisión crítica de una sugerencia de IA

**Sugerencia recibida:** mantener la FK compuesta en `registro_tiempo` porque «garantiza la asignación en la base».

**Análisis:** la FK compuesta sí garantiza la asignación, pero hace que `registro_tiempo` dependa de la tabla puente y no directamente de empleado y proyecto, lo que contradice la revisión pedida. Tampoco protegía el estado del proyecto, que debía bloquearse igual.

**Decisión:** se modifica la sugerencia. Se usan FK directas más una comprobación explícita de asignación en DAO y servicio.

**Prueba que respalda la decisión:** `test_26_direct_fk_registro_tiempo` (las FK directas rechazan IDs inexistentes) y `test_c9_registro_exige_asignacion`.

Modalidad: revisión propia, declarada en esta ficha.

## 7. Limitaciones conocidas

- En bases antiguas, la FK compuesta sigue existiendo (SQLite no permite quitarla con `ALTER`). Es compatible: el servicio ya exige la asignación.
- Uso por consola, sin interfaz gráfica.
- El PR hacia `main` no tiene revisión de un compañero: el trabajo es individual y la revisión queda documentada en el PR.
- Parte del historial de `main` recibió pushes directos antes de adoptar el flujo por PR. Se declara aquí y no se reescribió el historial.

## 8. Uso de IA

El uso de IA y las decisiones del estudiante están documentados en `docs/USO_DE_IA_Y_DECISIONES.md`.

\newpage

# Pruebas — Unidad 4

Ejecución de referencia: rama `u4-evolucion`, Python 3.13.18, SQLite 3.53.1, MariaDB 10.11.

## Suite automatizada

| Comando | Resultado |
|---------|-----------|
| `DB_ENGINE=sqlite PYTHONPATH=src python3 -m unittest discover -s tests` | 253 pruebas, OK |
| `DB_ENGINE=sqlite PYTHONPATH=src python3 -m unittest tests.test_unidad4` | 23 pruebas, OK |

Las 218 pruebas previas se conservan. Se actualizaron cuatro por cambio de regla (ver tabla de correcciones).

## Casos mínimos de la evaluación (C1–C9)

Columnas según la guía: caso, entrada, esperado, observado, corrección y motor/versión.

| Caso | Entrada | Esperado | Observado | Corrección aplicada | Motor y versión | Prueba |
|------|---------|----------|-----------|---------------------|-----------------|--------|
| C1 propietario | Luis intenta corregir/aprobar un registro de Ana | Denegado, BD sin cambios | Denegado, sin cambios | Ninguna | SQLite 3.53.1 / MariaDB 10.11 | `test_c1_propietario_solo_ve_y_edita_lo_suyo` + smoke |
| C2 rechazo y corrección | Rechazo sin motivo (rechazado); con motivo; Ana corrige | Sin motivo se rechaza; corrección deja `pendiente` | Igual | Motivo obligatorio añadido en el servicio | SQLite / MariaDB | `test_c2_*`, `test_rechazo_sin_motivo_*` + smoke |
| C3 aprobado inmutable | Ana intenta corregir un registro `aprobado` | Denegado; se conserva el registro | Igual | Ninguna | SQLite / MariaDB | `test_c3_aprobado_es_inmutable_*` + smoke |
| C4 proyecto con pendientes | Cierre con 1 pendiente | Cierre rechazado; proyecto sigue activo | «hay 1 registro(s) pendiente(s)» | Ninguna | SQLite / MariaDB | `test_c4_no_se_cierra_con_pendientes` + smoke |
| C5 resumen | 2 aprobados Ana/Luis, 1 rechazado, 1 pendiente | Solo aprobados por empleado y total | Ana 3.0 h, Luis 4.0 h, total 7.0 h | Smoke corregido de 6.0 a 7.0 (error de cálculo esperado en el script) | SQLite / MariaDB | `test_c5_*`, `test_c5b_*` + smoke |
| C6 cierre válido | Sin pendientes | Cierra; bloquea altas y cambios; consultas disponibles | Igual | Ninguna | SQLite / MariaDB | `test_c6_cierre_valido_*` + smoke |
| C7 después del cierre | Corrección de un rechazado con proyecto cerrado | Denegado | Denegado | Ninguna | SQLite / MariaDB | `test_c7_despues_del_cierre_*` + smoke |
| C8 persistencia | Preparar en un proceso y verificar en otro | Estado, motivo, cierre y total se mantienen | Igual (3/3 verificaciones) | Ninguna | SQLite / MariaDB 10.11 | `test_c8_estado_persiste_*` + `smoke_u4.py verificar` |
| C9 asignación obligatoria | Marta (no asignada) registra horas | Rechazado; no se guarda | Rechazado | Comprobación de asignación restaurada en el DAO | SQLite / MariaDB | `test_c9_registro_exige_asignacion` + smoke |

Evidencia: `docs/U4/evidencia/` (`sqlite_preparar.txt`, `sqlite_verificar.txt`, `mariadb_preparar.txt`, `mariadb_verificar.txt`). Resultado del humo: 10/10 preparación y 3/3 verificación en ambos motores.

## Migración y compatibilidad

| Caso | Resultado |
|------|-----------|
| Base de unidades anteriores con FK compuesta: columnas nuevas agregadas, datos conservados, ejecución repetida sin error | OK (`test_base_antigua_gana_columnas_nuevas_sin_perder_datos`) |
| Scripts SQL de ambos motores crean las 8 tablas y la migración agrega columnas | OK (`test_script_sqlite_*`, `test_scripts_migracion_*`) |
| Desasignar un empleado con registros del par queda bloqueado | OK (`test_no_se_puede_desasignar_con_registros_del_par`) |

## Correcciones de pruebas existentes

| Prueba | Cambio | Motivo |
|--------|--------|--------|
| `tests/test_crud.py::test_13` | Espera `ValueError` («tiene registros de tiempo») en vez de `IntegrityError` | La protección ahora es explícita en el servicio/DAO |
| `tests/test_ecotech.py::test_26` | Pasa a `test_26_direct_fk_registro_tiempo` | Ya no hay FK compuesta; se prueban las FK directas |
| `tests/test_crud.py::test_18_menu_quitar_con_registros_muestra_error` | El menú muestra el mensaje en vez de lanzar traceback | Error de presentación corregido (`ValueError` capturado) |
| `tests/test_ecotech.py::test_24_record_unassigned_rejected` | Sin cambio de expectativa | Pasa de nuevo al restaurar la comprobación de asignación en el DAO |

## Reinicio de la aplicación

Verificado con `docs/U4/evidencia/smoke_u4.py verificar`, que lee la base desde un proceso nuevo, en SQLite y MariaDB.

## Flujo P1 (registro de horas, según BPMN_P1)

El flujo valida proyecto, estado y asignación antes de pedir fecha, horas y tarea. Si el guardado falla, se muestra un mensaje sin detalles internos.

| Caso | Entrada | Esperado | Prueba |
|------|---------|----------|--------|
| P1-a proyecto inexistente | ID 9999 | «El proyecto no existe.» | `test_validar_acceso_rechaza_proyecto_inexistente` |
| P1-b proyecto cerrado | ID de proyecto cerrado | «El proyecto está cerrado: no admite cambios en sus registros.» | `test_validar_acceso_rechaza_proyecto_cerrado` |
| P1-c no asignado | Proyecto sin asignación de Ana | «El empleado no está asignado al proyecto.» | `test_validar_acceso_rechaza_empleado_no_asignado` |
| P1-d flujo válido | Proyecto activo asignado | Devuelve empleado y proyecto | `test_validar_acceso_ok_devuelve_empleado_y_proyecto` |
| P1-e fallo al guardar | Base que falla al insertar | «No se pudo guardar el registro. No se confirma éxito.» sin detalle interno; no queda registro | `test_fallo_de_guardado_muestra_mensaje_sin_detalles` |

\newpage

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

\newpage

# Cuadros de descripción de casos de uso — Unidad 4

Siguiendo la cadena del material del profesor: requerimientos → casos de uso generales → casos de uso detallados → cuadros de descripción → pantallas. Los casos de uso son los de `CASOS_DE_USO_U4.drawio`. Las pantallas no son obligatorias en la guía de la Unidad 4; si las haces, se trazan con la tabla de abajo.

## CU-01 Registrar horas
| Campo | Descripción |
|---|---|
| Identificador | CU-01 |
| Nombre | Registrar horas |
| Actor principal | Empleado |
| Propósito | Registrar horas trabajadas en un proyecto asignado |
| Precondiciones | Sesión iniciada; el empleado está asignado al proyecto; el proyecto está activo |
| Postcondiciones | Registro guardado con estado `pendiente` |
| Flujo principal | Ingresar proyecto, fecha, horas (> 0) y tarea; el sistema valida y guarda como pendiente |
| Casos incluidos | Validar horas y tarea |
| Casos extendidos | CU-07 Informar proyecto cerrado; CU-08 Informar asignación inexistente |
| Reglas | RF01, RF02, RF03 |

## CU-02 Revisar registro
| Campo | Descripción |
|---|---|
| Identificador | CU-02 |
| Nombre | Aprobar o rechazar registro |
| Actor principal | Administrador |
| Propósito | Decidir sobre un registro pendiente |
| Precondiciones | Sesión de administrador; registro pendiente; proyecto activo |
| Postcondiciones | Registro `aprobado` (con revisor y fecha) o `rechazado` (con motivo) |
| Flujo principal | Elegir registro; aprobar, o rechazar indicando motivo de 1 a 500 caracteres |
| Casos incluidos | Ingresar motivo (solo al rechazar) |
| Casos extendidos | CU-09 Informar motivo faltante |
| Reglas | RF04, RF05, RF06 |

## CU-03 Corregir registro rechazado
| Campo | Descripción |
|---|---|
| Identificador | CU-03 |
| Nombre | Corregir registro rechazado |
| Actor principal | Empleado (propietario) |
| Propósito | Corregir y reenviar un registro rechazado |
| Precondiciones | Registro propio en estado `rechazado`; proyecto activo |
| Postcondiciones | Registro `pendiente`, sin motivo ni revisor |
| Flujo principal | Ver motivo; corregir fecha, horas o tarea; reenviar |
| Casos extendidos | CU-10 Informar registro aprobado no editable; CU-07 Informar proyecto cerrado |
| Reglas | RF07, RF08, RF09 |

## CU-04 Consultar mis registros
| Campo | Descripción |
|---|---|
| Identificador | CU-04 |
| Nombre | Consultar mis registros |
| Actor principal | Empleado |
| Propósito | Ver estado y motivo de mis registros |
| Precondiciones | Sesión iniciada |
| Postcondiciones | Listado mostrado; sin cambios en datos |
| Flujo principal | Listar registros propios con estado y motivo |
| Reglas | RF07, RF12 |

## CU-05 Cerrar proyecto
| Campo | Descripción |
|---|---|
| Identificador | CU-05 |
| Nombre | Cerrar proyecto |
| Actor principal | Administrador |
| Propósito | Terminar un proyecto |
| Precondiciones | Sesión de administrador; proyecto activo |
| Postcondiciones | Proyecto `cerrado` con fecha de cierre |
| Flujo principal | Elegir proyecto; el sistema verifica pendientes; si no hay, cierra |
| Casos incluidos | Verificar pendientes |
| Casos extendidos | CU-11 Informar pendientes existentes (cierre rechazado) |
| Reglas | RF10, RF11 |

## CU-06 Ver resumen de horas aprobadas
| Campo | Descripción |
|---|---|
| Identificador | CU-06 |
| Nombre | Ver resumen de horas aprobadas |
| Actor principal | Administrador |
| Propósito | Consultar horas aprobadas por empleado y total |
| Precondiciones | Sesión de administrador |
| Postcondiciones | Resumen mostrado; sin cambios en datos |
| Flujo principal | Elegir proyecto; sumar solo horas `aprobado` por empleado y total |
| Reglas | RF12, RF13 |

## Casos de uso de apoyo (incluidos y extendidos)
| Identificador | Nombre | Tipo | Caso base | Condición | Resultado |
|---|---|---|---|---|---|
| CU-07 | Informar proyecto cerrado | Extensión | CU-01, CU-03 | El proyecto está cerrado | Se rechaza el cambio |
| CU-08 | Informar asignación inexistente | Extensión | CU-01 | El empleado no está asignado | Se rechaza el registro |
| CU-09 | Informar motivo faltante | Extensión | CU-02 | Rechazo sin motivo o con más de 500 caracteres | Se rechaza la acción |
| CU-10 | Informar registro aprobado no editable | Extensión | CU-03 | El registro está aprobado | Se rechaza la modificación |
| CU-11 | Informar pendientes existentes | Extensión | CU-05 | Hay registros pendientes | Se rechaza el cierre |
| CU-12 | Validar horas y tarea | Inclusión | CU-01 | Siempre | Horas > 0 y tarea obligatoria |

## Trazabilidad: requerimiento → caso de uso → clase → prueba
| Requerimiento | Caso de uso | Clase / servicio | Prueba |
|---|---|---|---|
| RF01 | CU-01 | `RegistroTiempo`, `registrar_horas` | test_c2, smoke C2 |
| RF02 | CU-01, CU-08 | `RegistroTiempoDAO.insertar` | test_c9 |
| RF03 | CU-01 | `registrar_horas` | test_empleado_no_puede_registrar_por_otro |
| RF04 | CU-02 | `listar_pendientes` | test_c1 (acceso admin) |
| RF05 | CU-02 | `revisar_registro`, `marcar_aprobado` | test_c5 |
| RF06 | CU-02, CU-09 | `marcar_rechazado` | test_rechazo_sin_motivo, test_motivo_de_500 |
| RF07 | CU-04 | `mis_registros` | test_c2 |
| RF08 | CU-03 | `corregir_y_reenviar` | test_c2 |
| RF09 | CU-03, CU-10 | `corregir_mi_registro` | test_c3 |
| RF10 | CU-05, CU-11 | `cerrar_proyecto` | test_c4 |
| RF11 | CU-07 | `_proyecto_activo` | test_c6, test_c7 |
| RF12 | CU-04, CU-06 | consultas | test_c6 (consultas siguen) |
| RF13 | CU-06 | `resumen_proyecto` | test_c5, test_c5b |
| RF14 | todos | `RegistroTiempoDAO`, esquema | smoke C8 |
| RF15 | — | `agregar_columnas_unidad4` | test_base_antigua |
