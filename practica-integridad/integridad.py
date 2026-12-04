# SPDX-License-Identifier: Apache-2.0
"""Calcula y contrasta SHA-256 de archivos locales."""
import argparse
import hashlib
import hmac
import os
import re
import stat
import sys
from pathlib import Path


# Leemos por bloques para no cargar el archivo entero en memoria. Comparamos metadatos antes y después para detectar cambios durante la lectura.
def sha256_file(path: Path) -> str:
    if not path.is_file():
        raise ValueError("Se necesita un archivo regular accesible.")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Se necesita un archivo regular.")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        after = os.fstat(stream.fileno())
    current = path.stat()

    def signature(info):
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

    if signature(before) != signature(after) or signature(after) != signature(current):
        raise ValueError("El archivo cambió durante la lectura. Repite sobre una copia estable.")
    return digest


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--esperado", help="SHA-256 de referencia obtenido por un canal fiable")
    options = parser.parse_args(args)
    expected = options.esperado
    if expected is not None and not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
        parser.error("--esperado requiere 64 caracteres hexadecimales")
    try:
        actual = sha256_file(options.archivo)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(actual)
    if expected is None:
        return 0
    same = hmac.compare_digest(actual, expected.lower())
    print("COINCIDE" if same else "NO COINCIDE", file=sys.stderr)
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
