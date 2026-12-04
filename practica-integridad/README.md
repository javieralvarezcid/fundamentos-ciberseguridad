# Integridad de evidencias digitales

Utilidad local para calcular SHA-256 de un archivo y contrastarlo con una huella de referencia. Requiere Python 3.11 o posterior y utiliza la biblioteca estándar.

```sh
printf abc > ejemplo.txt
python3 integridad.py ejemplo.txt
python3 integridad.py ejemplo.txt --esperado ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
python3 -m unittest -v
```

El archivo del ejemplo contiene tres bytes sintéticos. La salida estándar contiene la huella y la salida de diagnóstico indica si coincide. Códigos: 0 para éxito o coincidencia, 1 para discrepancia y 2 para error de uso o lectura.

## Herramientas, alcance y descarga

Detecta si cambian los bytes de una copia e identifica diferencias entre carpetas. Necesita una huella de referencia fiable. La procedencia y la cadena de custodia se documentan aparte.

[Descarga el código en ZIP](https://github.com/javieralvarezcid/fundamentos-ciberseguridad/archive/refs/heads/main.zip) e instala [Python](https://www.python.org/downloads/) 3.11 o posterior. Descomprime el ZIP, abre una terminal en `practica-integridad` y ejecuta `python3 -m unittest -v`. Consulta [el archivo principal](integridad.py).

## Uso en un flujo forense

1. Trabaja sobre una copia estable adquirida siguiendo el procedimiento del caso.
2. Guarda la huella inicial en un registro cuya integridad puedas verificar por separado.
3. Tras copiar o transferir el archivo, compara con aquella huella. Registra la fecha, la persona responsable, la versión y el resultado.

La coincidencia permite contrastar los bytes con una referencia fiable. La procedencia, la autenticación y la custodia requieren registros adicionales. La detección de cambios durante la lectura compara metadatos y sirve como comprobación complementaria.

Licencia del código: [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).


## Comprobar una carpeta completa

Prepara dos carpetas de ejemplo y guarda el manifiesto fuera de ellas.

```sh
mkdir -p ejemplo/origen ejemplo/copia
printf abc > ejemplo/origen/nota.txt
cp ejemplo/origen/nota.txt ejemplo/copia/nota.txt
python3 manifiesto.py generar ejemplo/origen > ejemplo/manifiesto.json
python3 manifiesto.py verificar ejemplo/copia ejemplo/manifiesto.json
```

La última orden imprime un informe JSON con el número de coincidencias y las listas de archivos **modificados**, **ausentes** y **añadidos**. Prueba a cambiar un archivo de la copia y vuelve a verificarlo. Los códigos de salida son 0 si coincide, 1 si hay diferencias y 2 ante un error de formato o lectura.

El manifiesto compara rutas relativas y contenidos, y omite los directorios vacíos. Los enlaces simbólicos, puntos de reanálisis y archivos especiales se rechazan. Trabaja sobre carpetas estables y conserva la referencia en un lugar protegido por separado.
