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
