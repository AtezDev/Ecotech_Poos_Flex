# Preparación de la defensa — Unidad 4

Cómo usar este documento (recuerdo activo): **tapa la respuesta, contesta en voz alta con tus palabras y luego compara.** Repite las que falles mañana por la mañana y de nuevo antes de la defensa.

## 1. La explicación en un minuto (técnica Feynman)

> «Antes, las horas que registraba un empleado contaban de inmediato. Ahora cada registro entra como *pendiente*. El administrador lo aprueba o lo rechaza con un motivo. Si lo rechaza, el empleado lo corrige y vuelve a pendiente. Un aprobado ya no se toca. Cuando no quedan pendientes, el administrador cierra el proyecto y desde ahí no se puede cambiar nada, solo consultar. El resumen suma solo lo aprobado. Todo se guarda en la base, así que si cierro y abro el programa, sigue igual.»

## 2. Palacio de la memoria: recorrido por la «casa» del programa

Imagina cuatro pisos. En cada piso hay un guardia y un objeto.

| Piso | Capa | Guardia (qué hace) | Objeto que ves |
|---|---|---|---|
| 4 (azotea) | Presentación | El recepcionista: solo pregunta y muestra mensajes | Un mostrador con un cuaderno (menús) |
| 3 | Servicios | El jefe de seguridad: revisa carnet y rol antes de dejar pasar | Un torniquete (permisos) |
| 2 | Dominio | El contador: no deja anotar horas negativas ni rechazos sin motivo | Una calculadora (validaciones y estados) |
| 1 (sótano) | Persistencia | El archivista: guarda y busca en la bodega con formularios sellados | Archivadores con candado (SQL parametrizado) |

Recorrido de «registrar horas»: subes desde el mostrador (te pide el proyecto) → el torniquete verifica que exista, esté abierto y estés asignado → la calculadora valida fecha, horas y tarea → el archivista guarda con estado *pendiente*.

## 3. Preguntas de defensa (con la respuesta clave)

### Reglas de la Unidad 4

1. **¿Qué estados tiene un registro y cómo cambian?** `pendiente`, `aprobado`, `rechazado`. Nuevo → pendiente. Pendiente → aprobado o rechazado (admin). Rechazado → pendiente (empleado corrige). Aprobado no cambia.
2. **¿Por qué un aprobado no se puede editar?** Para que el resumen sea confiable: si un empleado pudiera cambiar horas ya aprobadas, el total dejaría de ser verdad.
3. **¿Qué pasa si rechazo sin motivo?** Se rechaza la operación con «Un rechazo necesita motivo (máximo 500 caracteres).» y el registro sigue pendiente (`test_rechazo_sin_motivo_no_altera_el_registro`).
4. **¿Puede un proyecto cerrarse con un registro rechazado?** Sí: rechazado no es pendiente; ya fue resuelto por el administrador. No cuenta en el total.
5. **¿Qué se puede hacer con un proyecto cerrado?** Solo consultar (mis registros, resumen). No altas, ni correcciones, ni revisiones, ni eliminaciones.
6. **¿Qué suma el resumen?** Solo `aprobado`, agrupado por empleado, y el total. Si no hay, 0.0.
7. **¿Dónde se guarda quién revisó y cuándo?** Columnas `revisado_por` y `fecha_revision` de `registro_tiempo`.
8. **Si el empleado corrige un rechazado, ¿qué pasa con el motivo anterior?** Se borra junto con revisor y fecha de revisión; vuelve a pendiente limpio. (Limitación declarada: no hay historial.)

### Diseño

