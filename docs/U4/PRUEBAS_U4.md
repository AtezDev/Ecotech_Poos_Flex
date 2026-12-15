# Pruebas — Unidad 4

Ejecución de referencia: rama `u4-evolucion`, Python 3.13.

## Suite automatizada

| Comando | Resultado |
|---------|-----------|
| `DB_ENGINE=sqlite PYTHONPATH=src python -m unittest discover -s tests` | 234 pruebas, OK |
| `DB_ENGINE=sqlite PYTHONPATH=src python -m unittest tests.test_unidad4` | 16 pruebas, OK |

Las 218 pruebas previas se conservan. Se actualizaron cuatro por cambio de regla (ver tabla de correcciones).

## Casos de la rúbrica (C1–C9)

| Caso | Entrada | Esperado | Observado (SQLite / MariaDB 10.11) | Prueba |
|------|---------|----------|------------------------------------|--------|
| C1 propietario | Luis intenta corregir un registro de Ana | Denegado | Denegado / Denegado | `test_c1_*`, smoke |
| C2 rechazo y corrección | Rechazo con motivo; Ana corrige | `rechazado` → `pendiente` | OK / OK | `test_c2_*`, smoke |
| C3 aprobado inmutable | Ana corrige un aprobado | Denegado con mensaje | OK / OK | `test_c3_*`, smoke |
| C4 proyecto con pendientes | Cierre con 1 pendiente | Rechazado: «hay 1 registro(s) pendiente(s)» | OK / OK | `test_c4_*`, smoke |
| C5 resumen | 2 aprobados, 1 rechazado, 1 extra aprobado | Solo aprobados por empleado y total | Ana 3 h, Luis 4 h, total 7 h / igual | `test_c5_*`, smoke |
| C6 cierre válido | Sin pendientes | Cierra; bloquea altas y cambios; permite consultas | OK / OK | `test_c6_*`, smoke |
| C7 después del cierre | Corrección de rechazado | Denegado | OK / OK | `test_c7_*`, smoke |
| C8 persistencia | Proceso nuevo tras preparar | Estados, motivo, cierre y total se mantienen | OK / OK | smoke `verificar` |
| C9 asignación obligatoria | Marta (no asignada) registra horas | Rechazado | OK / OK | `test_c9_*`, smoke |

Evidencia de humo: `docs/U4/evidencia/` (`sqlite_*.txt`, `mariadb_*.txt`). Resultado: 10/10 y 3/3 en ambos motores.

## Migración

| Caso | Resultado |
|------|-----------|
| Base de unidades anteriores con FK compuesta: columnas nuevas agregadas, datos conservados, `crear_tablas()` idempotente | OK (`test_base_antigua_*`) |

## Correcciones de pruebas existentes

| Prueba | Cambio | Motivo |
|--------|--------|--------|
| `test_crud.test_13` | Espera `ValueError` («tiene registros de tiempo») en vez de `IntegrityError` | La protección ahora es explícita en el DAO |
| `test_ecotech.test_26` | Pasa a `test_26_direct_fk_registro_tiempo` | Ya no hay FK compuesta; se prueban FK directas |
| `test_crud.test_18` | El menú de asignaciones muestra el mensaje en vez de lanzar traceback | Corrección de error de presentación |
| `test_ecotech.test_24` | Sin cambio de expectativa; vuelve a pasar al restaurar la comprobación de asignación en el DAO | — |

## Reinicio de la aplicación

Verificado con `smoke_u4.py verificar`, que lee la base en un proceso nuevo.
