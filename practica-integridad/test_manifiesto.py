# SPDX-License-Identifier: Apache-2.0
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from manifiesto import FORMAT, generate, main, read_manifest, scan


class ManifestTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "evidencias"
        (self.root / "sub").mkdir(parents=True)
        for name, value in [("sub/nota á.txt", "a"), ("b.txt", "b"), ("z.txt", "z")]:
            (self.root / name).write_text(value, encoding="utf-8")
        self.manifest = self.root.parent / "manifiesto.json"

    def run_cli(self, command, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO()):
            code = main([command, str(self.root), *map(str, args)])
        return code, output.getvalue()

    def test_round_trip_and_differences(self):
        code, manifest = self.run_cli("generar")
        self.assertEqual(code, 0)
        self.manifest.write_text(manifest, encoding="utf-8")
        self.assertEqual([e["ruta"] for e in json.loads(manifest)["archivos"]],
                         ["b.txt", "sub/nota á.txt", "z.txt"])
        self.assertEqual(self.run_cli("verificar", self.manifest)[0], 0)
        (self.root / "b.txt").write_text("c", encoding="utf-8")
        (self.root / "z.txt").unlink()
        (self.root / "nuevo.txt").touch()
        code, report = self.run_cli("verificar", self.manifest)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(report), {
            "coinciden": 1, "modificados": ["b.txt"], "ausentes": ["z.txt"],
            "añadidos": ["nuevo.txt"],
        })

    def test_invalid_or_duplicate_paths(self):
        for name in ("../fuera", "/etc/passwd", "a\\b", "a//b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                read_manifest({"formato": FORMAT, "archivos": [{"ruta": name, "sha256": "0"*64}]})
        document = generate(scan(self.root))
        document["archivos"].append(document["archivos"][0])
        with self.assertRaisesRegex(ValueError, "repetida"):
            read_manifest(document)

    def test_symlink_is_rejected(self):
        try:
            (self.root / "enlace").symlink_to(self.manifest)
        except (OSError, NotImplementedError):
            self.skipTest("El sistema no permite crear enlaces simbólicos.")
        self.assertEqual(self.run_cli("generar")[0], 2)

    def test_manifest_must_be_external(self):
        path = self.root / "manifiesto.json"
        path.write_text(json.dumps(generate(scan(self.root))), encoding="utf-8")
        self.assertEqual(self.run_cli("verificar", path)[0], 2)

    def test_empty_directory(self):
        self.root = self.root / "vacia"
        self.root.mkdir()
        code, manifest = self.run_cli("generar")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(manifest), {"formato": FORMAT, "archivos": []})


if __name__ == "__main__":
    unittest.main()
