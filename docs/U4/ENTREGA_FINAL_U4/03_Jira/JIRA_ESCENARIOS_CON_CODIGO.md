# Jira — descripciones de las 18 subtareas de escenarios (con código verificado)

Cada bloque de código de este archivo se ejecuta contra una base SQLite vacía y su salida se compara con la «Salida esperada» (script `docs/U4/evidencia/verificar_escenarios_jira.py`). Lo que ves aquí funciona con el código real de la rama `u4-evolucion`.

**Contexto común** (pégalo una vez en la descripción de la épica EC-1; los escenarios lo suponen):

```python
from datetime import date
from servicios import horas as H
# Usuarios de sesión: admin (rol admin), ana y luis (rol empleado).
# Proyecto 1 activo con ana y luis asignados. Proyecto 2 activo sin asignaciones.
FECHA = date(2026, 12, 1)
```

Cómo pegar en Jira: crea la subtarea con el nombre indicado en `###`; en **Descripción** pega el texto «Qué prueba», «Por qué», el bloque de código y la «Salida esperada».

---

## EC-2 · HU01 — Registrar mis horas en un proyecto asignado

### HU01 · Escenario ideal

**Qué prueba:** una empleada asignada a un proyecto activo registra horas y el registro queda `pendiente`.
**Por qué:** es el camino feliz del flujo P1. Demuestra que nada se aprueba solo: todo registro nuevo entra a revisión (RF01).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Diseño de módulo")
print(f"Registro enviado para revisión. ID: {r.id} (estado: {r.estado})")
```

Salida esperada:
```
Registro enviado para revisión. ID: 1 (estado: pendiente)
```

### HU01 · Escenario completado

**Qué prueba:** el registro guardado aparece en «Ver mis registros» como `pendiente`, sin motivo ni revisor.
**Por qué:** confirma que el dato quedó persistido completo y que el estado inicial es el correcto (RF01, RF14).

```python
H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Diseño de módulo")
r = H.mis_registros(ana)[-1]
print(r.estado, r.motivo_rechazo, r.revisado_por, r.horasTrabajadas)
```

Salida esperada:
```
pendiente None None 4.0
```

### HU01 · Escenario no completado

**Qué prueba:** cinco entradas que deben rechazarse sin guardar nada: proyecto inexistente, proyecto cerrado, empleado sin asignación, horas en cero y falla al guardar.
**Por qué:** el flujo P1 valida antes de pedir datos y antes de escribir. Si falla el guardado, el mensaje no revela detalles de la base y no confirma un éxito falso (RF02, RNF06).

```python
# 1) Proyecto inexistente
try:
    H.validar_acceso_proyecto(ana, ana.empleado_id, 9999)
except ValueError as e:
    print(e)

# 2) Proyecto cerrado (el 2 no tiene pendientes, se puede cerrar)
H.cerrar_proyecto(admin, 2)
try:
    H.validar_acceso_proyecto(ana, ana.empleado_id, 2)
except ValueError as e:
    print(e)

# 3) Proyecto activo pero sin asignación de la empleada
from dominio.proyecto import Proyecto
from persistencia.proyecto_dao import ProyectoDAO
otro = ProyectoDAO.insertar(Proyecto("Otro", "Sin asignar", FECHA))
try:
    H.validar_acceso_proyecto(ana, ana.empleado_id, otro.id)
except ValueError as e:
    print(e)

# 4) Horas en cero
try:
    H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 0, "Diseño")
except ValueError as e:
    print(e)

# 5) Falla de la base al guardar (simulada)
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
original = RegistroTiempoDAO.insertar
def falla(_registro):
    raise Exception("detalle interno de la base")
RegistroTiempoDAO.insertar = staticmethod(falla)
try:
    H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 2, "Diseño")
except RuntimeError as e:
    print(e)
finally:
    RegistroTiempoDAO.insertar = original
print(len(H.mis_registros(ana)))
```

Salida esperada:
```
El proyecto no existe.
El proyecto está cerrado: no admite cambios en sus registros.
El empleado no está asignado al proyecto.
Las horas deben ser mayores que cero.
No se pudo guardar el registro. No se confirma éxito.
0
```

---

## EC-3 · HU02 — Ver el motivo de un rechazo y corregirlo

### HU02 · Escenario ideal

**Qué prueba:** la empleada ve su registro rechazado con el motivo escrito por el administrador.
**Por qué:** sin motivo visible, el rechazo no le sirve para corregir (RF06, RF07).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 3, "Tarea")
H.revisar_registro(admin, r.id, False, "Falta descripción")
v = H.mis_registros(ana)[0]
print(v.estado, "|", v.motivo_rechazo)
```

