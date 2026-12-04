<<<<<<< HEAD
# Uso de herramientas de IA y decisiones del estudiante — EcoTech Solutions
Este documento registra el uso de herramientas de IA en el desarrollo de EcoTech Solutions. El trabajo fue individual: el estudiante estudió cada clase, revisó las propuestas, decidió cuáles aceptar, modificar o descartar, y ejecutó y verificó los cambios en su propio computador.

**ChatGPT** acompañó el aprendizaje y la revisión progresiva del código durante las primeras clases, y luego en la comprensión de Git/GitHub, la arquitectura y la correspondencia con el UML, preguntas y aprendizajes sobre las Semillas y Api's


Las pruebas de la API real se hicieron en el computador del estudiante, porque el entorno del asistente no tenía acceso a la API.

## 1. Contexto y responsabilidad del desarrollo

EcoTech Solutions fue desarrollado como un trabajo individual. La responsabilidad sobre el avance del proyecto, el trabajo realizado en clases y en casa, las decisiones de implementación, los cambios efectuados en el repositorio y la comprobación del funcionamiento correspondió al estudiante.

Durante el desarrollo se utilizó ChatGPT como herramienta de apoyo para el aprendizaje, la revisión técnica, el análisis de posibles mejoras y la actualización progresiva de la documentación del proyecto.

Su función fue explicar los contenidos vistos en clases, ayudar a comprender la estructura del proyecto, revisar el código que el estudiante iba desarrollando, proponer alternativas cuando se detectaban errores o inconsistencias y mantener actualizado el README del repositorio de acuerdo con los avances que se iban realizando.

El proyecto no se construyó delegando su desarrollo completo a una herramienta de IA. El estudiante trabajó con los contenidos y materiales de apoyo entregados por el profesor, desarrolló y modificó el código en clases y en su casa, realizó las operaciones en su propio entorno y tomó las decisiones sobre qué cambios correspondía incorporar.

ChatGPT fue utilizado como una herramienta de acompañamiento técnico y educativo durante el proceso. Su participación fue evolucionando según las necesidades del proyecto: desde la explicación de conceptos básicos y la revisión de código hasta el análisis de la estructura del repositorio, la comprobación de cambios y la actualización de la documentación.

## 2. Forma de trabajo con ChatGPT
=======
# Uso de herramientas de IA y decisiones técnicas — EcoTech Solutions

Este documento registra el uso de herramientas de IA en el desarrollo de EcoTech Solutions. El trabajo fue individual: el estudiante estudió cada clase, revisó las propuestas, decidió cuáles aceptar, modificar o descartar, y ejecutó y verificó los cambios en su propio computador.

Dos herramientas participaron, en etapas distintas:
- **ChatGPT** acompañó el aprendizaje y la revisión progresiva del código durante las primeras clases, y luego en la comprensión de Git/GitHub, la arquitectura y la correspondencia con el UML.
- **Claude** escribió la mayor parte de los cambios y pruebas de la Unidad 3 (clima, indicadores, roles, validaciones). El estudiante los copió, los ejecutó, los ajustó cuando hizo falta y decidió qué quedaba.

Las pruebas de la API real se hicieron en el computador del estudiante, porque el entorno del asistente no tenía acceso a la API.

## 1. Enfoque de trabajo y responsabilidad del estudiante

El estudiante mantuvo la responsabilidad de coordinar el trabajo entre herramientas, revisar las propuestas, decidir qué incorporar y comprobar los cambios en su entorno. Que una respuesta haya sido propuesta por una IA no la hace correcta por sí sola.

En la Unidad 3, el flujo fue este: el asistente propuso los cambios y las pruebas; el estudiante los copió al proyecto, ejecutó las pruebas y el programa en su computador, reportó los resultados y pidió correcciones cuando algo no funcionó. Los commits y los `push` a GitHub del proyecto los hizo el estudiante. El asistente ejecutó solo dos o tres, en la última etapa, a pedido del estudiante.

## 2. Apoyo de ChatGPT durante el aprendizaje y desarrollo

