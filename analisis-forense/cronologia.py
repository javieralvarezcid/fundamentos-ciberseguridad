# SPDX-License-Identifier: Apache-2.0
"""Reconstruye una cronología UTC a partir de CSV normalizados."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


CABECERA = ["marca_temporal", "tipo", "detalle"]
MARCA = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


# Exigimos un desplazamiento explícito para que la comparación no dependa de la zona local del ordenador.
def a_utc(marca):
    if not MARCA.fullmatch(marca):
        raise ValueError("fecha ISO con segundos y zona explícita requerida")
    fecha = datetime.fromisoformat(marca.replace("Z", "+00:00"))
    return fecha.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def leer_fuente(nombre, contenido):
    texto = contenido.decode("utf-8-sig")
    lector = csv.reader(io.StringIO(texto, newline=""), strict=True)
    eventos = []
    linea = 1
    try:
        if next(lector, None) != CABECERA:
            raise ValueError("cabecera esperada: " + ",".join(CABECERA))
        while True:
            linea = lector.line_num + 1
            fila = next(lector, None)
            if fila is None:
                break
            if not fila:
                continue
            if len(fila) != 3 or any(not campo.strip() for campo in fila):
                raise ValueError("se requieren marca temporal, tipo y detalle")
            marca, tipo, detalle = fila
            eventos.append({
                "utc": a_utc(marca),
                "marca_original": marca,
                "fuente": nombre,
                "linea": linea,
                "tipo": tipo,
                "detalle": detalle,
            })
    except (csv.Error, ValueError, OverflowError) as error:
        raise ValueError(f"{nombre}, línea {linea}: {error}") from error
    return eventos


def construir(rutas):
    fuentes = {}
    eventos = []
    for ruta in rutas:
        nombre = ruta.name
        if nombre in fuentes:
            raise ValueError(f"nombre de archivo repetido: {nombre}")
        contenido = ruta.read_bytes()
        try:
            registros = leer_fuente(nombre, contenido)
        except UnicodeDecodeError as error:
            raise ValueError(f"{nombre}: se requiere texto UTF-8") from error
        fuentes[nombre] = {"sha256": hashlib.sha256(contenido).hexdigest(),
                           "eventos": len(registros)}
        eventos.extend(registros)
    # El archivo y la línea desempatan para obtener un informe reproducible. Ese orden no establece causalidad.
    eventos.sort(key=lambda e: (e["utc"], e["fuente"], e["linea"]))
    return {"fuentes": dict(sorted(fuentes.items())), "eventos": eventos}


class PruebasCronologia(unittest.TestCase):
    def test_normaliza_y_acepta_fracciones(self):
        self.assertEqual(a_utc("2025-01-15T10:00:00+01:00"), "2025-01-15T09:00:00.000000Z")
        self.assertEqual(a_utc("2025-01-15T09:00:00.01Z"), "2025-01-15T09:00:00.010000Z")
        self.assertEqual(a_utc("2025-01-15T23:59:59-01:00"), "2025-01-16T00:59:59.000000Z")

    def test_rechaza_marcas_invalidas(self):
        for marca in ("2025-01-15T09:00:00", "2025-02-29T09:00:00Z",
                      "2025-01-15T09:00:00+00:60"):
            with self.subTest(marca=marca), self.assertRaises(ValueError):
                a_utc(marca)

    def test_lineas_fisicas_y_campos_multilinea(self):
        contenido = ('marca_temporal,tipo,detalle\r\n'
                     '2025-01-15T09:00:00Z,prueba,"uno\r\ndos"\r\n'
                     '\r\n2025-01-15T09:00:01Z,prueba,tres\r\n')
        eventos = leer_fuente("a.csv", ("\ufeff" + contenido).encode("utf-8"))
        self.assertEqual([e["linea"] for e in eventos], [2, 5])
        self.assertEqual(eventos[0]["detalle"], "uno\r\ndos")

    def test_error_identifica_fuente_y_linea(self):
        contenido = b"marca_temporal,tipo,detalle\n2025-01-15T09:00:00Z,prueba\n"
        with self.assertRaisesRegex(ValueError, "a.csv, línea 2"):
            leer_fuente("a.csv", contenido)

    def test_ordena_empates_y_fija_huellas(self):
        cabecera = b"marca_temporal,tipo,detalle\n"
        with tempfile.TemporaryDirectory() as carpeta:
            a, b = [Path(carpeta) / nombre for nombre in ("a.csv", "b.csv")]
            a.write_bytes(cabecera + b"2025-01-15T10:00:00+01:00,prueba,a\n")
            b.write_bytes(cabecera + b"2025-01-15T09:00:00Z,prueba,b\n"
                          b"2025-01-15T08:59:59Z,prueba,anterior\n")
            informe = construir([b, a])
            self.assertEqual([e["detalle"] for e in informe["eventos"]], ["anterior", "a", "b"])
            self.assertEqual(informe["fuentes"]["a.csv"]["sha256"], hashlib.sha256(a.read_bytes()).hexdigest())
            with self.assertRaisesRegex(ValueError, "nombre de archivo repetido"):
                construir([a, a])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivos", nargs="*", type=Path, help="Archivos CSV en UTF-8")
    parser.add_argument("--probar", action="store_true", help="Ejecuta las pruebas incorporadas")
    args = parser.parse_args(argv)
    if args.probar:
        if args.archivos:
            parser.error("--probar se ejecuta sin archivos")
        pruebas = unittest.defaultTestLoader.loadTestsFromTestCase(PruebasCronologia)
        return 0 if unittest.TextTestRunner(verbosity=2).run(pruebas).wasSuccessful() else 1
    if not args.archivos:
        parser.error("indica al menos un CSV o usa --probar")
    try:
        informe = construir(args.archivos)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
