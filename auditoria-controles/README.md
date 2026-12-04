# Registro de controles y acciones de auditoría

Herramienta en Python para validar un registro de controles defensivos y producir un informe JSON con acciones pendientes. La práctica toma del trabajo final de máster la secuencia de delimitar el alcance, revisar controles y evidencias, valorar los riesgos y formular recomendaciones. El ejemplo utiliza una agenda y equipos de aula ficticios, con identificadores de evidencia inventados.

## Herramientas, alcance y descarga

Valida el registro y ordena las actuaciones pendientes. La escala es didáctica. A mí me corresponde valorar el impacto y revisar las evidencias.

[Descarga el código en ZIP](https://github.com/javieralvarezcid/fundamentos-ciberseguridad/archive/refs/heads/main.zip) e instala [Python](https://www.python.org/downloads/). Descomprime el ZIP, abre una terminal en `auditoria-controles` y ejecuta `python3 auditoria.py ejemplo.csv`. Consulta [el archivo principal](auditoria.py).

## Ejecutar

```sh
python3 auditoria.py ejemplo.csv
python3 -m unittest -v
```

La muestra produce tres controles, uno conforme y dos acciones, con prioridades 9 y 4. La prioridad es probabilidad por impacto, ambas en una escala didáctica de 1 a 3. Cada control evaluado exige una referencia de evidencia y cada control pendiente o no conforme exige una acción. El informe indica un error de entrada con código de salida 2.

Para usarlo en una práctica, define los activos y el alcance, asigna responsables, registra el resultado observado y repite la comprobación tras aplicar las medidas. El valor de prioridad orienta el orden de revisión. La valoración y la interpretación de las evidencias corresponden a quien realiza la auditoría.

Código bajo [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).