9. **¿Por qué hay capas?** Para que cada cambio toque un solo lugar y las reglas se puedan probar sin menú.
10. **¿Por qué el permiso está en `servicios` y no en el menú?** Porque el menú solo oculta opciones; el servicio hace cumplir la regla aunque otro código lo llame.
11. **¿Qué hace `validar_acceso_proyecto` y por qué existe?** Valida sesión, propiedad, que el proyecto exista y esté activo, y que haya asignación, *antes* de pedir fecha, horas y tarea. Existe para que el flujo P1 no pida datos que luego no podrá guardar.
12. **¿Por qué claves foráneas directas en `registro_tiempo`?** Porque la revisión pidió que dependa directamente de empleado y proyecto. La asignación se valida explícitamente en servicio y DAO. Costo: la regla vive en el código, compensada con pruebas.
13. **¿Qué es una migración idempotente?** Agrega las columnas nuevas solo si faltan; correrla varias veces no daña datos (`test_base_antigua_gana_columnas_nuevas_sin_perder_datos`).

### Seguridad

14. **¿Cómo se guardan las contraseñas?** Como hash bcrypt con sal. Nunca en texto plano ni en el código; las claves de demo salen de variables de entorno.
15. **¿Qué es la inyección SQL y cómo la evitas?** Meter SQL a través de un dato. Se evita con consultas parametrizadas: `?` en SQLite y `%s` en MySQL; el dato nunca se concatena.
16. **Si falla la base al guardar, ¿qué ve el usuario?** «No se pudo guardar el registro. No se confirma éxito.» Sin detalles internos (RNF06) y sin mentir diciendo que se guardó.

### Pruebas

17. **¿Cuántas pruebas hay y qué cubren?** 253 en total, 23 de la Unidad 4: casos C1 a C9, flujo P1, migración, scripts SQL y cuentas demo.
18. **¿Cómo pruebas que sobrevive a un reinicio?** `test_c8` reconecta y lee con SQL; el script de humo prepara en un proceso y verifica en otro, en SQLite y MariaDB.
19. **Predice:** Luis intenta corregir un registro rechazado de Ana. *Respuesta:* `PermissionError`: «Solo puedes operar sobre tus propios registros.» y el registro no cambia (C1).
20. **Predice:** el admin cierra un proyecto que tiene 1 pendiente. *Respuesta:* «No se puede cerrar: hay 1 registro(s) pendiente(s).» y sigue activo (C4).

### Sobre el uso de IA

21. **¿Qué hizo la IA y qué hiciste tú?** Ver sección 13 del informe: la IA escribió gran parte del código y la documentación; yo definí el alcance, exigí corregir el flujo P1, revisé y edité los diagramas UML y de casos de uso, armé el backlog en Jira y revisé los resultados. Los commits de la IA figuran con su autoría.
22. **Cuéntame algo que la IA hizo mal y cómo lo corregiste.** Los diagramas BPMN y el modelo físico salían con figuras superpuestas y tildes rotas; el flujo P1 pedía datos antes de validar; los ejemplos de código de Jira usaban funciones inexistentes. Se corrigieron y se verificaron con una comprobación automática.
23. **¿Qué sugerencia rechazaste?** Mantener la FK compuesta en `registro_tiempo` (sección 14 del informe).

## 4. Repetición espaciada: plan hasta la defensa

| Cuándo | Qué hacer | Tiempo |
|---|---|---|
| Hoy, antes de dormir | Leer secciones 1 y 2; contestar en voz alta las preguntas 1 a 8 | 20 min |
| Mañana, al despertar | Preguntas 9 a 16 tapando la respuesta | 20 min |
| Mañana, antes de salir | Preguntas 17 a 23 y la explicación en un minuto | 20 min |
| Justo antes de defender | Ensayar la demo (sección 12.3 del informe) completa una vez | 10 min |

## 5. Demo: qué tener abierto

1. Terminal en la carpeta del proyecto, con `.env` listo (no lo muestres en pantalla).
2. Base limpia: borra `ecotech_practica.db` antes de empezar si quieres partir de cero y corre las semillas.
3. Segunda terminal con `git log --oneline` y el repositorio en GitHub abierto.
4. Jira abierto en el tablero del sprint.
5. El informe PDF abierto en el índice.
6. Plan B si falla algo en vivo: `python -m pytest -q tests/test_unidad4.py` demuestra cada regla sin menús.
