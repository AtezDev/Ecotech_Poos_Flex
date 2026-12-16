# Pruebas — Unidad 4

Ejecución de referencia: rama `u4-evolucion`, Python 3.13.18, SQLite 3.53.1, MariaDB 10.11.

## Suite automatizada

| Comando | Resultado |
|---------|-----------|
| `DB_ENGINE=sqlite PYTHONPATH=src python3 -m unittest discover -s tests` | 241 pruebas, OK |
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
