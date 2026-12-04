# SPDX-License-Identifier: Apache-2.0
"""Valida un registro de controles defensivos y ordena las acciones pendientes."""
import argparse
import csv
import json
import sys
from pathlib import Path

FIELDS = ("id", "activo", "control", "probabilidad", "impacto", "estado",
          "evidencia", "responsable", "accion")
STATES = {"pendiente", "conforme", "no_conforme"}


# Validamos los datos del registro antes de usar las puntuaciones. El estado decide si se necesita una actuación o una comprobación pendiente.
def evaluate(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != list(FIELDS):
        raise ValueError("Cabecera esperada: " + ",".join(FIELDS))
    seen = set()
    pending = []
    total = 0
    for raw in reader:
        if None in raw or any(raw[field] is None for field in FIELDS):
            raise ValueError(f"Fila {reader.line_num}: número de columnas inválido")
        row = {field: raw[field].strip() for field in FIELDS}
        control_id, state = row["id"], row["estado"]
        if not control_id or control_id in seen:
            raise ValueError(f"Fila {reader.line_num}: ID vacío o duplicado")
        if not all(row[field] for field in ("activo", "control", "responsable")):
            raise ValueError(f"{control_id}: indica activo, control y responsable")
        scores = [row[field] for field in ("probabilidad", "impacto")]
        if not all(score in {"1", "2", "3"} for score in scores):
            raise ValueError(f"{control_id}: probabilidad e impacto deben estar entre 1 y 3")
        if state not in STATES:
            raise ValueError(f"{control_id}: estado inválido")
        if state != "pendiente" and not row["evidencia"]:
            raise ValueError(f"{control_id}: falta la referencia de evidencia")
        if state != "conforme" and not row["accion"]:
            raise ValueError(f"{control_id}: define una acción de seguimiento")
        seen.add(control_id)
        total += 1
        if state != "conforme":
            row["prioridad"] = int(scores[0]) * int(scores[1])
            pending.append(row)
    if not total:
        raise ValueError("El registro está vacío")
    pending.sort(key=lambda row: (-row["prioridad"], row["id"]))
    return {"controles": total, "conformes": total - len(pending), "acciones": pending}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registro", type=Path)
    args = parser.parse_args()
    try:
        with args.registro.open(encoding="utf-8-sig", newline="") as stream:
            result = evaluate(stream)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
