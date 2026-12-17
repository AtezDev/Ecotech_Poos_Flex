# Guía de pendientes — entrega Unidad 4 (jueves)

Trabajo individual (Luckas Araya). Todo lo de hoy se hace hoy.

## Ya listo en el repositorio
- Reglas de la Unidad 4 (estados, revisión, corrección, cierre, resumen, protección del cierre).
- Cuentas de demo: admin, ana, luis (clave en `.env`: `ADMIN_PASSWORD`, `DEMO_EMPLEADO_PASSWORD`).
- Pruebas: 253 OK en SQLite; 18 de la Unidad 4 incluyen C1 a C9, migración y scripts SQL.
- Humo en MariaDB 10.11 con verificación tras reiniciar (`docs/U4/evidencia/`).
- Scripts SQL de ambos motores (`docs/U4/scripts/`), generados desde el código.
- Modelo físico (`docs/U4/diagramas/MODELO_BD_U4_FISICO.drawio`) y UML de clases.
- Ficha técnica en Markdown y Word (`FICHA_TECNICA_U4.docx`).

## Hoy (antes de dormir)
1. **Preguntas al profesor** (ver lista abajo). Envíalas hoy.
2. **Jira:** crea el tablero. Carga HU01 a HU06 desde `REQUERIMIENTOS_U4.md`, con prioridad y criterio de aceptación. Crea tareas por iteración con responsable (tú), resultado esperado y evidencia (commit o prueba). Copia el enlace.
3. **Ficha:** en `FICHA_TECNICA_U4.docx` reemplaza `*(pegar enlace del tablero)*` por el enlace de Jira y revisa la portada (3 a 4 páginas de desarrollo).
4. **Pull Request** (ver sección abajo).
5. **Ensayo de demo:** configura `.env`, corre las semillas y recorre: registro → rechazo → corrección → aprobación → cierre → resumen → acceso denegado.

## Mañana (miércoles) y jueves
6. Ajusta casos de uso y BPMN según respuesta del profesor (`CASOS_DE_USO_U4.drawio`, `BPMN_P1..P3.drawio`).
7. Completa la bitácora de clases 1 y 2 en `BACKLOG_Y_BITACORA_U4.md`.
8. Pega el hash final del commit en la ficha.
9. Entrega según lo que indique AAI: documento con enlaces al repositorio y a Jira.
10. Prepara la explicación individual: predice un caso válido y uno denegado, y explica dónde se guarda cada estado y qué pasa al reiniciar.

## Pull Request explicado
Un Pull Request (PR) es una propuesta en GitHub para fusionar una rama en `main`. Se abre desde la rama de trabajo, muestra los cambios y queda registrada la revisión. La guía pide no hacer push directo a `main`.
1. GitHub > pestaña **Pull requests** > **New pull request**.
2. Base: `main`. Compare: `u4-evolucion`. Pulsa **Create pull request**.
3. Título: "Unidad 4: estados de revisión y cierre de proyectos". En la descripción escribe qué cambia y cómo se probó (234/253 pruebas, humo en SQLite y MariaDB).
4. Como trabajas solo, deja una revisión propia documentada en el PR (qué revisaste, qué corregiste), y confirma con el profesor si eso cumple el criterio 5.
5. Anota en la ficha el enlace del PR.

Nota: `main` ya tiene los cambios previos fusionados directamente; eso no se puede deshacer sin reescribir el historial. Decláralo en la ficha como parte del registro.

## Preguntas para el profesor (hoy)
1. Como trabajo individual, ¿la revisión del criterio 5 se acepta con un PR con revisión propia documentada?
2. ¿El diagrama de clases UML debe incluir solo el dominio de horas, o también Usuario, Clima e Indicador?
3. ¿Qué formato quiere para el enlace de Jira (tablero público, invitación o exportación)?
4. ¿El modelo físico debe incluir los scripts en el documento o basta con enlazarlos desde el repositorio?
5. ¿Las pruebas van como tabla en la ficha o también con capturas de la ejecución?

## Checklist final (actualizado el 16-dic)
- [ ] Jira: subtareas de escenarios (18) con el texto de `JIRA_ESCENARIOS_CON_CODIGO.md`
- [ ] Jira: etiquetas RF/RNF en cada historia; RF01-RF15 y RNF01-RNF10 como tareas vinculadas
- [ ] Jira: tareas técnicas (9), todo movido a «Sprint 1 · Unidad 4», sprint iniciado, enlace copiado
- [ ] Pegar enlace de Jira en la ficha y en el anexo C del informe técnico
- [ ] Revisar tú los diagramas (BPMN P1-P3, modelo físico) en draw.io
- [ ] Abrir el Pull Request `u4-evolucion` → `main` con revisión propia documentada
- [ ] Pegar hash final del commit y enlace del PR (anexo C del informe y ficha)
- [ ] Bitácora de clases 1 y 2 en `BACKLOG_Y_BITACORA_U4.md`
- [ ] Ensayar la demo dos veces (sección 12.3 del informe)
- [ ] Repasar `DEFENSA_U4.md` (recuerdo activo)
