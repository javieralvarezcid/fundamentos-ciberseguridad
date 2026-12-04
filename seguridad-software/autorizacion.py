# SPDX-License-Identifier: Apache-2.0
"""Política local de autorización para expedientes de un caso ficticio."""

import argparse
import json
import re
import sys
import unittest
from pathlib import Path


IDENTIFICADOR = re.compile(r"[a-z][a-z0-9-]{0,31}")
EJEMPLO = {
    "usuario": {"id": "ana", "equipo": "norte", "rol": "editor", "activo": True},
    "expediente": {"titular": "ana", "equipo": "norte", "estado": "borrador"},
    "accion": "editar",
}


def objeto(valor, campos, nombre):
    if not isinstance(valor, dict) or valor.keys() != set(campos):
        raise ValueError(f"{nombre} debe contener exactamente: {', '.join(campos)}")


def identificador(valor, nombre):
    if not isinstance(valor, str) or not IDENTIFICADOR.fullmatch(valor):
        raise ValueError(f"{nombre} debe ser un identificador en minúsculas")


# La entrada simula datos de la sesión y del expediente. Tras validar el formato, solo se permite una acción cuando cumple las condiciones definidas.
def evaluar(solicitud):
    """Devuelve (permitido, motivo). Lanza ValueError si el formato es inválido."""
    objeto(solicitud, ("usuario", "expediente", "accion"), "solicitud")
    usuario = solicitud["usuario"]
    expediente = solicitud["expediente"]
    accion = solicitud["accion"]
    objeto(usuario, ("id", "equipo", "rol", "activo"), "usuario")
    objeto(expediente, ("titular", "equipo", "estado"), "expediente")
    for atributo in ("id", "equipo", "rol"):
        identificador(usuario[atributo], f"usuario.{atributo}")
    for atributo in ("titular", "equipo", "estado"):
        identificador(expediente[atributo], f"expediente.{atributo}")
    identificador(accion, "accion")
    if type(usuario["activo"]) is not bool:
        raise ValueError("usuario.activo debe ser true o false")

    if not usuario["activo"]:
        return False, "cuenta_inactiva"
    # El equipo delimita el alcance de la lectura y de la edición, incluso si el rol del usuario es editor.
    if usuario["equipo"] != expediente["equipo"]:
        return False, "equipo_distinto"
    if usuario["rol"] not in ("lector", "editor"):
        return False, "rol_desconocido"
    if expediente["estado"] not in ("borrador", "cerrado"):
        return False, "estado_desconocido"
    if accion == "leer":
        return True, "lectura_autorizada"
    if accion != "editar":
        return False, "accion_desconocida"
    if usuario["rol"] != "editor":
        return False, "rol_sin_edicion"
    if usuario["id"] != expediente["titular"]:
        return False, "editor_no_titular"
    if expediente["estado"] != "borrador":
        return False, "expediente_cerrado"
    return True, "edicion_autorizada"


def sin_claves_duplicadas(pares):
    resultado = {}
    for clave, valor in pares:
        if clave in resultado:
            raise ValueError(f"Clave JSON duplicada: {clave}")
        resultado[clave] = valor
    return resultado


class PruebasPolitica(unittest.TestCase):
    def test_decisiones(self):
        casos = [
            ({}, {}, "editar", (True, "edicion_autorizada")),
            ({"rol": "lector"}, {"estado": "cerrado"}, "leer", (True, "lectura_autorizada")),
            ({}, {"titular": "bea"}, "leer", (True, "lectura_autorizada")),
            ({"activo": False}, {}, "leer", (False, "cuenta_inactiva")),
            ({}, {"equipo": "sur"}, "leer", (False, "equipo_distinto")),
            ({}, {"equipo": "sur"}, "editar", (False, "equipo_distinto")),
            ({"rol": "lector"}, {}, "editar", (False, "rol_sin_edicion")),
            ({}, {"titular": "bea"}, "editar", (False, "editor_no_titular")),
            ({}, {"estado": "cerrado"}, "editar", (False, "expediente_cerrado")),
            ({"rol": "visitante"}, {}, "leer", (False, "rol_desconocido")),
            ({}, {"estado": "pendiente"}, "leer", (False, "estado_desconocido")),
            ({}, {}, "borrar", (False, "accion_desconocida")),
        ]
        for usuario, expediente, accion, esperado in casos:
            with self.subTest(usuario=usuario, expediente=expediente, accion=accion):
                solicitud = {
                    "usuario": {**EJEMPLO["usuario"], **usuario},
                    "expediente": {**EJEMPLO["expediente"], **expediente},
                    "accion": accion,
                }
                self.assertEqual(evaluar(solicitud), esperado)

    def test_formato(self):
        casos = [
            None,
            {"usuario": {}, "expediente": {}, "accion": "leer"},
            {**EJEMPLO, "accion": ["leer"]},
            {**EJEMPLO, "usuario": {**EJEMPLO["usuario"], "activo": "false"}},
            {**EJEMPLO, "usuario": {**EJEMPLO["usuario"], "extra": True}},
        ]
        for solicitud in casos:
            with self.subTest(solicitud=solicitud):
                with self.assertRaises(ValueError):
                    evaluar(solicitud)

    def test_claves_duplicadas(self):
        with self.assertRaises(ValueError):
            json.loads('{"usuario":{"activo":true,"activo":false}}',
                       object_pairs_hook=sin_claves_duplicadas)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group()
    opciones.add_argument("--ejemplo", action="store_true", help="Imprime una solicitud ficticia")
    opciones.add_argument("--probar", action="store_true", help="Ejecuta las pruebas de regresión")
    opciones.add_argument("archivo", nargs="?", type=Path, help="JSON de entrada. Por defecto, stdin")
    args = parser.parse_args(argv)
    if args.ejemplo:
        print(json.dumps(EJEMPLO, indent=2))
        return 0
    if args.probar:
        pruebas = unittest.defaultTestLoader.loadTestsFromTestCase(PruebasPolitica)
        resultado = unittest.TextTestRunner(verbosity=2).run(pruebas)
        return 0 if resultado.wasSuccessful() else 1
    try:
        contenido = args.archivo.read_text(encoding="utf-8") if args.archivo else sys.stdin.read()
        solicitud = json.loads(contenido, object_pairs_hook=sin_claves_duplicadas)
        permitido, motivo = evaluar(solicitud)
    except (OSError, ValueError) as error:
        print(f"Entrada inválida: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"permitido": permitido, "motivo": motivo}))
    return 0 if permitido else 1


if __name__ == "__main__":
    sys.exit(main())
