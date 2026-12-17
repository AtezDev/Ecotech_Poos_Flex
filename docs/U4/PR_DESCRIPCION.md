## Unidad 4 — Evolución de EcoTech (revisión, corrección y cierre de horas)

**Qué cambia**
- Registros de horas nacen `pendiente`; el administrador aprueba o rechaza (motivo 1–500).
- El empleado ve el motivo y corrige sus rechazados (vuelven a `pendiente`); `aprobado` es inmutable para él.
- Cierre de proyecto solo sin pendientes; proyecto cerrado bloquea escrituras, permite consultas.
- Resumen por empleado suma solo `aprobado`.
- Migración idempotente `agregar_columnas_unidad4` (SQLite y MariaDB/MySQL) y FK directas registro_tiempo→empleado/proyecto.

**Verificación**: `python -m pytest -q` → 253 pruebas OK; 18 escenarios Jira verificados con código.

**Documentación**: carpeta `docs/U4/ENTREGA_FINAL_U4` (informe PDF/DOCX, diagramas BPMN/UML/CU/BD, capturas Jira, evidencia, SQL, código).

**Integración**: `mejoras-validacion-y-sesion` ya está incluida en esta rama; `gerente-fk` no se fusiona (main ya usa `gerente_id`).

**Uso de IA**: declarado en el informe, sección 16, según autoría real de los commits.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_012n9PKVntfEGS8NjduJsUnZ