### 2.1 Revisión progresiva del código según los contenidos de clases
En las primeras etapas, el estudiante compartía el avance y pedía una revisión basada en lo que había aprendido hasta ese momento. ChatGPT ayudaba a examinar la lógica, explicar por qué una instrucción o estructura funcionaba de cierta manera y señalar posibles errores, omisiones o mejoras. Cuando aparecía una mejora, primero se analizaba su propósito y funcionamiento; el estudiante evaluaba si correspondía aplicarla según los requerimientos y su comprensión de la materia.

Así se trabajó de forma incremental: estudiar el concepto, revisar cómo se reflejaba en el proyecto, entender la lógica de un cambio, implementarlo personalmente y pedir después una nueva revisión para comprobar que había quedado coherente.

### 2.2 Aprendizaje de Git, GitHub y organización del repositorio
ChatGPT apoyó el aprendizaje del flujo de trabajo con Git y GitHub: consultar el estado del repositorio, registrar cambios, preparar confirmaciones (*commits*), trabajar con la rama y publicar avances. También se estudió la organización del repositorio: propósito de cada carpeta, ubicación de los módulos y relación entre archivos.

El propósito fue que el estudiante entendiera qué hacía cada comando y cómo se reflejaba en el historial y en el repositorio remoto, en lugar de copiar instrucciones sin comprenderlas.

### 2.3 Revisión del UML y correspondencia con las clases
Clase a clase se revisó el modelo UML y su relación con la implementación en Python: qué representa cada clase, sus atributos y métodos, sus relaciones y qué debía comprobarse en el código para mantener coherencia con el diseño. El diagrama UML original se mantuvo como referencia; las revisiones del código no se usaron para alterar ese modelo.

### 2.4 Comprensión de la arquitectura y del patrón DAO
Se estudió la separación de responsabilidades: por qué el acceso a datos se separa de las clases del dominio, y cómo se relacionan la presentación, los servicios, las entidades, los DAO y la conexión con la base de datos. Las explicaciones se relacionaron con ejemplos del propio proyecto para que el estudiante pudiera justificar la arquitectura.

### 2.5 Propuestas de mejora y validación posterior
Una mejora detectada se presentaba como alternativa para analizar, no como cambio automático: se explicaba el problema, la lógica de la propuesta, sus ventajas y sus posibles efectos en el resto del proyecto. Si el estudiante decidía implementarla, después pedía una nueva revisión para confirmar la coherencia del cambio, detectar errores introducidos y verificar que correspondía a lo esperado.

## 3. Trabajo con Claude en la Unidad 3

Claude propuso y escribió la mayor parte del código y de las pruebas de la Unidad 3, a partir de las preguntas del estudiante y del material de clase que él entregaba. El estudiante decidió qué incorporar, ejecutó las pruebas en su computador y pidió los ajustes. Los cambios de la Unidad 3 incluyeron:
- Roles `admin` y `empleado`, con su migración y permisos (`servicios/permisos.py`).
- Integración de la API de indicadores (UF, dólar, euro) y de la API de clima (Open-Meteo).
- Respaldo local cuando la API falla.
- Validación de entradas y manejo de errores.
- Pruebas automatizadas de esas funciones (218 pruebas en la suite actual).
- Documentación de verificación (`docs/VERIFICACION_UML_ORIGINAL.md`).

Las propuestas se aplicaban como cambios que el estudiante probaba en su computador. Cuando algo fallaba, el asistente proponía una corrección y el estudiante decidía.

## 4. Registro de decisiones (Unidad 3)