Salida esperada:
```
rechazado | Falta descripción
```

### HU02 · Escenario completado

**Qué prueba:** la empleada corrige el registro rechazado de un proyecto activo y lo reenvía; vuelve a `pendiente` y se borran motivo y revisor.
**Por qué:** cierra el ciclo rechazar → corregir → volver a revisar (RF08).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 3, "Tarea")
H.revisar_registro(admin, r.id, False, "Falta descripción")
H.corregir_mi_registro(ana, r.id, FECHA, 5, "Tarea con detalle")
v = H.mis_registros(ana)[0]
print(v.estado, v.horasTrabajadas, v.motivo_rechazo, v.revisado_por)
```

Salida esperada:
```
pendiente 5.0 None None
```

### HU02 · Escenario no completado

**Qué prueba:** intentar corregir un registro que sigue `pendiente`, y uno cuyo proyecto ya está cerrado.
**Por qué:** solo se corrige lo rechazado y un proyecto cerrado no admite cambios (RF08, RF11).

```python
pend = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 2, "A")
try:
    H.corregir_mi_registro(ana, pend.id, FECHA, 3, "B")
except ValueError as e:
    print(e)

rech = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 2, "C")
H.revisar_registro(admin, rech.id, False, "Motivo")
H.revisar_registro(admin, pend.id, True)
H.cerrar_proyecto(admin, 1)
try:
    H.corregir_mi_registro(ana, rech.id, FECHA, 3, "D")
except ValueError as e:
    print(e)
```

Salida esperada:
```
Solo puedes corregir registros rechazados.
El proyecto está cerrado: no admite cambios en sus registros.
```

---

## EC-4 · HU03 — Aprobado inmutable para el empleado

### HU03 · Escenario ideal

**Qué prueba:** un registro aprobado se ve como `aprobado` con revisor y fecha de revisión.
**Por qué:** deja constancia de quién revisó y cuándo (RF09, RNF09).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, r.id, True, None, date(2026, 12, 14))
v = H.mis_registros(ana)[0]
print(v.estado, v.revisado_por, v.fecha_revision)
```

Salida esperada:
```
aprobado admin 2026-12-14
```

### HU03 · Escenario completado

**Qué prueba:** las horas del registro aprobado suman en el resumen del proyecto.
**Por qué:** un aprobado debe contar; si no contara, la aprobación no tendría efecto (RF13).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
print(H.resumen_proyecto(admin, 1)["total"])
H.revisar_registro(admin, r.id, True)
print(H.resumen_proyecto(admin, 1)["total"])
```

Salida esperada:
```
0.0
4.0
```

### HU03 · Escenario no completado

**Qué prueba:** la empleada intenta modificar un registro aprobado.
**Por qué:** regla de integridad: un aprobado no cambia, para que el resumen sea confiable (RF09).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, r.id, True)
try:
    H.corregir_mi_registro(ana, r.id, FECHA, 9, "Cambio")
except PermissionError as e:
    print(e)
print(H.mis_registros(ana)[0].horasTrabajadas)
```

Salida esperada:
```
Los registros aprobados no se pueden editar.
4.0
```

---

## EC-5 · HU04 — Aprobar o rechazar registros pendientes

### HU04 · Escenario ideal

**Qué prueba:** el administrador aprueba un registro pendiente.
**Por qué:** es la acción principal de revisión (RF05).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
print(len(H.listar_pendientes(admin)))
reg = H.revisar_registro(admin, r.id, True)
print(f"Registro {reg.id} marcado como {reg.estado}.")
print(len(H.listar_pendientes(admin)))
```

Salida esperada:
```
1
Registro 1 marcado como aprobado.
0
```

### HU04 · Escenario completado

**Qué prueba:** rechazo con un motivo de 500 caracteres, el máximo permitido.
**Por qué:** prueba el límite superior: el motivo se guarda completo y el registro pasa a `rechazado` (RF06).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
reg = H.revisar_registro(admin, r.id, False, "a" * 500)
print(f"Registro {reg.id} marcado como {reg.estado}.", len(reg.motivo_rechazo))
```

Salida esperada:
```
Registro 1 marcado como rechazado. 500
```

### HU04 · Escenario no completado

**Qué prueba:** rechazar sin motivo, rechazar con 501 caracteres y que un empleado intente revisar.
**Por qué:** el motivo es obligatorio para que la empleada sepa qué corregir, y la revisión es solo del administrador porque el permiso se comprueba en el servicio (RF06, RNF03).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
for motivo in ("   ", "a" * 501):
    try:
        H.revisar_registro(admin, r.id, False, motivo)
    except ValueError as e:
        print(e)
