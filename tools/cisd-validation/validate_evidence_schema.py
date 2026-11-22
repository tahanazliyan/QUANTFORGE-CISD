"""Validate Draft 2020-12 RP-07 immutable evidence artifact schemas and fixtures."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any, Callable

try:
    import jsonschema
except ImportError:
    print("BLOCKED_DEPENDENCY_MISSING: install requirements-schema.txt")
    raise SystemExit(2)


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json"
FIXTURES_PATH = Path(__file__).resolve().parent / "evidence_schema_smoke_cases.json"


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE_JSON_MEMBER:{key}")
        result[key] = value
    return result


def _strict_json_file(path: Path) -> Any:
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_duplicate_pairs,
        parse_constant=lambda token: (_ for _ in ()).throw(
            ValueError(f"NON_FINITE_JSON_NUMBER:{token}")
        ),
    )


def _mutate_nested(record: dict[str, Any], *path: str, value: Any = None, delete: bool = False) -> None:
    target: Any = record
    for member in path[:-1]:
        target = target[member]
    if delete:
        target.pop(path[-1], None)
    else:
        target[path[-1]] = value


def _negative_probes() -> list[tuple[str, int, Callable[[dict[str, Any]], None]]]:
    return [
        ("Calendar.reject_unknown_member", 0,
         lambda e: e.update(unapproved_property=True)),
        ("Calendar.reject_discriminator_mismatch", 0,
         lambda e: e.update(artifact_type="POLICY")),
        ("InstrumentSpecification.reject_zero_tick_size", 1,
         lambda e: e["artifact_body"].update(tick_size="0")),
        ("Policy.reject_unknown_family", 2,
         lambda e: e["artifact_body"].update(policy_family="UNKNOWN_POLICY")),
        ("DatasetManifest.reject_missing_ledger_ref", 3,
         lambda e: e.pop("coverage_ledger_ref")),
        ("DatasetManifest.reject_as_known_corrections", 3,
         lambda e: e.update(correction_set_refs=[{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}])),
        ("SourceRevisionIndex.reject_unknown_with_availability", 4,
         lambda e: e["entries"][0].update(availability_basis="UNKNOWN")),
        ("SourceRevisionIndex.reject_selected_without_admission", 4,
         lambda e: e["entries"][0].pop("source_admission_ref")),
        ("CoverageLedger.reject_unknown_slot_disposition", 5,
         lambda e: e["expected_slots"][0].update(disposition="EMPTY_MARKET")),
        ("SourceObservation.reject_unknown_property", 6,
         lambda e: e.update(unapproved_property="forbidden")),
        ("SourceCapabilityProfile.reject_duplicate_timeframe", 7,
         lambda e: e.update(supported_timeframes=["M5", "M5"])),
        ("SourceAdmission.reject_unknown_with_availability", 8,
         lambda e: e.update(availability_basis="UNKNOWN")),
        ("SourceAdmission.reject_observed_without_receipt", 8,
         lambda e: e.pop("receipt_evidence_ref")),
        ("SourceAdmission.reject_simulated_without_policy", 8,
         lambda e: (
             e.update(availability_basis="SIMULATED_BAR_CLOSE"),
             e.pop("availability_assumption_policy_ref", None),
         )),
        ("SourceAdmission.reject_admitted_unproven_finality", 8,
         lambda e: e.update(finality_outcome="FINALITY_UNKNOWN")),
        ("SourceSynchronization.reject_unknown_readiness", 9,
         lambda e: e.update(readiness_outcome="SYNCED")),
        ("ContextRequest.reject_live_forward_mode", 10,
         lambda e: e.update(replay_mode="LIVE_FORWARD")),
        ("ValidationContext.reject_unknown_status", 11,
         lambda e: e.update(context_status="PASS")),
        ("ValidationContext.reject_unknown_member", 11,
         lambda e: e.update(unapproved_property=True)),
        ("RegistryArtifactReference.reject_invalid_hash", 3,
         lambda e: e["calendar_artifact_refs"][0].update(content_hash="bad")),
        ("DatasetManifest.reject_wrong_revision_policy_family", 3,
         lambda e: e["source_revision_selection_policy_ref"].update(policy_family="AVAILABILITY_ASSUMPTION")),
        ("DatasetManifest.reject_corrected_without_parent_or_corrections", 3,
         lambda e: (e.update(lineage_mode="CORRECTED_DATASET", correction_set_refs=[]), e.pop("parent_manifest_ref", None), e.pop("parent_dataset_lineage_id", None))),
        ("SourceRevisionIndex.reject_local_identity_without_allocator", 4,
         lambda e: (e["entries"][0].update(source_revision_identity={"identity_type": "LOCAL_MONOTONIC", "identity_value": "local-1"}))),
        ("SourceSynchronization.reject_missing_bounds_with_returned_rows", 9,
         lambda e: e.pop("returned_bounds")),
        ("CoverageLedger.reject_exceptional_closure_without_evidence", 5,
         lambda e: e["non_trading_intervals"].append({"interval_id":"closure-1","interval_start":"2026-11-20T12:00:00Z","interval_end":"2026-11-20T13:00:00Z","disposition":"EVIDENCED_EXCEPTIONAL_CLOSURE","reason_code":"EMERGENCY"})),
        ("ValidationContext.reject_resolved_component_without_reference", 11,
         lambda e: e["component_resolutions"][0].pop("resolved_ref")),
        ("ValidationContext.reject_corrected_without_replay_manifest", 11,
         lambda e: (e.update(replay_mode="CORRECTED_DATASET", lineage_mode="CORRECTED_DATASET"), e.pop("replay_manifest_ref", None))),
        ("ContextRequest.reject_corrected_without_replay_manifest", 10,
         lambda e: e.update(replay_mode="CORRECTED_DATASET")),
        ("SourceAdmission.reject_unknown_with_assumption_policy", 8,
         lambda e: (e.update(availability_basis="UNKNOWN"), e.pop("availability_time", None), e.pop("receipt_evidence_ref", None), e.update(availability_assumption_policy_ref={"policy_id":"availability-test","policy_version":"1.0.0","policy_family":"AVAILABILITY_ASSUMPTION","content_hash":"c"*64}))),
        ("SourceAdmission.reject_observed_with_assumption_policy", 8,
         lambda e: e.update(availability_assumption_policy_ref={"policy_id":"availability-test","policy_version":"1.0.0","policy_family":"AVAILABILITY_ASSUMPTION","content_hash":"c"*64})),
        ("SourceAdmission.reject_simulated_with_receipt_evidence", 8,
         lambda e: (e.update(availability_basis="SIMULATED_BAR_CLOSE", availability_assumption_policy_ref={"policy_id":"availability-test","policy_version":"1.0.0","policy_family":"AVAILABILITY_ASSUMPTION","content_hash":"c"*64}))),
        ("SourceAdmission.reject_unproven_finality_established", 8,
         lambda e: e.update(source_finality_class="UNPROVEN")),
        ("SourceAdmission.reject_admitted_unknown_availability", 8,
         lambda e: (e.update(availability_basis="UNKNOWN"), e.pop("availability_time", None), e.pop("receipt_evidence_ref", None))),
        ("SourceAdmission.reject_pending_without_reason", 8,
         lambda e: e.update(decision="PENDING", reason_codes=[])),
        ("SourceSynchronization.reject_zero_rows_with_bounds", 12,
         lambda e: e.update(returned_bounds={"first_returned_bar_key":"2026-11-21T10:00:00Z","last_returned_bar_key":"2026-11-21T10:00:00Z"})),
        ("ValidationContext.reject_ready_with_unresolved_component", 11,
         lambda e: e["component_resolutions"][0].update(status="HASH_MISMATCH")),
        ("ValidationContext.reject_contract_component_missing_hash", 11,
         lambda e: e["component_resolutions"][1]["resolved_ref"].pop("content_hash")),

    ]


def main() -> int:
    try:
        schema = _strict_json_file(SCHEMA_PATH)
        fixtures = _strict_json_file(FIXTURES_PATH)
    except Exception as exc:
        print(f"BLOCKED_OR_INVALID_INPUT: {type(exc).__name__}: {exc}")
        return 2

    try:
        validator_type = jsonschema.validators.validator_for(schema)
        validator_type.check_schema(schema)
        validator = validator_type(schema, format_checker=jsonschema.FormatChecker())
    except Exception as exc:
        print(f"EVIDENCE_SCHEMA_META_VALIDATION_FAILED: {type(exc).__name__}: {exc}")
        return 2

    failures: list[tuple[str, list[str]]] = []
    positive_passed = 0
    cases = fixtures.get("cases", [])
    for fixture in cases:
        case_id = str(fixture.get("case_id", "UNKNOWN_CASE"))
        record = fixture.get("record")
        errors = sorted(
            validator.iter_errors(record),
            key=lambda error: (
                "/".join(str(part) for part in error.absolute_path),
                error.validator or "",
                error.message,
            ),
        )
        if errors:
            failures.append((case_id, [error.message for error in errors]))
        else:
            positive_passed += 1

    negative_passed = 0
    for probe_name, fixture_index, mutate in _negative_probes():
        if fixture_index >= len(cases):
            failures.append((probe_name, ["Referenced positive fixture index is missing"]))
            continue
        candidate = copy.deepcopy(cases[fixture_index]["record"])
        try:
            mutate(candidate)
        except Exception as exc:
            failures.append((probe_name, [f"Probe mutation failed: {type(exc).__name__}: {exc}"]))
            continue
        errors = list(validator.iter_errors(candidate))
        if errors:
            negative_passed += 1
        else:
            failures.append((probe_name, ["Invalid probe was unexpectedly accepted"]))

    print(f"Schema: {SCHEMA_PATH}")
    print(f"Definitions: {len(schema.get('$defs', {}))}")
    print(f"Positive cases: {positive_passed}/{len(cases)}")
    probes = _negative_probes()
    print(f"Negative probes rejected: {negative_passed}/{len(probes)}")

    if failures:
        for case_id, messages in failures:
            print(f"FAIL: {case_id}")
            for message in messages:
                print(f"  - {message}")
        print("EVIDENCE_SCHEMA_VALIDATION_FAILED")
        return 1

    print("EVIDENCE_SCHEMA_VALIDATION_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
