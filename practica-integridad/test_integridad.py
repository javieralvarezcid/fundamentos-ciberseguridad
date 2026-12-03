# SPDX-License-Identifier: Apache-2.0
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from integridad import sha256_file


class IntegridadTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.file = Path(temporary.name) / "evidencia ficticia.txt"
        self.file.write_bytes(b"abc")
        self.expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("integridad.py")), str(self.file), *args],
            capture_output=True, text=True, check=False,
        )

    def test_hash_known_vector(self):
        self.assertEqual(sha256_file(self.file), self.expected)

    def test_match_and_change(self):
        match = self.run_cli("--esperado", self.expected.upper())
        self.assertEqual(match.returncode, 0)
        self.assertEqual(match.stdout.strip(), self.expected)
        self.assertEqual(match.stderr.strip(), "COINCIDE")
        self.file.write_bytes(b"abd")
        mismatch = self.run_cli("--esperado", self.expected)
        self.assertEqual(mismatch.returncode, 1)
        self.assertEqual(mismatch.stderr.strip(), "NO COINCIDE")

    def test_invalid_hash(self):
        self.assertEqual(self.run_cli("--esperado", "xyz").returncode, 2)

    def test_missing_file(self):
        self.file.unlink()
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
