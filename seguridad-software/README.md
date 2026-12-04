# Seguridad del software · UOC

Recorrido de Javier Álvarez Cid por los cuatro retos del Máster Universitario en Ciberseguridad y Privacidad. La utilidad de esta página es una demostración independiente con expedientes ficticios.

## Herramientas, alcance y descarga

Me permite comprobar si una política concede y deniega permisos tal como espero. El JSON simula el contexto. Una aplicación real obtiene identidad y expediente de fuentes controladas por el servidor.

[Descarga el código en ZIP](https://github.com/javieralvarezcid/fundamentos-ciberseguridad/archive/refs/heads/main.zip) e instala [Python](https://www.python.org/downloads/). Descomprime el ZIP, abre una terminal en `seguridad-software` y ejecuta `python3 autorizacion.py --probar`. Consulta [el archivo principal](autorizacion.py).

## Los cuatro retos

| Reto | Trabajo realizado |
| --- | --- |
| **1. Ensamblador y memoria** | Interpreté instrucciones y observé cómo cambian los registros y la pila durante la ejecución de un programa de laboratorio. |
| **2. Código seguro** | Analicé cómo el tratamiento de cadenas y los límites de memoria afectan a un programa. Revisé dónde validar entradas y qué condiciones debía comprobar. |
| **3. Diseño seguro y pruebas** | Relacioné requisitos y amenazas con medidas de diseño, controles del ciclo de desarrollo y pruebas de verificación. |
| **4. Análisis de un binario** | Documenté el comportamiento del programa de la práctica y contrasté observaciones sobre la pila y la memoria. |

## Demostración · Pruebas de una política de autorización

[autorizacion.py](autorizacion.py) evalúa solicitudes ficticias de lectura o edición. Requiere Python 3 y usa su biblioteca estándar. Se puede ejecutar sin conexión.

| Operación | Condición de autorización |
| --- | --- |
| Leer | Cuenta activa con rol lector o editor, expediente del mismo equipo y estado reconocido. |
| Editar | Cuenta activa con rol editor, expediente propio del mismo equipo y en borrador. |

Cualquier acción, rol o estado desconocido se deniega. Los datos mal formados se rechazan antes de aplicar la política. Un sistema real debe obtener la identidad y el rol de una sesión validada y cargar el equipo, titular y estado desde su propio almacén. En este ejercicio, el JSON simula esos datos para comprobar la decisión.

### Ejecutar y comprobar

~~~sh
python3 autorizacion.py --ejemplo > solicitud.json
python3 autorizacion.py solicitud.json
python3 autorizacion.py --probar
~~~

El ejemplo devuelve:

~~~json
{"permitido": true, "motivo": "edicion_autorizada"}
~~~

Cambia únicamente el equipo del expediente de «norte» a «sur». La misma orden devuelve «equipo_distinto» y termina con código 1. Los códigos de salida son 0 para acceso permitido, 1 para acceso denegado y 2 para entrada inválida.

Las pruebas comprueban 12 decisiones y 6 casos de formato. Para revisar una modificación, ejecuta la suite y confirma que se conservan las denegaciones para otros equipos, expedientes de otro titular y expedientes cerrados.

La práctica traslada al código el paso de definir una comprobación y conservar su resultado, descrito en la [demostración de auditoría del TFM](https://javieralvarezcid.github.io/tfm-auditoria.html). Código bajo [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).
