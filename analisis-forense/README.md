# Análisis Forense Informático · UOC

Recorrido de Javier Álvarez Cid por tres prácticas del Máster Universitario en Ciberseguridad y Privacidad. La utilidad de este repositorio se acompaña de un ejemplo creado con datos ficticios.

## Herramientas, alcance y descarga

Con Autopsy reviso artefactos de una imagen. Con Python ordeno CSV en UTC y puedo volver a la fuente. Requiere CSV normalizados. Desfases, coincidencias y causas requieren evidencia adicional.

[Descarga el código en ZIP](https://github.com/javieralvarezcid/fundamentos-ciberseguridad/archive/refs/heads/main.zip) e instala [Python](https://www.python.org/downloads/). Descomprime el ZIP, abre una terminal en `analisis-forense` y ejecuta `python3 cronologia.py --probar`. Consulta [el archivo principal](cronologia.py) y [Autopsy](https://www.autopsy.com/download/) para abrir imágenes forenses.

## Las tres prácticas

| Práctica | Trabajo realizado |
| --- | --- |
| **1. Fundamentos y custodia** | Examiné el papel de la cadena de custodia, las huellas y los metadatos. Distinguí evidencias de disco, memoria y otros datos volátiles dentro de una investigación. |
| **2. Adquisición y análisis** | Documenté la adquisición y verificación de evidencias y examiné artefactos de memoria, archivos y capturas de tráfico del entorno de prácticas. |
| **3. Análisis e informe pericial** | Trabajé con una imagen de disco y Autopsy. Organicé artefactos y marcas temporales, vinculé observaciones con evidencias y redacté conclusiones con sus limitaciones. |

## Demostración · Cronología forense en UTC

[cronologia.py](cronologia.py) combina exportaciones CSV ya normalizadas y entrega un informe JSON. Conserva la marca original, el archivo y la primera línea física de cada registro. Calcula la huella SHA-256 de los bytes de cada CSV antes de informar sobre sus eventos. El programa lee las fuentes y escribe el informe por la salida estándar.

### Reproducir un caso ficticio

Guarda estos dos archivos en UTF-8 junto al programa. El esquema tiene tres columnas y exige que cada marca declare su desplazamiento respecto a UTC, como en los ejemplos.

**equipo.csv**

~~~csv
marca_temporal,tipo,detalle
2025-01-15T10:00:00+01:00,acceso,Inicio de sesión de prueba
~~~

**servidor.csv**

~~~csv
marca_temporal,tipo,detalle
2025-01-15T09:00:00Z,aplicacion,Confirmación de prueba
2025-01-15T08:59:59Z,servicio,Arranque simulado
~~~

~~~sh
python3 cronologia.py equipo.csv servidor.csv > cronologia.json
python3 cronologia.py --probar
~~~

El informe empieza por «Arranque simulado» y sitúa los otros dos eventos en el mismo segundo UTC. En un empate, el nombre de archivo y la línea fijan un orden de presentación reproducible. Una coincidencia de marcas por sí sola deja pendiente la relación causal y la comparación entre relojes. Si falta la zona, el programa identifica el archivo y la línea, y termina con código 2 sin emitir un informe parcial.

La utilidad usa la biblioteca estándar de Python y trabaja sobre CSV preparados para el análisis. La extracción de artefactos, el desfase de relojes y la custodia de las fuentes se documentan aparte. Las pruebas cubren cambios de día, fracciones, empates, huellas, líneas múltiples y entradas inválidas.

[Herramienta de integridad SHA-256](../practica-integridad/) · [Metodología de auditoría del TFM](https://javieralvarezcid.github.io/tfm-auditoria.html) · [Código bajo Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)