| Fecha | Propuesta del asistente | Decisión del estudiante | Resultado |
|---|---|---|---|
| 24-nov | Agregar rol (`admin`/`empleado`) a `Usuario` y reemplazar la validación por nombre | Aceptada (la pidió con la guía de Clase 7) | Migración de la tabla `usuario`; pruebas OK |
| 24-nov | Consumo de la API de indicadores con `requests`, `timeout=(3, 5)` y `raise_for_status()` | Aceptada | Pruebas con JSON ficticio OK |
| 24-nov | Tabla `indicador` con clave `(codigo, fecha)` para no duplicar datos | Aceptada | Prueba de guardar dos veces: una sola fila |
| 24-nov | Respaldo local cuando la API falla | Aceptada | Pruebas con fallas simuladas OK |
| 25-nov | Menú del empleado con ficha, indicadores y cuenta | Aceptada | Implementada |
| 26-nov | Módulo de clima con Open-Meteo (sin clave) | Aceptada | Funciona en el computador del estudiante |
| 26-nov | Adaptador de la API ajustado al formato real (`data.uf`, `data.dolar`, `data.euro`) | Aceptada tras la prueba real del estudiante | UF, dólar y euro guardados y consultados |
| 26-nov | Agregar dólar y euro (tipo de cambio) | Aceptada | Pruebas OK y consulta real OK |
| 27-nov | Opción «Modificar mis datos» para el empleado: dirección, teléfono y correo (nombre, salario, fecha e ID no se cambian) | Pedida por el estudiante | Implementada con validadores y pruebas (`test_mis_datos.py`) |
| 27-nov | Verificar correo repetido al modificar datos, en el admin y en el empleado | Aceptada | Pruebas 07 y 08 de `test_mis_datos.py` |
| 27-nov | Ocultar el detalle técnico de errores al arrancar la base de datos | Aceptada | `test_errores_seguros.py` |

## 5. Código revisado y fragmentos apoyados por IA

### 5.1 Correcciones tras revisión
- **Adaptador de la API.** El primer diseño seguía el ejemplo de la diapositiva (`codigo` y `serie`). La respuesta real tiene otra forma (`status` y `data`). El fallo se detectó en la prueba real del estudiante y se corrigió. Criterio: la prueba con el servicio real vale más que el ejemplo de la diapositiva.
- **Clave del administrador.** Se lee desde `.env` (`ADMIN_PASSWORD`) y no se escribe en el código. Criterio: no exponer credenciales.
- **Contraseñas.** Se guardan con bcrypt. Criterio: no guardar contraseñas en texto plano.
- **Mensajes de error.** No muestran trazas técnicas ni rutas. Criterio: no exponer información sensible al usuario. El arranque de la base ya no imprime el error técnico completo.

### 5.2 Fragmentos apoyados por IA y decisión tomada

| Fragmento | Origen | Decisión | Criterio técnico |
|---|---|---|---|
| `src/servicios/api_indicadores.py` (consulta y extracción) | Propuesta del asistente, con el formato del ejemplo de la diapositiva | Modificado | La respuesta real de la API tiene otra forma (`status` y `data`); se detectó en la prueba real |
| `src/servicios/api_clima.py` (Open-Meteo) | Propuesta del asistente | Aceptado tras prueba real | Sin clave, con latitud y longitud validadas |
| `src/servicios/permisos.py` (`exigir_sesion`, `exigir_admin`) | Propuesta del asistente | Aceptado | Dos niveles de control de acceso |
| `src/presentacion/menu_clima.py` (`solicitar_numero`) | Propuesta del asistente | Aceptado y reforzado | Rechaza vacío, texto, `nan`, `inf` y valores fuera de rango |
| Respaldo local de la API (`servicios/indicadores.py`, `servicios/clima.py`) | Propuesta del asistente | Aceptado | Muestra el último dato guardado; no consulta otra API |

## 6. Aportes y límites de cada herramienta

**ChatGPT** cumplió sobre todo una función de tutoría técnica, análisis y revisión iterativa:
- Explicación de conceptos de POO y revisión de su aplicación en las clases del proyecto.
- Revisión del código del estudiante según los contenidos de cada etapa.
- Análisis de la lógica de métodos, atributos, constructores y relaciones entre clases.
- Explicación de la separación por capas y del rol de los DAO.
- Apoyo para comprender Git, GitHub y la organización del repositorio.
- Revisión de la correspondencia entre el UML original y la implementación.
- Análisis de alternativas de implementación, explicando su fundamento antes de que el estudiante decidiera.
- Revisión externa de la documentación de entrega.

**Claude** escribió la mayor parte de los cambios y pruebas de la Unidad 3, y los documentos de verificación. Ejecutó pruebas en su entorno de trabajo, no en el equipo del estudiante.

**Lo que ninguna de las dos herramientas hizo:**
- No ejecutaron las pruebas ni el programa en el equipo del estudiante. Las pruebas en Windows y en MySQL/WampServer las debe repetir el estudiante.
- No se atribuye a ninguna de las dos la autoría exclusiva del proyecto ni decisiones que tomó el estudiante.

