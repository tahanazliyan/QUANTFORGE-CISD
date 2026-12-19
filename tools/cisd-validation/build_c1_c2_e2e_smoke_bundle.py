"""Build deterministic RP-07 Phase 5B-5 C1/C2 end-to-end qualification bundles."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

from build_cross_record_ready_smoke_bundle import (
    CUTOFF,
    FEED_ID,
    INSTRUMENT_ID,
    LINEAGE_ID,
    RECORDED_AT,
    SOURCE_LINEAGE_ID,
    _component,
    _evidence_case,
    _evidence_ref,
    _event_case,
    _policy_ref,
    _profile_ref,
    _seal,
    build_model_qualified_bundle,
)
from evidence_hash_contract import canonical_projection_bytes
from identity_contract import expected_event_id


H1_BARS = (
    ("2026-11-20T08:00:00Z", "2026-11-20T09:00:00Z", "revision-h1-0800"),
    ("2026-11-20T09:00:00Z", "2026-11-20T10:00:00Z", "revision-h1-0900"),
)
# The requested H1 scope includes the exact bias as-of instant but no later H1 bar.
H1_START = H1_BARS[0][0]
H1_END = "2026-11-20T10:00:01Z"
H1_BIAS_TIME = "2026-11-20T10:00:00Z"
H1_INITIAL_BREAK_CLOSE = H1_BARS[0][1]
H1_REVERSAL_BREAK_CLOSE = H1_BARS[1][1]


def _make_policy(base: dict[str, Any], artifact_id: str, family: str) -> dict[str, Any]:
    record = copy.deepcopy(base)
    record["artifact_id"] = artifact_id
    record["artifact_body"].update({
        "policy_id": artifact_id,
        "policy_version": "1.0.0",
        "policy_family": family,
        "policy_body_schema_id": f"qf-{family.lower().replace('_', '-')}",
        "policy_body": {"mode": "EXACT_EVIDENCE"},
    })
    return _seal("REGISTRY_ARTIFACT", record)


def _domain_event(
    cases: list[dict[str, Any]],
    case_id: str,
    event_id: str,
    payload_updates: dict[str, Any],
    availability_time: str,
) -> dict[str, Any]:
    event = _event_case(cases, case_id)
    event["envelope"].update({
        "event_type": event["envelope"]["event_type"],
        "source_lineage_id": SOURCE_LINEAGE_ID,
        "dataset_lineage_id": LINEAGE_ID,
        "recorded_at": RECORDED_AT,
        "availability_time": availability_time,
        "availability_basis": "OBSERVED_RECEIPT",
    })
    event["payload"].update(copy.deepcopy(payload_updates))
    event["envelope"]["event_id"] = event_id
    event["envelope"]["event_id"] = expected_event_id(event)
    return event


def _refresh_source_event_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    identity_fields = {
        "domain_events": ("envelope", "event_id"),
        "cisd_events": (None, "event_id"),
        "sweep_events": (None, "sweep_id"),
        "displacement_evidence": (None, "evidence_id"),
        "fvg_events": (None, "fvg_id"),
        "htf_bias_snapshots": (None, "snapshot_id"),
    }
    arrays = {}
    for collection, (nested, id_field) in identity_fields.items():
        def record_key(record: dict[str, Any]) -> str:
            identity = record.get(nested, {}) if nested else record
            return str(identity.get(id_field, ""))
        arrays[collection] = sorted(bundle[collection], key=record_key)
    projection = {
        "hash_recipe_version": "1.0.0",
        "record_type": "SOURCE_EVENT_BUNDLE",
        "bundle": {
            "bundle_id": bundle["bundle_id"],
            "bundle_version": bundle["bundle_version"],
            **arrays,
        },
    }
    return {
        "bundle_id": bundle["bundle_id"],
        "bundle_version": bundle["bundle_version"],
        "content_hash": hashlib.sha256(canonical_projection_bytes(projection)).hexdigest(),
    }


def _add_h1_source_scope(bundle: dict[str, Any]) -> dict[str, Any]:
    """Add two fully admitted H1 bars and their complete immutable source chain."""
    base_profile = bundle["source_capability_profiles"][0]
    h1_profile = copy.deepcopy(base_profile)
    h1_profile["profile_id"] = "profile-h1-test"
    h1_profile["supported_timeframes"] = ["H1"]
    h1_profile = _seal("SOURCE_CAPABILITY_PROFILE", h1_profile)
    h1_profile_ref = _profile_ref(h1_profile)

    base_observation = bundle["source_observations"][0]
    base_admission = bundle["source_admission_assessments"][0]
    base_index = bundle["source_revision_indexes"][0]
    base_entry = copy.deepcopy(base_index["entries"][0])
    base_sync = bundle["source_synchronization_assessments"][0]
    base_ledger = bundle["coverage_ledgers"][0]
    base_ledger_scope = bundle["dataset_manifests"][0]["coverage_scopes"][0]
    base_source_event = next(
        item for item in bundle["domain_events"]
        if item["envelope"]["event_type"] == "SOURCE_CANDLE_REVISION"
    )

    h1_observations: list[dict[str, Any]] = []
    h1_admissions: list[dict[str, Any]] = []
    h1_events: list[dict[str, Any]] = []
    h1_entries: list[dict[str, Any]] = []
    h1_observation_refs: list[dict[str, Any]] = []
    h1_admission_refs: list[dict[str, Any]] = []
    attempt_ids: list[str] = []

    for index, (bar_open, bar_close, revision_id) in enumerate(H1_BARS, start=1):
        observation_id = f"obs-h1-{index}"
        admission_id = f"admission-h1-{index}"
        attempt_id = f"attempt-h1-{index}"
        provider_revision_id = f"provider-rev-h1-{index}"
        candle_hash = hashlib.sha256(revision_id.encode("utf-8")).hexdigest()
        bar_key = {
            "raw_timestamp": bar_open,
            "time_basis": "UTC",
            "timestamp_precision": "SECOND",
            "normalized_bar_open_time": bar_open,
        }

        observation = copy.deepcopy(base_observation)
        observation.update({
            "observation_id": observation_id,
            "source_capability_profile_ref": copy.deepcopy(h1_profile_ref),
            "timeframe": "H1",
            "bar_key": copy.deepcopy(bar_key),
            "raw_payload_ref": f"sha256://raw/{candle_hash}",
            "raw_payload_hash": candle_hash,
            "acquisition_attempt_id": attempt_id,
            "correlation_id": f"correlation-h1-{index}",
            "acquisition_started_at": bar_open,
            "acquisition_completed_at": bar_close,
            "observed_receipt_time": bar_close,
            "recorded_at": RECORDED_AT,
        })
        observation = _seal("SOURCE_OBSERVATION", observation)
        observation_ref = _evidence_ref(
            "SOURCE_OBSERVATION", observation_id, observation, "observation_hash_recipe_version"
        )

        source_event = copy.deepcopy(base_source_event)
        source_event["envelope"].update({
            "recorded_at": RECORDED_AT,
            "availability_time": bar_close,
            "availability_basis": "OBSERVED_RECEIPT",
            "source_lineage_id": SOURCE_LINEAGE_ID,
            "dataset_lineage_id": LINEAGE_ID,
        })
        source_event["payload"].update({
            "source_observation_id": observation_id,
            "candle_revision_id": revision_id,
            "source_feed_id": FEED_ID,
            "source_revision_identity": {"provider_revision_id": provider_revision_id},
            "instrument": {
                "instrument_id": INSTRUMENT_ID,
                "display_symbol": "TEST",
                "venue": "TEST",
            },
            "timeframe": "H1",
            "bar_open_time": bar_open,
            "bar_close_time": bar_close,
            "source_received_time": bar_close,
            "content_hash": candle_hash,
        })
        source_event["envelope"]["event_id"] = expected_event_id(source_event)

        admission = copy.deepcopy(base_admission)
        admission.update({
            "assessment_id": admission_id,
            "observation_refs": [copy.deepcopy(observation_ref)],
            "source_revision_ref": {
                "record_type": "SOURCE_CANDLE_REVISION",
                "record_id": revision_id,
            },
            "timeframe": "H1",
            "bar_key": copy.deepcopy(bar_key),
            "source_capability_profile_ref": copy.deepcopy(h1_profile_ref),
            "availability_time": bar_close,
            "receipt_evidence_ref": copy.deepcopy(observation_ref),
            "synchronization_assessment_ref": {
                "record_type": "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                "record_id": "sync-h1-test",
            },
            "assessment_time": CUTOFF,
            "recorded_at": RECORDED_AT,
        })
        admission = _seal("SOURCE_ADMISSION_ASSESSMENT", admission)
        admission_ref = _evidence_ref(
            "SOURCE_ADMISSION_ASSESSMENT", admission_id, admission, "admission_hash_recipe_version"
        )

        entry = copy.deepcopy(base_entry)
        entry.update({
            "candle_revision_id": revision_id,
            "timeframe": "H1",
            "bar_open_time": bar_open,
            "bar_close_time": bar_close,
            "content_hash": candle_hash,
            "source_revision_identity": {
                "identity_type": "PROVIDER_ISSUED",
                "identity_value": provider_revision_id,
            },
            "availability_time": bar_close,
            "source_admission_ref": copy.deepcopy(admission_ref),
            "selection_disposition": "SELECTED",
        })

        h1_admissions.append(admission)
        h1_admission_refs.append(admission_ref)
        attempt_ids.append(attempt_id)

        h1_observations.append(observation)
        h1_events.append(source_event)
        h1_entries.append(entry)
        h1_observation_refs.append(observation_ref)

    index_record = copy.deepcopy(base_index)
    index_record["entries"] = sorted(
        [*copy.deepcopy(base_index["entries"]), *h1_entries],
        key=lambda item: (
            item["source_feed_id"], item["instrument_id"], item["timeframe"],
            item["bar_open_time"], item["candle_revision_id"],
        ),
    )
    index_record["revision_entry_count"] = len(index_record["entries"])
    index_record = _seal("SOURCE_REVISION_INDEX", index_record)
    index_ref = {
        "index_id": index_record["index_id"],
        "index_version": index_record["index_version"],
        "hash_recipe_version": index_record["index_hash_recipe_version"],
        "content_hash": index_record["content_hash"],
    }

    # The M5 synchronization assessment must pin the same combined immutable
    # Revision Index that the expanded Manifest now references.
    base_sync = copy.deepcopy(base_sync)
    base_sync["source_revision_snapshot_ref"] = copy.deepcopy(index_ref)
    base_sync = _seal("SOURCE_SYNCHRONIZATION_ASSESSMENT", base_sync)
    base_sync_ref = _evidence_ref(
        "SOURCE_SYNCHRONIZATION_ASSESSMENT", "sync-test", base_sync,
        "synchronization_hash_recipe_version"
    )

    sync = copy.deepcopy(base_sync)
    sync.update({
        "assessment_id": "sync-h1-test",
        "source_capability_profile_ref": copy.deepcopy(h1_profile_ref),
        "timeframe": "H1",
        "requested_range": {
            "market_time_start": H1_START,
            "market_time_end": H1_END,
            "interval_convention": "[start,end)",
        },
        "acquisition_attempt_refs": attempt_ids,
        "source_revision_snapshot_ref": copy.deepcopy(index_ref),
        "returned_bounds": {
            "first_returned_bar_key": H1_BARS[0][0],
            "last_returned_bar_key": H1_BARS[-1][0],
        },
        "expected_count": len(H1_BARS),
        "returned_count": len(H1_BARS),
        "recorded_at": RECORDED_AT,
    })
    sync = _seal("SOURCE_SYNCHRONIZATION_ASSESSMENT", sync)
    sync_ref = _evidence_ref(
        "SOURCE_SYNCHRONIZATION_ASSESSMENT", "sync-h1-test", sync, "synchronization_hash_recipe_version"
    )

    h1_counts = {
        "expected_slot_count": len(H1_BARS),
        "admitted_revision_count": len(H1_BARS),
        "missing_count": 0,
        "unavailable_count": 0,
        "quarantined_count": 0,
        "unresolved_count": 0,
        "scheduled_closure_count": 0,
        "exceptional_closure_count": 0,
        "unresolved_non_trading_interval_count": 0,
    }
    ledger = copy.deepcopy(base_ledger)
    ledger["ledger_id"] = "ledger-h1-test"
    ledger["coverage_scope"].update({
        "timeframe": "H1",
        "market_time_start": H1_START,
        "market_time_end": H1_END,
        "coverage_counts": copy.deepcopy(h1_counts),
    })
    ledger["expected_slots"] = [{
        "expected_slot_id": f"slot-h1-{index}",
        "bar_open_time": bar_open,
        "bar_close_time": bar_close,
        "disposition": "ADMITTED_REVISION",
        "candle_revision_id": revision_id,
        "reason_codes": [],
    } for index, (bar_open, bar_close, revision_id) in enumerate(H1_BARS, start=1)]
    ledger["coverage_counts"] = copy.deepcopy(h1_counts)
    ledger["recorded_at"] = RECORDED_AT
    ledger = _seal("COVERAGE_LEDGER", ledger)
    ledger_ref = {
        "ledger_id": ledger["ledger_id"],
        "ledger_version": ledger["ledger_version"],
        "hash_recipe_version": ledger["ledger_hash_recipe_version"],
        "content_hash": ledger["content_hash"],
    }

    manifest = bundle["dataset_manifests"][0]
    h1_scope = copy.deepcopy(base_ledger_scope)
    h1_scope.update({
        "timeframe": "H1",
        "market_time_start": H1_START,
        "market_time_end": H1_END,
        "coverage_ledger_ref": copy.deepcopy(ledger_ref),
        "coverage_counts": copy.deepcopy(h1_counts),
    })
    manifest["coverage_scopes"].append(h1_scope)
    manifest["source_revision_index_ref"] = copy.deepcopy(index_ref)
    manifest["synchronization_evidence_refs"] = [
        copy.deepcopy(base_sync_ref), copy.deepcopy(sync_ref)
    ]
    manifest = _seal("DATASET_MANIFEST", manifest)
    manifest_ref = {
        "manifest_id": manifest["manifest_id"],
        "manifest_version": manifest["manifest_version"],
        "content_hash": manifest["content_hash"],
    }

    bundle["source_capability_profiles"].append(h1_profile)
    bundle["source_observations"].extend(h1_observations)
    bundle["source_admission_assessments"].extend(h1_admissions)
    bundle["source_synchronization_assessments"] = [base_sync, sync]
    bundle["source_revision_indexes"] = [index_record]
    bundle["coverage_ledgers"].append(ledger)
    bundle["dataset_manifests"] = [manifest]
    bundle["domain_events"].extend(h1_events)

    request = bundle["validation_context_requests"][0]
    context = bundle["validation_contexts"][0]
    h1_requested_scope = {
        key: h1_scope[key] for key in (
            "source_feed_id", "instrument_id", "timeframe",
            "market_time_start", "market_time_end", "interval_convention",
        )
    }
    request["dataset_manifest_ref"] = copy.deepcopy(manifest_ref)
    request["requested_scopes"].append(copy.deepcopy(h1_requested_scope))
    request["requested_market_time_interval"]["market_time_end"] = H1_END

    context["dataset_manifest_ref"] = copy.deepcopy(manifest_ref)
    context["requested_scopes"] = copy.deepcopy(request["requested_scopes"])
    context["source_revision_index_ref"] = copy.deepcopy(index_ref)
    context["coverage_ledger_refs"].append(copy.deepcopy(ledger_ref))
    context["source_admission_evidence_refs"].extend(copy.deepcopy(h1_admission_refs))
    context["source_synchronization_evidence_refs"] = [
        copy.deepcopy(base_sync_ref), copy.deepcopy(sync_ref)
    ]

    component_updates = {
        "dataset-manifest": manifest_ref,
        "source-revision-index": index_ref,
        "source-synchronization": base_sync_ref,
    }
    for component in context["component_resolutions"]:
        if component["component_id"] in component_updates:
            component["resolved_ref"] = copy.deepcopy(component_updates[component["component_id"]])

    context["component_resolutions"].append(_component("coverage-ledger-h1", ledger_ref))
    context["component_resolutions"].append(_component("source-synchronization-h1", sync_ref))
    context["component_resolutions"].append(_component("source-capability-profile-h1", h1_profile_ref))
    for index, (observation_ref, admission_ref, bar) in enumerate(
        zip(h1_observation_refs, h1_admission_refs, H1_BARS), start=1
    ):
        context["component_resolutions"].extend([
            _component(f"source-observation-h1-{index}", observation_ref),
            _component(f"source-admission-h1-{index}", admission_ref),
            _component(f"source-candle-revision-h1-{index}", {
                "record_type": "SOURCE_CANDLE_REVISION",
                "record_id": bar[2],
            }),
        ])

    bundle["validation_context_requests"] = [request]
    bundle["validation_contexts"] = [context]
    return {
        "manifest_ref": manifest_ref,
        "index_ref": index_ref,
        "h1_profile_ref": h1_profile_ref,
        "h1_scope": h1_scope,
    }


def _make_swing(
    cases: list[dict[str, Any]],
    swing_id: str,
    swing_type: str,
    pivot_time: str,
    confirmation_time: str,
    seed: str,
) -> dict[str, Any]:
    revisions = [f"{seed}-window-{index}" for index in range(1, 8)]
    return _domain_event(
        cases,
        "SwingConfirmation.valid",
        "",
        {
            "swing_id": swing_id,
            "swing_type": swing_type,
            "instrument": {"instrument_id": INSTRUMENT_ID, "display_symbol": "TEST", "venue": "TEST"},
            "timeframe": "H1",
            "pivot_candle_revision_id": revisions[3],
            "source_window_candle_revision_ids": revisions,
            "pivot_window_index": 3,
            "pivot_price": "1.105",
            "pivot_time": pivot_time,
            "confirmation_candle_revision_id": revisions[6],
            "confirmation_time": confirmation_time,
            "left_confirmation_count": 3,
            "right_confirmation_count": 3,
        },
        confirmation_time,
    )


def _build_h1_structure(bundle: dict[str, Any], model_id: str) -> str:
    event_cases = json.loads(
        (Path(__file__).resolve().parent / "schema_smoke_cases.json").read_text(encoding="utf-8")
    )
    policy_base = next(item for item in bundle["registry_artifacts"] if item["artifact_id"] == "availability-test")
    break_policy = _make_policy(policy_base, "break-reference-policy-h1", "BREAK_REFERENCE_SELECTOR")
    break_policy_ref = _policy_ref(break_policy)
    break_event_policy_ref = {"policy_id": break_policy_ref["policy_id"], "policy_version": "1.0.0"}
    bundle["registry_artifacts"].append(break_policy)
    mss_policy_ref = None

    if model_id == "C2":
        mss_policy = _make_policy(policy_base, "protected-level-policy-h1", "PROTECTED_LEVEL_SELECTOR")
        mss_policy_ref = _policy_ref(mss_policy)
        mss_event_policy_ref = {"policy_id": mss_policy_ref["policy_id"], "policy_version": "1.0.0"}
        bundle["registry_artifacts"].append(mss_policy)
    else:
        mss_event_policy_ref = None

    def make_transition(event_id: str, transition_id: str, direction: str, as_of: str,
                        transition_kind: str, source_break_id: str, previous_id: str | None,
                        directional_epoch: str, protection_epoch: str, active_level: str) -> dict[str, Any]:
        updates = {
            "transition_snapshot_id": transition_id,
            "instrument": {"instrument_id": INSTRUMENT_ID, "display_symbol": "TEST", "venue": "TEST"},
            "timeframe": "H1",
            "structural_direction": direction,
            "as_of_time": as_of,
            "evaluation_cutoff": CUTOFF,
            "transition_kind": transition_kind,
            "transition_policy_ref": copy.deepcopy(break_event_policy_ref),
            "source_break_event_ids": [source_break_id],
            "controlling_break_event_id": source_break_id,
            "directional_state_epoch_id": directional_epoch,
            "protection_epoch_id": protection_epoch,
            "active_protected_level_id": active_level,
            "reason_codes": [],
        }
        if previous_id:
            updates["previous_snapshot_id"] = previous_id
        return _domain_event(
            event_cases, "StructuralTransitionSnapshot.bullish.valid", event_id,
            updates, as_of,
        )

    initial_low = _make_swing(
        event_cases, "swing-low-initial-h1", "SWING_LOW",
        "2026-11-20T07:00:00Z", "2026-11-20T07:30:00Z", "initial-low",
    )
    protected_high = _make_swing(
        event_cases, "swing-high-protected-h1", "SWING_HIGH",
        "2026-11-20T07:15:00Z", "2026-11-20T07:45:00Z", "protected-high",
    )
    accepted_low = _make_swing(
        event_cases, "swing-low-accepted-h1", "SWING_LOW",
        "2026-11-20T09:10:00Z", "2026-11-20T09:30:00Z", "accepted-low",
    )

    initial_break = _domain_event(
        event_cases, "StructuralBreak.bearish.valid", "",
        {
            "structural_break_id": "break-initial-bearish-h1",
            "instrument": {"instrument_id": INSTRUMENT_ID, "display_symbol": "TEST", "venue": "TEST"},
            "timeframe": "H1",
            "break_direction": "BEARISH",
            "source_level_id": "swing-low-initial-h1",
            "source_swing_id": "swing-low-initial-h1",
            "source_level_type": "SWING_LOW",
            "source_level_price": "1.1",
            "break_candle_revision_id": H1_BARS[0][2],
            "break_candle_close_time": H1_INITIAL_BREAK_CLOSE,
            "break_close_price": "1.099",
            "comparison_operator": "STRICTLY_LESS_THAN",
            "selection_policy_ref": copy.deepcopy(break_event_policy_ref),
            "break_predicate_policy_ref": copy.deepcopy(break_event_policy_ref),
            "evaluation_cutoff": CUTOFF,
            "source_swing_contract_version": "1.0.0",
        },
        H1_INITIAL_BREAK_CLOSE,
    )
    reversal_break = _domain_event(
        event_cases, "StructuralBreak.bullish.valid", "",
        {
            "structural_break_id": "break-reversal-bullish-h1",
            "instrument": {"instrument_id": INSTRUMENT_ID, "display_symbol": "TEST", "venue": "TEST"},
            "timeframe": "H1",
            "break_direction": "BULLISH",
            "source_level_id": "swing-high-protected-h1",
            "source_swing_id": "swing-high-protected-h1",
            "source_level_type": "SWING_HIGH",
            "source_level_price": "1.105",
            "break_candle_revision_id": H1_BARS[1][2],
            "break_candle_close_time": H1_REVERSAL_BREAK_CLOSE,
            "break_close_price": "1.106",
            "comparison_operator": "STRICTLY_GREATER_THAN",
            "selection_policy_ref": copy.deepcopy(break_event_policy_ref),
            "break_predicate_policy_ref": copy.deepcopy(break_event_policy_ref),
            "evaluation_cutoff": CUTOFF,
            "source_swing_contract_version": "1.0.0",
        },
        H1_REVERSAL_BREAK_CLOSE,
    )

    pre_snapshot = make_transition(
        "event-h1-pre-snapshot", "snapshot-h1-pre", "BEARISH",
        H1_INITIAL_BREAK_CLOSE, "INITIALIZATION",
        initial_break["envelope"]["event_id"], None,
        "direction-h1-pre", "protection-h1-pre", "swing-high-protected-h1",
    )
    accepted_snapshot = make_transition(
        "event-h1-accepted-snapshot", "snapshot-h1-accepted", "BULLISH",
        H1_REVERSAL_BREAK_CLOSE, "REVERSAL",
        reversal_break["envelope"]["event_id"], "snapshot-h1-pre",
        "direction-h1-accepted", "protection-h1-accepted", "swing-low-accepted-h1",
    )

    domain_events = [
        initial_low, protected_high, accepted_low,
        initial_break, reversal_break, pre_snapshot, accepted_snapshot,
    ]

    for index, (break_event, swing_id, close_time) in enumerate((
        (initial_break, "swing-low-initial-h1", H1_INITIAL_BREAK_CLOSE),
        (reversal_break, "swing-high-protected-h1", H1_REVERSAL_BREAK_CLOSE),
    ), start=1):
        consumption = _domain_event(
            event_cases, "ConsumptionRecorded.structural_break_reference.valid", "",
            {
                "consumption_record_id": f"consumption-break-h1-{index}",
                "consumed_object_type": "SWING",
                "consumed_object_id": swing_id,
                "purpose": "STRUCTURAL_BREAK_REFERENCE",
                "consuming_event_id": break_event["envelope"]["event_id"],
                "policy_ref": copy.deepcopy(break_event_policy_ref),
                "event_time": close_time,
                "reason_code": "RAW_BREAK_REFERENCE_CONSUMED",
            },
            "2026-11-20T11:00:00Z",
        )
        domain_events.append(consumption)

    mss_event_id = ""
    if model_id == "C2":
        candidate = _domain_event(
            event_cases, "MSSCandidate.valid", "",
            {
                "mss_candidate_id": "mss-candidate-h1-c2",
                "direction": "BULLISH",
                "source_structural_break_event_id": reversal_break["envelope"]["event_id"],
                "protected_level_id": "swing-high-protected-h1",
                "protected_swing_id": "swing-high-protected-h1",
                "protection_epoch_id": "protection-h1-pre",
                "pre_transition_snapshot_id": "snapshot-h1-pre",
                "break_candle_revision_id": H1_BARS[1][2],
                "evaluation_cutoff": CUTOFF,
                "mss_policy_ref": copy.deepcopy(mss_event_policy_ref),
            },
            "2026-11-22T09:58:00Z",
        )
        accepted = _domain_event(
            event_cases, "MSSRoleAccepted.valid", "",
            {
                "mss_role_id": "mss-role-h1-c2",
                "mss_candidate_id": "mss-candidate-h1-c2",
                "direction": "BULLISH",
                "source_structural_break_event_id": reversal_break["envelope"]["event_id"],
                "protected_level_id": "swing-high-protected-h1",
                "protected_swing_id": "swing-high-protected-h1",
                "protection_epoch_id": "protection-h1-pre",
                "pre_transition_snapshot_id": "snapshot-h1-pre",
                "accepted_transition_snapshot_id": "snapshot-h1-accepted",
                "break_candle_revision_id": H1_BARS[1][2],
                "evaluation_cutoff": CUTOFF,
                "mss_policy_ref": copy.deepcopy(mss_event_policy_ref),
            },
            "2026-11-22T09:59:00Z",
        )
        candidate_consumption = _domain_event(
            event_cases, "ConsumptionRecorded.protected_level_reversal.valid", "",
            {
                "consumption_record_id": "consumption-mss-h1-c2",
                "consumed_object_type": "PROTECTED_LEVEL",
                "consumed_object_id": "swing-high-protected-h1",
                "purpose": "PROTECTED_LEVEL_REVERSAL",
                "consuming_event_id": candidate["envelope"]["event_id"],
                "policy_ref": copy.deepcopy(mss_event_policy_ref),
                "protection_epoch_id": "protection-h1-pre",
                "directional_state_epoch_id": "direction-h1-pre",
                "event_time": CUTOFF,
                "reason_code": "MSS_CANDIDATE_PROTECTED_LEVEL_CONSUMPTION",
            },
            "2026-11-22T09:59:30Z",
        )
        domain_events.extend([candidate, accepted, candidate_consumption])
        mss_event_id = accepted["envelope"]["event_id"]

    bundle["domain_events"].extend(domain_events)

    # Pin the additional structural policies in the immutable Context Request and Context.
    policy_refs = [copy.deepcopy(break_policy_ref)]
    if mss_policy_ref is not None:
        policy_refs.append(copy.deepcopy(mss_policy_ref))
    request = bundle["validation_context_requests"][0]
    context = bundle["validation_contexts"][0]
    request["required_policy_refs"].extend(policy_refs)
    context["resolved_policy_refs"].extend(policy_refs)
    for index, policy_ref in enumerate(policy_refs, start=1):
        context["component_resolutions"].append(_component(f"policy-structural-{index}", policy_ref))

    bias = _event_case(event_cases, "HTFBiasSnapshot.valid")
    bias.update({
        "snapshot_id": "bias-h1-c1c2",
        "symbol": "TEST",
        "timeframe": "H1",
        "state": "BULLISH",
        "as_of_time": H1_BIAS_TIME,
        "availability_time": H1_BIAS_TIME,
        "method": "CONFIRMED_MARKET_STRUCTURE",
        "dataset_lineage_id": LINEAGE_ID,
        "instrument_id": INSTRUMENT_ID,
        "structural_transition_snapshot_id": "snapshot-h1-accepted",
    })
    bundle["htf_bias_snapshots"] = [bias]
    return mss_event_id


def build_c1_c2_bundle(model_id: str) -> dict[str, Any]:
    if model_id not in {"C1", "C2"}:
        raise ValueError("Phase 5B-5 builder supports C1 and C2 only.")

    bundle = build_model_qualified_bundle("B")
    _add_h1_source_scope(bundle)
    _build_h1_structure(bundle, model_id)

    event_cases = json.loads(
        (Path(__file__).resolve().parent / "schema_smoke_cases.json").read_text(encoding="utf-8")
    )
    displacement = _event_case(event_cases, "DisplacementEvidence.valid")
    displacement.update({
        "evidence_id": "displacement-c1c2",
        "direction": "BULLISH",
        "availability_time": "2026-11-20T10:00:00Z",
        "qualified": True,
        "dataset_lineage_id": LINEAGE_ID,
        "instrument_id": INSTRUMENT_ID,
        "timeframe": "M5",
    })
    fvg = _event_case(event_cases, "FVGEvent.valid")
    fvg.update({
        "fvg_id": "fvg-c1c2",
        "symbol": "TEST",
        "timeframe": "M5",
        "direction": "BULLISH",
        "availability_time": "2026-11-20T10:00:00Z",
        "lifecycle_state": "ACTIVE",
        "dataset_lineage_id": LINEAGE_ID,
        "instrument_id": INSTRUMENT_ID,
    })
    bundle["displacement_evidence"] = [displacement]
    bundle["fvg_events"] = [fvg]

    mss_event_id = next(
        (event["envelope"]["event_id"] for event in bundle["domain_events"]
         if event["envelope"]["event_type"] == "MSS_ROLE_ACCEPTED"),
        None,
    )
    qualification = bundle["model_qualifications"][0]
    manifest = bundle["dataset_manifests"][0]
    qualification["dataset_manifest_ref"] = {
        "manifest_id": manifest["manifest_id"],
        "manifest_version": manifest["manifest_version"],
        "content_hash": manifest["content_hash"],
    }
    qualification.update({
        "qualification_id": f"qualification-{model_id.lower()}-e2e",
        "model_id": model_id,
        "evaluation_time": "2026-11-22T09:59:45Z",
        "availability_time": "2026-11-22T09:59:46Z",
        "displacement_evidence_id": "displacement-c1c2",
        "fvg_event_id": "fvg-c1c2",
        "htf_bias_snapshot_id": "bias-h1-c1c2",
    })
    if model_id == "C2":
        qualification["mss_event_id"] = mss_event_id
    else:
        qualification.pop("mss_event_id", None)
    qualification = _seal("MODEL_QUALIFICATION", qualification)
    bundle["model_qualifications"] = [qualification]

    source_bundle_ref = _refresh_source_event_bundle(bundle)
    request = bundle["validation_context_requests"][0]
    request["source_event_bundle_refs"] = [source_bundle_ref]
    request = _seal("VALIDATION_CONTEXT_REQUEST", request)
    bundle["validation_context_requests"] = [request]
    context = bundle["validation_contexts"][0]
    context = _seal("VALIDATION_CONTEXT", context)
    bundle["validation_contexts"] = [context]
    qualification["validation_context_ref"] = {
        "context_id": context["context_id"],
        "hash_recipe_version": context["context_hash_recipe_version"],
        "content_hash": context["content_hash"],
    }
    qualification = _seal("MODEL_QUALIFICATION", qualification)
    bundle["model_qualifications"] = [qualification]
    return bundle


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build a deterministic C1/C2 Phase 5B-5 end-to-end bundle.")
    parser.add_argument("--model", choices=("C1", "C2"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_c1_c2_bundle(args.model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PHASE5B5_{args.model}_BUNDLE_WRITTEN: {args.output}")
    print(f"domain_event_count: {len(result['domain_events'])}")
    print(f"qualification_id: {result['model_qualifications'][0]['qualification_id']}")
