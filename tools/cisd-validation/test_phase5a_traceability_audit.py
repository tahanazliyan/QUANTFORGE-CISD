"""Adversarial unit tests for the Phase 5A traceability audit."""
from __future__ import annotations

import unittest
from pathlib import Path

from audit_phase5a_traceability import audit_matrix_text

ROOT = Path(__file__).resolve().parents[2]
MATRIX = (ROOT / "docs" / "08_VALIDATION" / "RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md").read_text(encoding="utf-8")


class Phase5ATraceabilityAuditTests(unittest.TestCase):
    def test_baseline_matrix_passes_structural_traceability_audit(self):
        report = audit_matrix_text(MATRIX)
        self.assertEqual(report["status"], "PHASE5A_TRACEABILITY_AUDIT_PASSED", report["findings"])
        self.assertEqual(report["invariant_count"], 52)
        self.assertEqual(report["gap_count"], 12)

    def test_domain_invariant_counts_are_exact(self):
        report = audit_matrix_text(MATRIX)
        self.assertEqual(report["domain_invariant_counts"], {
            "RP01": 16, "RP02": 6, "RP03": 6, "RP04": 6, "RP05": 9, "RP06": 9
        })

    def test_duplicate_invariant_id_is_rejected(self):
        row = next(line for line in MATRIX.splitlines() if line.startswith("| RP01-SRC-001 |"))
        report = audit_matrix_text(MATRIX.replace(row, row + "\n" + row, 1))
        self.assertIn("DUPLICATE_INVARIANT_ID", {item["code"] for item in report["findings"]})

    def test_missing_owner_or_test_family_is_rejected(self):
        changed = MATRIX.replace(
            "| Source & Swing; duplicate logical-key, source mismatch, identity collision. |",
            "|  |",
            1,
        )
        report = audit_matrix_text(changed)
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("INVARIANT_FIELD_MISSING", codes)
        self.assertIn("OWNER_TEST_SEPARATOR_MISSING", codes)

    def test_evidence_gap_invariant_must_link_to_a_gap(self):
        changed = MATRIX.replace(
            "| GAP-01 | RP01-SRC-006; RP01-SWG-005 |",
            "| GAP-01 | RP01-SWG-005 |",
            1,
        ).replace(
            "| GAP-12 | RP01-SRC-005; RP01-SRC-006; RP01-SRC-009;",
            "| GAP-12 | RP01-SRC-005; RP01-SRC-009;",
            1,
        )
        report = audit_matrix_text(changed)
        self.assertIn("UNLINKED_EVIDENCE_GAP_INVARIANT", {item["code"] for item in report["findings"]})

    def test_unknown_invariant_reference_in_gap_register_is_rejected(self):
        # Mutate the GAP-01 row itself; do not replace an earlier occurrence
        # of the same invariant ID elsewhere in the matrix.
        lines = MATRIX.splitlines()
        matches = [index for index, line in enumerate(lines) if line.startswith("| GAP-01 |")]
        self.assertEqual(len(matches), 1, "Expected exactly one GAP-01 row.")
        index = matches[0]
        self.assertIn("RP01-SRC-006", lines[index], "Expected source invariant link in GAP-01.")
        lines[index] = lines[index].replace("RP01-SRC-006", "RP99-UNKNOWN", 1)
        changed = "\n".join(lines)
        self.assertNotEqual(changed, MATRIX, "Mutation must change the matrix.")
        report = audit_matrix_text(changed)
        self.assertIn("UNKNOWN_GAP_INVARIANT_REFERENCE", {item["code"] for item in report["findings"]})

    def test_incomplete_gap_row_is_rejected(self):
        lines = MATRIX.splitlines()
        matches = [index for index, line in enumerate(lines) if line.startswith("| GAP-01 |")]
        self.assertEqual(len(matches), 1, "Expected exactly one GAP-01 row.")
        lines[matches[0]] = "| GAP-01 |"
        report = audit_matrix_text("\n".join(lines))
        self.assertIn("GAP_ROW_COLUMN_COUNT", {item["code"] for item in report["findings"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