## 7. Criterios para evaluar propuestas de IA

Las propuestas se analizaron según el caso:
1. **Correspondencia con los requerimientos:** si resolvían una necesidad real de la evaluación y del sistema.
2. **Comprensión:** si el estudiante podía explicar qué hacía el cambio y por qué era necesario.
3. **Coherencia arquitectónica:** si respetaban las responsabilidades de las clases y capas existentes.
4. **Compatibilidad:** si se integraban con el código, la base de datos y el flujo existente.
5. **Seguridad y validación:** si evitaban exponer información sensible, aceptar entradas inválidas o permitir operaciones no autorizadas.
6. **Mantenibilidad:** si reducían duplicación o complejidad sin introducir abstracciones innecesarias.
7. **Verificación:** si el resultado podía revisarse por lectura del código, ejecución o pruebas.

Cuando una propuesta no se ajustaba al diseño, excedía los contenidos o requerimientos, o no podía justificarse, se modificaba o se descartaba. La decisión final fue del estudiante.

## 8. Validación de entradas y decisiones de acceso

Pedido del estudiante: que todas las entradas se validen y que ningún dato vacío, con caracteres no válidos o fuera de rango haga caer el programa o avance al paso siguiente.
>>>>>>> 160d0a9f1cb14b3168c5af3889b24691e929fe18

El trabajo con ChatGPT se realizó de manera progresiva, siguiendo los contenidos, actividades y avances de la asignatura.

<<<<<<< HEAD
El procedimiento habitual fue:

1. El estudiante avanzaba en el proyecto de acuerdo con lo aprendido en clases y con el material de apoyo entregado por el profesor.
2. Compartía el código, la estructura o el estado del repositorio para solicitar una revisión.
3. ChatGPT analizaba los antecedentes disponibles, explicaba el funcionamiento de los componentes y señalaba posibles errores, inconsistencias o aspectos que podían mejorarse.
4. Cuando correspondía, ChatGPT proponía modificaciones y explicaba su propósito, lógica y relación con los requerimientos.
5. El estudiante evaluaba las propuestas y decidía si correspondía aceptarlas, adaptarlas o descartarlas.
6. El estudiante realizaba los cambios en su propio proyecto y entorno de trabajo.
7. Posteriormente, compartía nuevamente los avances para solicitar otra revisión.
8. A partir de los cambios efectivamente realizados, ChatGPT también apoyaba la actualización del README del repositorio, manteniendo su contenido alineado con la evolución del proyecto.

Este ciclo permitió utilizar la IA como apoyo para comprender, revisar y documentar el trabajo, manteniendo al estudiante como responsable de la implementación y de las decisiones finales.

La interacción no se limitó a una única revisión general. Fue un proceso continuo en el que se analizaban los avances de cada etapa y se ajustaban las explicaciones, observaciones y documentación según el estado real del proyecto.

## 3. Actividades de aprendizaje, revisión y documentación realizadas con ChatGPT

### 3.1 Comprensión de la programación orientada a objetos

Durante las primeras etapas se trabajó en comprender cómo se construyen y organizan las clases en Python. Se revisaron conceptos como clases, objetos, atributos, constructores, métodos y relaciones entre entidades.

Las explicaciones se vincularon con las clases reales de EcoTech para comprender qué representaba cada una, qué información debía contener y qué responsabilidad debía cumplir dentro del sistema.

El objetivo fue que el estudiante pudiera explicar la lógica del código y no solamente reconocer su sintaxis. Cuando se detectaba una posible inconsistencia, se analizaba qué problema producía, por qué podía ocurrir y qué alternativa permitía corregirla sin apartarse de los requerimientos.

ChatGPT también ayudó a relacionar los conceptos teóricos vistos en clases con su aplicación práctica dentro del proyecto, facilitando la comprensión de la programación orientada a objetos a través de ejemplos vinculados directamente con EcoTech.

### 3.2 Estructura de los DAO y separación de responsabilidades

Se estudió el propósito de los DAO (*Data Access Object*) y su relación con las clases del dominio y la base de datos.

ChatGPT explicó por qué las consultas y operaciones SQL se organizan en objetos de acceso a datos, en lugar de mezclar toda la persistencia con los menús o con las entidades.