try:
    H.revisar_registro(luis, r.id, True)
except PermissionError as e:
    print(e)
print(H.mis_registros(ana)[0].estado)
```

Salida esperada:
```
Un rechazo necesita motivo (máximo 500 caracteres).
Un rechazo necesita motivo (máximo 500 caracteres).
Acción solo para administrador.
pendiente
```

---

## EC-6 · HU05 — Cerrar un proyecto sin pendientes

### HU05 · Escenario ideal

**Qué prueba:** el administrador cierra un proyecto sin registros pendientes.
**Por qué:** cierre normal; el proyecto queda `cerrado` con fecha de cierre y bloquea cambios (RF10, RF11).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, r.id, True)
p = H.cerrar_proyecto(admin, 1, date(2026, 12, 15))
print(p.estado, p.fecha_cierre)
```

Salida esperada:
```
cerrado 2026-12-15
```

### HU05 · Escenario completado

**Qué prueba:** un proyecto con un solo registro rechazado se cierra sin problema; las consultas siguen disponibles y el rechazado no suma.
**Por qué:** un rechazado ya fue resuelto por el administrador, así que no bloquea el cierre; y cerrar no impide consultar (RF10, RF12).

```python
r = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, r.id, False, "No corresponde")
H.cerrar_proyecto(admin, 1)
print(len(H.mis_registros(ana)), H.resumen_proyecto(admin, 1)["total"])
```

Salida esperada:
```
1 0.0
```

### HU05 · Escenario no completado

**Qué prueba:** cerrar con un registro pendiente, y cerrar un proyecto que ya está cerrado.
**Por qué:** cerrar con pendientes dejaría horas sin revisar; cerrar dos veces no tiene sentido (RF10).

```python
H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 4, "Tarea")
try:
    H.cerrar_proyecto(admin, 1)
except ValueError as e:
    print(e)
H.cerrar_proyecto(admin, 2)
try:
    H.cerrar_proyecto(admin, 2)
except ValueError as e:
    print(e)
```

Salida esperada:
```
No se puede cerrar: hay 1 registro(s) pendiente(s).
El proyecto ya está cerrado.
```

---

## EC-7 · HU06 — Ver el total aprobado por empleado

### HU06 · Escenario ideal

**Qué prueba:** el resumen muestra horas aprobadas por empleado y el total.
**Por qué:** es el reporte que justifica la revisión: horas confirmadas por persona (RF13).

```python
a = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 3, "Tarea")
b = H.registrar_horas(luis, luis.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, a.id, True)
H.revisar_registro(admin, b.id, True)
res = H.resumen_proyecto(admin, 1)
for id_emp, nombre, horas in res["filas"]:
    print(f"Empleado {id_emp} ({nombre}): {horas} h")
print(f"Total aprobado: {res['total']} h")
```

Salida esperada:
```
Empleado 1 (Ana Torres): 3.0 h
Empleado 2 (Luis Soto): 4.0 h
Total aprobado: 7.0 h
```

### HU06 · Escenario completado

**Qué prueba:** un proyecto sin horas aprobadas (hay un pendiente y un rechazado) devuelve cero, sin error.
**Por qué:** pendientes y rechazados no suman; un resumen vacío debe responder con total 0 (RF13).

```python
a = H.registrar_horas(ana, ana.empleado_id, 1, FECHA, 3, "Tarea")
b = H.registrar_horas(luis, luis.empleado_id, 1, FECHA, 4, "Tarea")
H.revisar_registro(admin, b.id, False, "No corresponde")
res = H.resumen_proyecto(admin, 1)
if not res["filas"]:
    print("Sin horas aprobadas en este proyecto.")
print(f"Total aprobado: {res['total']} h")
```

Salida esperada:
```
Sin horas aprobadas en este proyecto.
Total aprobado: 0.0 h
```

### HU06 · Escenario no completado

**Qué prueba:** un empleado intenta ver el resumen, y el administrador pide el de un proyecto inexistente.
**Por qué:** el resumen de todo el equipo es información de administración (RNF03), y un proyecto inexistente debe avisar sin caerse.

```python
try:
    H.resumen_proyecto(ana, 1)
except PermissionError as e:
    print(e)
try:
    H.resumen_proyecto(admin, 9999)
except ValueError as e:
    print(e)
```

Salida esperada:
```
Acción solo para administrador.
El proyecto no existe.
```
