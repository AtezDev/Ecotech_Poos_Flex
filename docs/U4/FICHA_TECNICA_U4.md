# Ficha técnica — EcoTech Flex, Unidad 4

**Asignatura:** TI3021 Programación Orientada a Objeto Seguro
**Evaluación:** Formativa N.º 3 — Unidad 4
**Integrante:** Luckas Araya («ATEZ») — trabajo individual
**Repositorio:** https://github.com/AtezDev/Ecotech_Poos_Flex (rama `u4-evolucion`, fusionada en `main`)
**Jira:** *(pegar enlace del tablero)*
**Commit de inicio de Unidad 4:** `44d2b67` (act v6)
**Commit final:** *(pegar hash al entregar)*

## 1. Propósito

EcoTech Flex registra horas trabajadas por empleado en proyectos. En la Unidad 4 las horas pasan por una revisión: quedan **pendientes**, el administrador las **aprueba** o **rechaza** con motivo, el empleado **corrige** las rechazadas, y el administrador **cierra** el proyecto cuando no quedan pendientes.

## 2. Decisiones de diseño

| Decisión | Razón |
|----------|-------|
| `registro_tiempo` se relaciona directo con `empleado` y `proyecto`. | Pedido en la revisión: la asignación no debe ser una FK compuesta. |
| La tabla `empleado_proyecto` se mantiene para la asignación. | Representa la relación N:M del UML. |
| La asignación se valida en el DAO y en el servicio. | Sin FK compuesta, la regla debe ser explícita. |
| Reglas de permiso en `servicios/horas.py`. | El menú no es la última barrera. |
| Migración idempotente de bases antiguas. | No perder datos de unidades anteriores. |
| Desasignar un empleado con registros queda bloqueado. | Evita registros huérfanos de asignación. |

## 3. Arquitectura

Capas: `dominio` (reglas de estado) → `persistencia` (DAO con parámetros) → `servicios` (permisos y reglas de la Unidad 4) → `presentacion` (menús). `main.py` solo arranca la aplicación.

Diagramas en `docs/U4/diagramas/`:
- `BPMN_P1.drawio` — Registro de horas.
- `BPMN_P2.drawio` — Revisión y corrección.
- `BPMN_P3.drawio` — Cierre y resumen.
- `CASOS_DE_USO_U4.drawio` — Casos de uso con actores Empleado y Administrador.
- `UML_CLASES_U4.drawio` — Diagrama de clases del dominio (generado desde el código de la rama).
- `MODELO_BD_U4_v2.drawio` — Modelo de base de datos (pendiente de incluir en el repositorio; ver nota al final).

## 4. Requerimientos

Ver `REQUERIMIENTOS_U4.md`: RF01–RF15, RNF01–RNF10 e historias HU01–HU06.

## 5. Seguridad aplicada

- Contraseñas con hash bcrypt; nunca en texto plano.
- SQL parametrizado en todos los DAO.
- Roles `admin` y `empleado`; el servicio exige sesión y rol.
- Propietario: el empleado solo opera sobre sus registros.
- Estados protegidos: `aprobado` no se edita; proyecto cerrado no admite cambios.
- Secretos en `.env` (no versionado).
- Accesos denegados demostrados en `tests/test_unidad4.py` (C1, C3, C6, C7, C9).

## 6. Pruebas

Ver `PRUEBAS_U4.md`. Suite: 236 pruebas OK en SQLite. Humo: 10/10 y 3/3 en SQLite y MariaDB 10.11, con verificación tras reiniciar.

## 6.1 Datos de demostración

Un administrador (`admin`, clave en `ADMIN_PASSWORD`) y dos empleados con cuenta (`ana`, `luis`, clave en `DEMO_EMPLEADO_PASSWORD`). Los datos son ficticios y las claves viven solo en `.env`.

## 7. Revisión crítica de una sugerencia de IA

**Sugerencia recibida:** mantener la FK compuesta en `registro_tiempo` porque «garantiza la asignación en la base».

**Análisis:** la FK compuesta sí garantiza la asignación, pero obliga a que `registro_tiempo` dependa de la tabla puente y no de empleado y proyecto directamente. Eso contradice la revisión pedida. Además, la FK compuesta no protegía el estado del proyecto, que debía bloquearse igual.

**Decisión:** se usan FK directas más una comprobación explícita de asignación en DAO y servicio.

**Prueba que respalda la decisión:** `test_26_direct_fk_registro_tiempo` (FK directas rechazan IDs inexistentes) y `test_c9_registro_exige_asignacion`.

## 8. Limitaciones conocidas

- En bases antiguas, la FK compuesta sigue existiendo (SQLite no permite quitarla con `ALTER`). Es compatible: el servicio ya exige la asignación.
- No hay interfaz gráfica; el uso es por consola.

## 9. Ejecución

Ver `Readme.md`, sección «Unidad 4».

---

*Nota:* el modelo de base de datos v2 (`MODELO_BD_U4_v2.drawio`) no se encontró en el espacio de trabajo de esta sesión. Debe volver a exportarse desde el archivo de Drive antes de entregar.