También se revisó cómo se relacionan las distintas partes del sistema: el programa principal (`main`), los menús, las clases del dominio, los servicios, los DAO y el módulo de conexión.

Se analizaron las responsabilidades de cada componente y el flujo que sigue una operación desde la interacción del usuario hasta el almacenamiento o consulta de información.

Estas revisiones ayudaron al estudiante a comprender para qué sirve cada módulo, cómo se comunican las capas y por qué una separación adecuada facilita el mantenimiento, la reutilización y la revisión del sistema.

### 3.3 Uso del archivo principal y ejecución del programa

Se trabajó en la función del archivo `main`, cómo debe iniciar y coordinar el programa, cómo se conecta con los menús y cómo ejecutar correctamente los archivos y módulos del proyecto.

También se revisó la diferencia entre iniciar la aplicación, ejecutar módulos de manera individual y ejecutar pruebas automatizadas.

El propósito fue que el estudiante comprendiera el flujo de ejecución y pudiera iniciar y comprobar el sistema de forma autónoma, identificando desde qué directorio debía ejecutar los comandos y qué resultado debía esperar.

### 3.4 UML y revisión de las clases

A medida que avanzaban las clases, se revisó el diagrama UML y se contrastó con las clases implementadas.

Se analizaron atributos, constructores, métodos, relaciones y responsabilidades para comprobar que el código mantuviera coherencia con el diseño y con los requerimientos de la evaluación.

La revisión no consistió en cambiar el diagrama para hacer que pareciera coincidir con el código. Se utilizó el UML como referencia para examinar la implementación, identificar diferencias y comprender qué debía justificarse o documentarse.

El estudiante revisó los resultados y mantuvo la responsabilidad de las decisiones sobre su proyecto.

El diagrama original se mantuvo como referencia del diseño. Las revisiones buscaron comprender la correspondencia entre el diseño y la implementación, sin modificar arbitrariamente el material original.

### 3.5 Git, GitHub y organización del repositorio

ChatGPT también se utilizó como apoyo para aprender y comprender los comandos de Git y el flujo de trabajo con GitHub.

Se estudiaron comandos para revisar el estado de los archivos, identificar cambios, preparar y registrar modificaciones mediante *commits*, consultar el historial y sincronizar el repositorio.

Asimismo, se revisó la organización de carpetas y archivos, la ubicación de los módulos y la finalidad de mantener una estructura clara.

El énfasis estuvo en comprender qué efecto tenía cada comando y cómo se reflejaba en el repositorio. Las operaciones realizadas en el equipo y en la cuenta del estudiante fueron ejecutadas por el propio estudiante.

Este aprendizaje permitió comprender mejor el control de versiones y la importancia de mantener un historial de cambios durante el desarrollo del proyecto.

### 3.6 Actualización progresiva del README del repositorio EcoTech POFLEX

Una de las contribuciones directas de ChatGPT durante el desarrollo fue la revisión y actualización progresiva del archivo `README.md` del repositorio EcoTech POFLEX.

Esta tarea se realizó de manera continua y estuvo vinculada con los avances que el estudiante iba desarrollando clase a clase. No se trató solamente de redactar una descripción inicial del proyecto, sino de mantener la documentación principal actualizada conforme evolucionaba la implementación.

La dinámica de trabajo fue la siguiente:

1. El estudiante desarrollaba nuevas partes del proyecto durante las clases o en su trabajo personal.
2. Posteriormente compartía con ChatGPT los avances, cambios realizados, código y estructura actualizada del repositorio.
3. ChatGPT revisaba los antecedentes disponibles para comprender qué componentes y funcionalidades se habían incorporado o modificado.
4. A partir de esa revisión, ChatGPT preparaba actualizaciones del README para reflejar el estado real del proyecto.
5. Se ajustaba la documentación según los avances, evitando mantener descripciones desactualizadas o presentar como implementadas funcionalidades que todavía no correspondían al estado del código.
6. El estudiante podía incorporar las actualizaciones en su repositorio y continuar trabajando sobre la siguiente etapa del proyecto.

El trabajo de actualización consideró la organización general del repositorio, la descripción del proyecto, su estructura de carpetas y módulos, las funcionalidades desarrolladas, los componentes implementados y la información necesaria para comprender y ejecutar el sistema, según los antecedentes disponibles en cada revisión.

