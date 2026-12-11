"""Audit RP-07 Phase 5A invariant traceability and evidence-gap linkage.

This is a documentation/traceability gate. It does not execute RP-01..RP-06
semantic validators and cannot mark any specialist invariant VERIFIED.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MATRIX_PATH = ROOT / "docs" / "08_VALIDATION" / "RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md"

INVARIANT_SECTIONS = {
    "RP01": "## 5. RP-01",
    "RP02": "## 6. RP-02",
    "RP03": "## 7. RP-03",
    "RP04": "## 8. RP-04",
    "RP05": "## 9. RP-05",
    "RP06": "## 10. RP-06",
}
EXPECTED_COUNTS = {"RP01": 16, "RP02": 6, "RP03": 6, "RP04": 6, "RP05": 9, "RP06": 9}
EXPECTED_GAP_COUNT = 12
INVARIANT_PATTERN = re.compile(r"^RP0[1-6]-[A-Z0-9-]+$")
GAP_PATTERN = re.compile(r"^GAP-\d{2}$")
REFERENCE_PATTERN = re.compile(r"RP[0-9]{2}-[A-Z0-9-]+")

NORMATIVE_AUTHORITIES = (
    "docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md",
    "docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md",
    "docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md",
    "docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md",
    "docs/04_SCHEMAS/RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md",
    "docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md",
    "docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md",
)
SCHEMA_EXPECTATIONS = (
    ("docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json", 103),
    ("docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json", 70),
)


def _split_table_row(line: str) -> list[str] | None:
    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    cells = [cell.strip() for cell in stripped[1:-1].split("|")]
    if not cells:
        return None
    if all(not cell or set(cell) <= {"-", ":", " "} for cell in cells):
        return None
    return cells


def _section_lines(lines: list[str], heading: str) -> list[str]:
    start = next((i for i, line in enumerate(lines) if line.startswith(heading)), None)
    if start is None:
        return []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def _add(findings: list[dict[str, str]], code: str, path: str, message: str) -> None:
    findings.append({"code": code, "path": path, "message": message})


def audit_matrix_text(markdown: str) -> dict[str, Any]:
    """Audit invariant coverage and explicit evidence-gap to invariant links."""
    findings: list[dict[str, str]] = []
    lines = markdown.splitlines()
    all_rows: list[dict[str, Any]] = []
    domain_counts: dict[str, int] = {}
    known_ids: set[str] = set()

    for domain, heading in INVARIANT_SECTIONS.items():
        section = _section_lines(lines, heading)
        if not section:
            _add(findings, "INVARIANT_SECTION_MISSING", heading, f"Missing section for {domain}.")
            domain_counts[domain] = 0
            continue

        for line_number, line in enumerate(section, start=1):
            cells = _split_table_row(line)
            if cells is None or not cells[0].startswith(domain + "-"):
                continue
            if len(cells) != 6:
                _add(
                    findings,
                    "INVARIANT_ROW_COLUMN_COUNT",
                    f"{heading}:{line_number}",
                    f"Expected 6 cells, received {len(cells)}.",
                )
                continue

            invariant_id = cells[0]
            if not INVARIANT_PATTERN.fullmatch(invariant_id):
                _add(findings, "INVALID_INVARIANT_ID", invariant_id, "Invariant ID does not match the RP-01..RP-06 namespace.")
            if invariant_id in known_ids:
                _add(findings, "DUPLICATE_INVARIANT_ID", invariant_id, "Invariant ID appears more than once.")
            known_ids.add(invariant_id)

            required_names = (
                "normative_rule",
                "minimum_proof_evidence",
                "schema_mapping",
                "owner_and_test_family",
                "disposition",
            )
            for column_index, field_name in enumerate(required_names, start=1):
                if not cells[column_index]:
                    _add(findings, "INVARIANT_FIELD_MISSING", invariant_id, f"Required traceability field is empty: {field_name}.")
            if not cells[4] or ";" not in cells[4] or not all(part.strip() for part in cells[4].split(";", 1)):
                _add(findings, "OWNER_TEST_SEPARATOR_MISSING", invariant_id, "Owner and test-family descriptions must both be recorded, separated by ';'.")
            if "DECIDED" not in cells[5]:
                _add(findings, "NORMATIVE_STATUS_MISSING", invariant_id, "Disposition must retain the DECIDED authority status.")

            domain_counts[domain] = domain_counts.get(domain, 0) + 1
            all_rows.append({"id": invariant_id, "domain": domain, "disposition": cells[5]})

    for domain, expected in EXPECTED_COUNTS.items():
        actual = domain_counts.get(domain, 0)
        if actual != expected:
            _add(findings, "DOMAIN_INVARIANT_COUNT_MISMATCH", domain, f"Expected {expected} invariant rows, found {actual}.")

    expected_total = sum(EXPECTED_COUNTS.values())
    if len(known_ids) != expected_total:
        _add(findings, "TOTAL_INVARIANT_COUNT_MISMATCH", "matrix", f"Expected {expected_total} unique invariants, found {len(known_ids)}.")

    gap_section = _section_lines(lines, "## 12. Consolidated evidence-gap register")
    gap_rows: dict[str, set[str]] = {}
    if not gap_section:
        _add(findings, "GAP_REGISTER_MISSING", "section 12", "Consolidated evidence-gap register is missing.")
    else:
        for line_number, line in enumerate(gap_section, start=1):
            cells = _split_table_row(line)
            if cells is None or not cells[0].startswith("GAP-"):
                continue
            if len(cells) != 6:
                _add(findings, "GAP_ROW_COLUMN_COUNT", f"section12:{line_number}", f"Expected 6 cells, received {len(cells)}.")
                continue

            gap_id = cells[0]
            if not GAP_PATTERN.fullmatch(gap_id):
                _add(findings, "INVALID_GAP_ID", gap_id, "Gap ID must use GAP-NN format.")
            if gap_id in gap_rows:
                _add(findings, "DUPLICATE_GAP_ID", gap_id, "Gap ID appears more than once.")

            refs = set(REFERENCE_PATTERN.findall(cells[1]))
            gap_rows[gap_id] = refs
            if not refs:
                _add(findings, "GAP_INVARIANT_LINK_MISSING", gap_id, "Gap has no linked RP-01..RP-06 invariant IDs.")
            for ref in sorted(refs):
                if ref not in known_ids:
                    _add(findings, "UNKNOWN_GAP_INVARIANT_REFERENCE", gap_id, f"Gap refers to unknown invariant {ref}.")

            required_gap_fields = ("evidence_question", "why_it_matters", "initial_disposition", "required_resolution")
            for column_index, field_name in enumerate(required_gap_fields, start=2):
                if not cells[column_index]:
                    _add(findings, "GAP_FIELD_MISSING", gap_id, f"Required gap field is empty: {field_name}.")

    if len(gap_rows) != EXPECTED_GAP_COUNT:
        _add(findings, "GAP_COUNT_MISMATCH", "section 12", f"Expected {EXPECTED_GAP_COUNT} gaps, found {len(gap_rows)}.")

    linked_ids = set().union(*gap_rows.values()) if gap_rows else set()
    for row in all_rows:
        if "EVIDENCE_GAP" in row["disposition"] and row["id"] not in linked_ids:
            _add(findings, "UNLINKED_EVIDENCE_GAP_INVARIANT", row["id"], "Invariant is marked EVIDENCE_GAP but has no matching GAP-register link.")

    findings.sort(key=lambda item: (item["code"], item["path"], item["message"]))
    return {
        "validator": "QUANTFORGE_CISD_RP07_PHASE_5A_TRACEABILITY_AUDIT",
        "validator_version": "0.1.0",
        "invariant_count": len(known_ids),
        "domain_invariant_counts": {key: domain_counts.get(key, 0) for key in EXPECTED_COUNTS},
        "gap_count": len(gap_rows),
        "gap_linked_invariant_count": len(linked_ids),
        "evidence_gap_invariant_count": sum("EVIDENCE_GAP" in row["disposition"] for row in all_rows),
        "finding_count": len(findings),
        "findings": findings,
        "status": "PHASE5A_TRACEABILITY_AUDIT_PASSED" if not findings else "PHASE5A_TRACEABILITY_AUDIT_FAILED",
    }


def audit_repository(root: Path = ROOT) -> dict[str, Any]:
    matrix_path = root / MATRIX_PATH.relative_to(ROOT)
    if not matrix_path.is_file():
        report = audit_matrix_text("")
        report["findings"].append({"code": "MATRIX_FILE_MISSING", "path": str(matrix_path), "message": "Traceability matrix file does not exist."})
        report["finding_count"] = len(report["findings"])
        report["status"] = "PHASE5A_TRACEABILITY_AUDIT_FAILED"
        return report

    report = audit_matrix_text(matrix_path.read_text(encoding="utf-8"))
    findings = list(report["findings"])

    for relative in NORMATIVE_AUTHORITIES:
        if not (root / relative).is_file():
            _add(findings, "NORMATIVE_AUTHORITY_FILE_MISSING", relative, "Canonical RP decision/contract file does not exist.")

    schema_counts: dict[str, int | None] = {}
    for relative, expected_count in SCHEMA_EXPECTATIONS:
        schema_path = root / relative
        if not schema_path.is_file():
            _add(findings, "SCHEMA_FILE_MISSING", relative, "Required Draft 2020-12 schema file does not exist.")
            schema_counts[relative] = None
            continue
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            _add(findings, "SCHEMA_JSON_INVALID", relative, f"Schema could not be parsed: {exc}")
            schema_counts[relative] = None
            continue
        actual_count = len(schema.get("$defs", {}))
        schema_counts[relative] = actual_count
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            _add(findings, "SCHEMA_DIALECT_MISMATCH", relative, "Schema dialect is not Draft 2020-12.")
        if actual_count != expected_count:
            _add(findings, "SCHEMA_DEFINITION_COUNT_MISMATCH", relative, f"Expected {expected_count} definitions, found {actual_count}.")

    findings.sort(key=lambda item: (item["code"], item["path"], item["message"]))
    report.update({
        "finding_count": len(findings),
        "findings": findings,
        "schema_definition_counts": schema_counts,
        "normative_authority_count": len(NORMATIVE_AUTHORITIES),
        "status": "PHASE5A_TRACEABILITY_AUDIT_PASSED" if not findings else "PHASE5A_TRACEABILITY_AUDIT_FAILED",
        "scope_note": (
            "This report audits traceability-table structure, invariant/gap linkage, authority-file presence "
            "and schema-baseline structure only. It does not execute semantic validators, resolve evidence gaps, "
            "or verify RP-01..RP-06 market-structure truth."
        ),
    })
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Reserved for future quiet-output mode; JSON is always emitted.")
    parser.parse_args()
    report = audit_repository()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    print(report["status"])
    return 0 if report["status"] == "PHASE5A_TRACEABILITY_AUDIT_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
