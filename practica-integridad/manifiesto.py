# SPDX-License-Identifier: Apache-2.0
"""Genera y verifica manifiestos SHA-256 de carpetas locales."""
import argparse
import json
import re
import stat
import sys
from pathlib import Path

from integridad import sha256_file

FORMAT = "sha256-manifest-v1"
DIGEST = re.compile(r"[0-9a-f]{64}")


def validate_path(name):
    if (not isinstance(name, str) or "\\" in name or "\x00" in name
            or any(part in {"", ".", ".."} for part in name.split("/"))):
        raise ValueError(f"Ruta relativa no válida: {name!r}")


# Cada entrada vincula una ruta relativa con la huella de su contenido. Tratamos los enlaces y los archivos especiales como casos que requieren otro procedimiento.
def scan(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Indica una carpeta de archivos.")
    pending = [root]
    files = {}
    while pending:
        for path in pending.pop().iterdir():
            name = path.relative_to(root).as_posix()
            validate_path(name)
            info = path.lstat()
            reparse = getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            if reparse or stat.S_ISLNK(info.st_mode):
                raise ValueError(f"Enlace o punto de reanálisis no admitido: {name}")
            if stat.S_ISDIR(info.st_mode):
                pending.append(path)
            elif stat.S_ISREG(info.st_mode):
                files[name] = sha256_file(path)
            else:
                raise ValueError(f"Entrada no regular: {name}")
    return files


def generate(files):
    return {"formato": FORMAT, "archivos": [
        {"ruta": path, "sha256": files[path]} for path in sorted(files)
    ]}


def read_manifest(document):
    if (not isinstance(document, dict) or document.get("formato") != FORMAT
            or not isinstance(document.get("archivos"), list)):
        raise ValueError("Formato de manifiesto desconocido.")
    expected = {}
    for entry in document["archivos"]:
        if not isinstance(entry, dict):
            raise ValueError("Entrada de manifiesto inválida.")
        name, digest = entry.get("ruta"), entry.get("sha256")
        validate_path(name)
        if name in expected:
            raise ValueError(f"Ruta repetida en el manifiesto: {name}")
        if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
            raise ValueError(f"SHA-256 inválido para {name!r}.")
        expected[name] = digest
    return expected


# Primero comparamos nombres para detectar altas y bajas. Después comparamos las huellas de las rutas presentes en ambas listas.
def compare(expected, actual):
    common = expected.keys() & actual.keys()
    modified = sorted(name for name in common if expected[name] != actual[name])
    return {
        "coinciden": len(common) - len(modified),
        "modificados": modified,
        "ausentes": sorted(expected.keys() - actual.keys()),
        "añadidos": sorted(actual.keys() - expected.keys()),
    }


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("generar").add_argument("carpeta", type=Path)
    verify = commands.add_parser("verificar")
    verify.add_argument("carpeta", type=Path)
    verify.add_argument("manifiesto", type=Path)
    options = parser.parse_args(args)
    try:
        if options.command == "generar":
            result = generate(scan(options.carpeta))
            code = 0
        else:
            if options.manifiesto.resolve().is_relative_to(options.carpeta.resolve()):
                raise ValueError("Guarda el manifiesto fuera de la carpeta de evidencias.")
            expected = read_manifest(json.loads(options.manifiesto.read_text(encoding="utf-8")))
            result = compare(expected, scan(options.carpeta))
            code = int(any(result[key] for key in ("modificados", "ausentes", "añadidos")))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