A medida que se incorporaban nuevos avances, el README se revisaba nuevamente para mantener la coherencia entre la documentación y la implementación.

Esta labor fue importante porque permitió que la documentación no quedara limitada a describir una versión inicial del proyecto. En cambio, se fue adaptando a su evolución y a los cambios que el estudiante iba realizando.

Por lo tanto, la actualización del README constituye una contribución concreta de ChatGPT al trabajo documental del proyecto. El estudiante desarrolló las funcionalidades, realizó los cambios en su entorno y mantuvo la responsabilidad sobre el repositorio; ChatGPT revisó los avances compartidos y se encargó de preparar y actualizar el contenido documental correspondiente.

El propósito de este trabajo fue mantener una documentación clara, ordenada y coherente con el estado del proyecto, facilitando su comprensión y revisión.

### 3.7 Pruebas automatizadas y revisión de errores

Se trabajó en la comprensión de las pruebas automatizadas: para qué sirven, cómo se estructuran los casos de prueba, qué condiciones se deben comprobar y cómo interpretar los resultados.

ChatGPT ayudó a revisar y analizar pruebas del proyecto y a comprender los errores o fallos que aparecían durante su ejecución.

Se practicó la ejecución de la suite con `unittest discover` y, posteriormente, el uso de `pytest`.

El estudiante ejecutó las pruebas en su propio entorno y revisó los resultados. También se realizaron revisiones y ejecuciones de pruebas en el entorno de trabajo disponible para ChatGPT cuando los archivos y las dependencias lo permitían.

Los resultados obtenidos en un entorno no se consideraron automáticamente prueba de que la ejecución local del estudiante había sido exitosa: ambos procesos se revisaron por separado.

Cuando aparecía un error, se analizaba su mensaje, el archivo involucrado y la causa probable. Se revisaba si el problema estaba en el código, en los datos de prueba, en la configuración o en alguna dependencia.

Luego el estudiante podía realizar el ajuste y volver a ejecutar las pruebas para comprobar el resultado.

Este proceso permitió comprender que las pruebas no solo sirven para encontrar errores, sino también para verificar que los cambios realizados no afecten funcionalidades que ya estaban implementadas.

### 3.8 Revisión de la base de datos en WampServer

El estudiante trabajó con su propia instalación y entorno de base de datos mediante WampServer.

Se revisaron paso a paso las operaciones de inserción y los datos incorporados, relacionándolos con las clases y las operaciones de persistencia del sistema.

ChatGPT apoyó la comprensión de las consultas, la estructura de las tablas y la relación entre los datos y las operaciones del programa.

El estudiante realizó las operaciones en su propio entorno y comprobó los resultados allí.

La revisión buscó evitar que quedaran operaciones sin verificar y mantener coherencia entre el código, la base de datos y los requerimientos.

### 3.9 Revisión de la guía y de los requerimientos de evaluación

Durante el proceso también se solicitó a ChatGPT revisar la guía de evaluación y contrastar sus requerimientos con el avance del proyecto.

Se utilizó esa revisión para identificar qué aspectos debían estar implementados, cuáles requerían documentación y qué conceptos debía comprender el estudiante para justificar su trabajo.

La guía se utilizó como referencia para orientar las revisiones, no como sustituto del trabajo práctico.

El estudiante desarrolló las actividades y utilizó las observaciones para comprobar que el proyecto avanzara de acuerdo con lo solicitado.

## 4. Análisis crítico de las sugerencias generadas por IA

Las respuestas de una herramienta de IA se consideraron sugerencias que debían revisarse, no instrucciones que se debían copiar automáticamente.

Para evaluar una propuesta se tuvieron en cuenta los siguientes criterios:

