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
        ("SourceCandleRevision.reject_missing_revision_identity", 9, lambda e: e["payload"].pop("source_revision_identity")),
        ("SourceCandleRevision.reject_numeric_price", 9, lambda e: e["payload"]["ohlc"].update(open=1.1)),
        ("SourceCandleRevision.reject_both_revision_identity_forms", 9, lambda e: e["payload"]["source_revision_identity"].update(local_observation_revision=2)),
        ("SourceCorrection.reject_missing_provenance", 10, lambda e: e["payload"].pop("correction_provenance")),
        ("SwingConfirmation.reject_six_candle_window", 11, lambda e: e["payload"]["source_window_candle_revision_ids"].pop()),
        ("SwingConfirmation.reject_unapproved_payload_field", 11, lambda e: e["payload"].update(unapproved_field=True)),
        ("DomainEvent.reject_mismatched_discriminator", 9, lambda e: e["envelope"].update(event_type="SOURCE_CORRECTION")),
        ("DomainEvent.reject_unknown_discriminator", 9, lambda e: e["envelope"].update(event_type="FUTURE_EVENT")),
        ("SourceCandleRevision.reject_observed_without_receipt", 9, lambda e: e["payload"].pop("source_received_time")),
        ("SourceCandleRevision.reject_simulated_without_assumption", 9, lambda e: e["envelope"].update(availability_basis="SIMULATED_BAR_CLOSE")),
        ("SourceCandleRevision.reject_unknown_with_fabricated_availability", 9, lambda e: e["envelope"].update(availability_basis="UNKNOWN")),
        ("SourceCorrection.reject_observed_without_receipt", 10, lambda e: e["payload"].pop("correction_source_received_time")),
        ("SwingConfirmation.reject_missing_dataset_lineage", 11, lambda e: e["envelope"].pop("dataset_lineage_id")),
        ("SourceCandleRevision.reject_zero_positive_price", 9, lambda e: e["payload"]["ohlc"].update(open="0")),
        ("SourceCandleRevision.reject_negative_tick_size", 9, lambda e: e["payload"]["instrument_specification_snapshot"].update(tick_size="-0.00001")),
        ("SourceCandleRevision.reject_leading_zero_price", 9, lambda e: e["payload"]["ohlc"].update(open="01.1")),
        ("SourceCandleRevision.reject_trailing_zero_price", 9, lambda e: e["payload"]["ohlc"].update(open="1.10")),
        ("SourceCandleRevision.reject_exponent_price", 9, lambda e: e["payload"]["ohlc"].update(open="1e-3")),
        ("StructuralBreak.reject_direction_type_mismatch", 15, lambda e: e["payload"].update(source_level_type="SWING_LOW")),
        ("StructuralBreak.reject_missing_dataset_lineage", 15, lambda e: e["envelope"].pop("dataset_lineage_id")),
        ("TransitionSnapshot.reject_direction_without_protection", 17, lambda e: e["payload"].pop("active_protected_level_id")),
        ("BOSRole.reject_unapproved_payload_field", 18, lambda e: e["payload"].update(unapproved=True)),
        ("MSSCandidate.reject_missing_protection_epoch", 19, lambda e: e["payload"].pop("protection_epoch_id")),
        ("MSSAccepted.reject_wrong_discriminator", 20, lambda e: e["envelope"].update(event_type="MSS_CANDIDATE")),
        ("Consumption.reject_missing_directional_epoch", 21, lambda e: e["payload"].pop("directional_state_epoch_id")),
        ("Consumption.reject_missing_protection_epoch", 22, lambda e: e["payload"].pop("protection_epoch_id")),
        ("Consumption.reject_wrong_raw_reference_object_type", 23, lambda e: e["payload"].update(consumed_object_type="PROTECTED_LEVEL")),
        ("Lifecycle.reject_unknown_state", 24, lambda e: e["payload"].update(to_state="EXPIRED")),
        ("Freshness.reject_missing_policy", 25, lambda e: e["payload"].pop("policy_ref")),
        ("Eligibility.reject_missing_evidence", 26, lambda e: e["payload"].pop("evidence_event_ids")),
        ("Dependency.reject_missing_downstream", 27, lambda e: e["payload"].pop("downstream_ref")),
        ("Invalidation.reject_empty_dependency_path", 28, lambda e: e["payload"].update(dependency_edge_ids=[])),
        ("Reevaluation.reject_missing_trigger", 29, lambda e: e["payload"].pop("trigger_event_id")),
        ("Replay.reject_corrected_without_corrections", 30, lambda e: e["payload"].pop("correction_event_ids")),
        ("Replay.reject_as_known_with_corrections", 30, lambda e: e["payload"].update(replay_mode="AS_KNOWN_AT_TIME")),
        ("ModelQualification.v1.reject_C2_without_accepted_MSS_reference", 31, lambda e: e.pop("mss_event_id")),
        ("ModelQualification.v1.reject_A_without_CISD", 31, lambda e: (e.update(model_id="A"), e.pop("cisd_event_id"))),
        ("ModelQualification.v1.reject_B_without_sweep", 31, lambda e: (e.update(model_id="B"), e.pop("sweep_event_id"))),
        ("ModelQualification.v1.reject_C1_without_FVG", 31, lambda e: (e.update(model_id="C1"), e.pop("fvg_event_id"))),
        ("ModelQualification.v1.reject_pending_without_prerequisite", 31, lambda e: e.update(decision="PENDING")),
        ("ModelQualification.v1.reject_rejected_without_reason", 31, lambda e: e.update(decision="REJECTED", reason_codes=[])),
        ("ModelQualification.v1.reject_missing_context_hash", 31, lambda e: e.pop("validation_context_ref")),
        ("ModelQualification.v1.reject_wrong_qualification_policy_family", 31, lambda e: e["qualification_policy_ref"].update(policy_family="CONSUMER_ELIGIBILITY")),
        ("TransitionSnapshot.UNKNOWN.reject_protection_epoch", 32, lambda e: e["payload"].update(protection_epoch_id="must-not-exist")),
        ("TransitionSnapshot.UNKNOWN.reject_directional_epoch", 32, lambda e: e["payload"].update(directional_state_epoch_id="must-not-exist")),
        ("TransitionSnapshot.UNKNOWN.reject_transition_kind", 32, lambda e: e["payload"].update(transition_kind="REVERSAL")),
        ("TransitionSnapshot.UNKNOWN.reject_empty_reason_codes", 32, lambda e: e["payload"].update(reason_codes=[])),
        ("TransitionSnapshot.NEUTRAL.reject_active_protected_level", 32, lambda e: e["payload"].update(structural_direction="NEUTRAL", active_protected_level_id="must-not-exist")),
        ("CISDEvent.reject_empty_dataset_lineage", 2, lambda e: e.update(dataset_lineage_id="")),
        ("CISDEvent.reject_empty_instrument_id", 2, lambda e: e.update(instrument_id="")),
        ("SweepEvent.reject_empty_instrument_id", 4, lambda e: e.update(instrument_id="")),
        ("DisplacementEvidence.reject_invalid_timeframe", 5, lambda e: e.update(timeframe="H5")),
        ("FVGEvent.reject_empty_dataset_lineage", 6, lambda e: e.update(dataset_lineage_id="")),
        ("HTFBiasSnapshot.reject_empty_transition_snapshot_id", 7, lambda e: e.update(structural_transition_snapshot_id="")),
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
