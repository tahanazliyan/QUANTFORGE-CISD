"""Validate the CISD JSON Schema and its positive/negative smoke cases.

Install the optional validation dependency with:
    python -m pip install -r tools/cisd-validation/requirements-schema.txt
"""
import copy
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    print("BLOCKED_DEPENDENCY_MISSING: install requirements-schema.txt")
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json"
FIXTURES_PATH = Path(__file__).resolve().parent / "schema_smoke_cases.json"


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    fixtures = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))

    validator_type = jsonschema.validators.validator_for(schema)
    validator_type.check_schema(schema)
    validator = validator_type(schema, format_checker=jsonschema.FormatChecker())

    failures = []
    passed = 0
    for fixture in fixtures:
        errors = sorted(validator.iter_errors(fixture["event"]), key=lambda e: list(e.path))
        if errors:
            failures.append((fixture["case_id"], [error.message for error in errors]))
        else:
            passed += 1

    negative_probes = [
        ("CandleSnapshot.reject_unclosed", 0, lambda e: e.update(is_closed=False)),
        ("DeliveryRun.reject_over_limit", 1, lambda e: e.update(candle_count=201)),
        ("CISDEvent.reject_wick_confirmation", 2, lambda e: e.update(confirmation_type="WICK_CROSS")),
        ("ModelQualification.reject_unknown_model", 8, lambda e: e.update(model_id="D")),
    ]
    negative_passed = 0
    for probe_name, fixture_index, mutate in negative_probes:
        candidate = copy.deepcopy(fixtures[fixture_index]["event"])
        mutate(candidate)
        errors = list(validator.iter_errors(candidate))
        if errors:
            negative_passed += 1
        else:
            failures.append((probe_name, ["Invalid probe was unexpectedly accepted"]))

    print(f"Schema: {SCHEMA_PATH}")
    print(f"Definitions: {len(schema.get('$defs', {}))}")
    print(f"Positive cases: {passed}/{len(fixtures)}")
    print(f"Negative probes rejected: {negative_passed}/{len(negative_probes)}")

    if failures:
        for case_id, messages in failures:
            print(f"FAIL: {case_id}")
            for message in messages:
                print(f"  - {message}")
        print("SCHEMA_VALIDATION_FAILED")
        return 1

    print("SCHEMA_VALIDATION_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
