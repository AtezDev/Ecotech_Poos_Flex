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

En la Unidad 4 se trabajó con Claude. La declaración detallada (quién escribió qué según el historial de Git, qué decidió y revisó el estudiante, y qué se corrigió) está en la sección 13 de `docs/U4/ENTREGABLE_U4/INFORME_TECNICO_U4.md`. El uso de IA de las unidades 1 a 3 está en `docs/USO_DE_IA_Y_DECISIONES.md`.

**Informe técnico completo:** `docs/U4/ENTREGABLE_U4/INFORME_TECNICO_U4.pdf`.
