"""Report-only validator for RP-07 Phase 4F canonical event identities."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ImportError:
    print("IDENTITY_VALIDATION_BLOCKED: jsonschema dependency missing")
    raise SystemExit(2)

from identity_contract import IdentityError, strict_json_loads, validate_identity_events

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json"
DEFAULT_BUNDLE = Path(__file__).resolve().parent / "identity_smoke_bundle.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    try:
        bundle = strict_json_loads(args.bundle.read_text(encoding="utf-8"))
        schema = strict_json_loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, IdentityError) as exc:
        print(f"IDENTITY_VALIDATION_BLOCKED: {exc}")
        return 2

    if not isinstance(bundle, dict) or not isinstance(bundle.get("events"), list) or not bundle.get("events"):
        print("IDENTITY_VALIDATION_BLOCKED: bundle must contain a non-empty events array")
        return 2

    try:
        validator_type = jsonschema.validators.validator_for(schema)
        validator_type.check_schema(schema)
        validator = validator_type(schema, format_checker=jsonschema.FormatChecker())
    except Exception as exc:
        print(f"IDENTITY_VALIDATION_BLOCKED: invalid schema prerequisite: {exc}")
        return 2
    schema_errors = []
    for index, event in enumerate(bundle["events"]):
        errors = sorted(validator.iter_errors(event), key=lambda e: (tuple(str(part) for part in e.path), e.message))
        for error in errors:
            schema_errors.append({
                "severity": "ERROR", "code": "SCHEMA_PREREQUISITE_FAILED",
                "event_id": event.get("envelope", {}).get("event_id", "") if isinstance(event, dict) else "",
                "path": f"/events/{index}/" + "/".join(map(str, error.path)),
                "message": error.message,
            })
    if schema_errors:
        findings = schema_errors
        status = "IDENTITY_VALIDATION_FAILED"
    else:
        findings = validate_identity_events(bundle["events"])
        status = "IDENTITY_VALIDATION_PASSED" if not findings else "IDENTITY_VALIDATION_FAILED"

    report: dict[str, Any] = {
        "bundle_id": bundle.get("bundle_id", ""),
        "bundle_version": bundle.get("bundle_version", ""),
        "validator": "QUANTFORGE_CISD_RP07_PHASE_4F",
        "validator_version": "0.1.0",
        "identity_recipe_version": "1.0.0",
        "event_count": len(bundle["events"]),
        "schema_prerequisite": "PASSED" if not schema_errors else "FAILED",
        "finding_count": len(findings),
        "findings": findings,
        "status": status,
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if status == "IDENTITY_VALIDATION_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