- **Cumplimiento de los requerimientos:** que la sugerencia respondiera a una necesidad real de EcoTech y a lo solicitado en la evaluación.
- **Comprensión de la solución:** que el estudiante pudiera explicar qué hacía el cambio, cómo funcionaba y por qué podía ser necesario.
- **Coherencia con la arquitectura:** que respetara las responsabilidades de las clases, los servicios, los DAO, la conexión y los menús.
- **Compatibilidad con el proyecto:** que no rompiera funcionalidades existentes ni contradijera la estructura o los datos utilizados.
- **Calidad y mantenibilidad:** que evitara duplicación innecesaria y mantuviera el código comprensible.
- **Validación y seguridad:** que considerara entradas inválidas, errores de ejecución, acceso a datos y protección de información.
- **Comprobación:** que el cambio pudiera revisarse mediante lectura del código, pruebas o ejecución en el entorno correspondiente.
- **Coherencia documental:** que la información incorporada al README correspondiera a funcionalidades y componentes que realmente formaban parte del proyecto en el momento de la actualización.

Cuando una propuesta no se ajustaba a los contenidos, al diseño o a los requerimientos, se analizaba antes de incorporarla.

Si no aportaba una mejora clara, introducía complejidad innecesaria o no podía justificarse, correspondía no aplicarla o modificarla.

La decisión final siempre fue del estudiante.

## 5. Identificación de aportes y responsabilidad

La participación de ChatGPT se concentró en las siguientes actividades:

- Enseñar y reforzar los conceptos de programación orientada a objetos aplicados al proyecto.
- Explicar la creación y responsabilidad de las clases, sus atributos, constructores y métodos.
- Explicar el propósito de los DAO y la separación entre dominio, lógica, presentación y persistencia.
- Revisar el uso de `main`, el flujo de ejecución y la organización de los módulos.
- Apoyar el aprendizaje de Git, comandos habituales, GitHub y estructura del repositorio.
- Ayudar a comprender y revisar el UML en relación con las clases implementadas.
- Analizar el código que el estudiante iba desarrollando y señalar errores o posibles mejoras.
- Explicar cómo preparar, ejecutar e interpretar pruebas automatizadas con `unittest` y `pytest`.
- Revisar resultados de pruebas en el entorno disponible y orientar el análisis de errores.
- Apoyar la revisión de inserciones y datos en la base de datos WampServer del estudiante.
- Contrastar el avance con la guía de evaluación y señalar aspectos que debían verificarse.
- Revisar progresivamente el repositorio EcoTech POFLEX a partir de los avances compartidos por el estudiante.
- Actualizar el contenido del README conforme se incorporaban nuevas funcionalidades, cambios en la estructura y avances de implementación.
- Mantener la documentación principal alineada con el estado real del proyecto, evitando que quedara desactualizada respecto del código.

La responsabilidad del estudiante incluyó:

- El desarrollo individual del proyecto.
- El trabajo realizado en clases y en casa.
- El estudio del material y las instrucciones entregadas por el profesor.
- La implementación de las clases, métodos y funcionalidades.
- La ejecución de comandos en su equipo.
- Las operaciones realizadas sobre su repositorio y cuenta de GitHub.
- Los cambios efectuados en los archivos del proyecto.
- Las inserciones y comprobaciones en su propia base de datos.
- La ejecución local de pruebas.
- La revisión de los resultados obtenidos en su entorno.
- La evaluación de las sugerencias recibidas y la decisión final sobre su incorporación.

La actualización del README fue una tarea de apoyo documental realizada por ChatGPT a partir de los avances compartidos. Esto no significa que ChatGPT haya desarrollado las funcionalidades descritas: la documentación se actualizaba tomando como referencia el trabajo que el estudiante iba implementando.

No se atribuyen a ChatGPT operaciones realizadas por el estudiante en su computador o en sus cuentas. Tampoco se afirma que ChatGPT haya realizado todos los cambios del proyecto.

Su participación fue de apoyo formativo, revisión técnica, orientación y actualización de documentación durante el proceso.

## 6. Evidencias que respaldan el proceso

El proceso puede respaldarse mediante los siguientes tipos de evidencia disponibles en el proyecto y en el historial de trabajo:

- Conversaciones de aprendizaje y revisión sobre clases, objetos, constructores, métodos, DAO, `main` y arquitectura.
- Consultas y explicaciones sobre comandos Git, GitHub y organización del repositorio.
- Revisiones del UML y de la correspondencia entre el diseño y el código.
- Archivos de pruebas y resultados de ejecuciones con `unittest` y `pytest`.
- Cambios realizados por el estudiante entre una revisión y otra.
- Consultas y revisiones relacionadas con las operaciones de la base de datos utilizada en WampServer.
- Versiones y modificaciones del README que reflejen la actualización progresiva de la documentación.
- Revisiones del repositorio realizadas a partir de los avances que el estudiante compartía durante las distintas etapas.
- Guía de evaluación y revisiones destinadas a contrastar los requerimientos con el avance.

