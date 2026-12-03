# SPDX-License-Identifier: Apache-2.0
import io
import unittest
from pathlib import Path

from auditoria import evaluate


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.example = Path(__file__).with_name("ejemplo.csv").read_text(encoding="utf-8")

    def test_orders_outstanding_actions(self):
        report = evaluate(io.StringIO(self.example))
        self.assertEqual(report["controles"], 3)
        self.assertEqual(report["conformes"], 1)
        self.assertEqual([(r["id"], r["prioridad"]) for r in report["acciones"]],
                         [("C01", 9), ("C02", 4)])

    def test_evidence_needed_for_completed_control(self):
        with self.assertRaisesRegex(ValueError, "evidencia"):
            evaluate(io.StringIO(self.example.replace("EV-FICT-03", "")))

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicado"):
            evaluate(io.StringIO(self.example.replace("C02,", "C01,")))

    def test_empty_register_rejected(self):
        with self.assertRaisesRegex(ValueError, "vacío"):
            evaluate(io.StringIO(self.example.splitlines()[0]))