La actualización del README puede observarse comparando su contenido con la estructura y las funcionalidades que se fueron incorporando al repositorio.

Esta sección describe el tipo de evidencia que debe acompañar la declaración. No presenta como transcripciones literales mensajes que no hayan sido exportados o conservados en su forma original.

Los prompts exactos, fechas y resultados concretos solo deben incorporarse cuando exista un registro verificable.

## 7. Reflexión final del estudiante

La utilización de ChatGPT permitió reforzar el aprendizaje durante el desarrollo de EcoTech Solutions.

El aporte más importante fue contar con explicaciones relacionadas directamente con el código y con los contenidos de la asignatura, de modo que cada revisión ayudara a comprender mejor lo que se estaba implementando.

El proceso permitió aprender a revisar un repositorio, entender la función de las clases y los DAO, seguir el flujo del programa desde `main`, trabajar con Git y GitHub, ejecutar pruebas automatizadas, interpretar errores y comprobar operaciones con la base de datos.

Además, la actualización progresiva del README permitió mantener una documentación que acompañara la evolución del proyecto. A medida que se desarrollaban nuevas funcionalidades y se modificaba la estructura, ChatGPT revisaba los avances compartidos y actualizaba la documentación para que representara de manera más precisa el estado del repositorio.

Las sugerencias se evaluaron según los requerimientos y la comprensión del estudiante; no se incorporaron de forma automática.

El proyecto fue desarrollado individualmente por el estudiante, quien mantuvo la responsabilidad sobre su implementación, las decisiones técnicas y las verificaciones realizadas en su propio entorno.

ChatGPT fue utilizado como apoyo de aprendizaje, revisión técnica y actualización documental durante ese proceso.
=======
**Decisión del estudiante:** cualquiera puede crear su propia cuenta y cargar semillas sin ser administrador. Se conservan las restricciones por rol para menús, indicadores y administración.

**Decisión del estudiante:** los accesos `--demo` y `--listar` de `main.py` funcionan sin iniciar sesión y se documentan como comandos de desarrollo (riesgos y uso permitido en `Readme.md`). No se agrega login ni un rol `sys` por ahora.

**Decisión del estudiante:** el empleado puede modificar su dirección, teléfono y correo; nombre, salario, fecha de contrato e ID no se modifican desde su menú.

## 9. Evidencia y transparencia

Este documento describe el proceso de colaboración y aprendizaje, pero no presenta estas descripciones como transcripciones literales de prompts. Los mensajes exactos solo deben citarse cuando se disponga de su registro original.

Las conversaciones disponibles pueden asociarse con los archivos y cambios del repositorio: revisiones de código, explicaciones de arquitectura y DAO, análisis del UML, consultas sobre Git/GitHub y revisiones posteriores a cambios del estudiante. No se inventan fechas, prompts textuales, pruebas ni modificaciones que no estén respaldadas.

Los relatos del estudiante sobre sus consultas a ChatGPT son los de las secciones 2.1 a 2.5. No se agregan prompts textuales que no estén respaldados.

## 10. Pendientes que el estudiante debe revisar
- Confirmar con el profesor que el empleado puede modificar su dirección, teléfono y correo, y que nombre, salario, fecha de contrato e ID no se modifican.
- Ejecutar las pruebas en Windows y probar MySQL/WampServer antes de subir la entrega.

## 11. Reflexión del estudiante

El uso de IA fue parte de un proceso de aprendizaje progresivo. La utilidad principal no fue obtener código para copiar, sino contar con explicaciones y revisiones que permitieran entender lo desarrollado en clases y relacionarlo con un proyecto real. El estudiante contrastó las propuestas con lo aprendido, preguntó por la lógica de las soluciones, decidió cuáles tenían sentido y realizó los cambios que consideró pertinentes.

La responsabilidad por el resultado final y por las decisiones adoptadas permaneció en el estudiante.
>>>>>>> 160d0a9f1cb14b3168c5af3889b24691e929fe18
