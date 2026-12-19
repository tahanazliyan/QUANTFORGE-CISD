"""Build a deterministic, positive RP-07 Phase 5B-4 context fixture from frozen smoke cases."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Any

from evidence_hash_contract import canonical_projection_bytes, compute_record_content_hash
from identity_contract import expected_event_id
from cross_record_resolver import RESOLVER_VERSION


HERE = Path(__file__).resolve().parent
LINEAGE_ID = "dataset-lineage-test"
SOURCE_LINEAGE_ID = "source-lineage-test"
FEED_ID = "feed-test"
INSTRUMENT_ID = "instrument-test"
TIMEFRAME = "M5"
BAR_OPEN = "2026-11-20T00:00:00Z"
BAR_CLOSE = "2026-11-20T00:05:00Z"
RECEIPT_TIME = BAR_CLOSE
CUTOFF = "2026-11-22T10:00:00Z"
RECORDED_AT = CUTOFF
BUNDLE_ID = "bundle-test"
BUNDLE_VERSION = "1.0.0"
CANDLE_CONTENT_HASH = "a" * 64


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _evidence_case(cases: list[dict[str, Any]], case_id: str) -> dict[str, Any]:
    for item in cases:
        if item.get("case_id") == case_id:
            return copy.deepcopy(item["record"])
    raise KeyError(f"Evidence smoke case not found: {case_id}")


def _event_case(cases: list[dict[str, Any]], case_id: str) -> dict[str, Any]:
    for item in cases:
        if item.get("case_id") == case_id:
            return copy.deepcopy(item["event"])
    raise KeyError(f"Primary schema smoke case not found: {case_id}")


def _seal(record_type: str, record: dict[str, Any]) -> dict[str, Any]:
    record["content_hash"] = compute_record_content_hash(record_type, record)
    return record


def _artifact_ref(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "artifact_type": record["artifact_type"],
        "artifact_id": record["artifact_id"],
        "artifact_version": record["artifact_version"],
        "content_hash": record["content_hash"],
    }


def _policy_ref(record: dict[str, Any]) -> dict[str, Any]:
    body = record["artifact_body"]
    return {
        "policy_id": body["policy_id"],
        "policy_version": body["policy_version"],
        "policy_family": body["policy_family"],
        "content_hash": record["content_hash"],
    }


def _profile_ref(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "profile_id": record["profile_id"],
        "profile_version": record["profile_version"],
        "content_hash": record["content_hash"],
    }


def _evidence_ref(record_type: str, record_id: str, record: dict[str, Any], recipe_field: str) -> dict[str, Any]:
    return {
        "record_type": record_type,
        "record_id": record_id,
        "hash_recipe_version": record[recipe_field],
        "content_hash": record["content_hash"],
    }


def _component(component_id: str, resolved_ref: dict[str, Any]) -> dict[str, Any]:
    return {
        "component_id": component_id,
        "status": "RESOLVED",
        "reason_codes": [],
        "resolved_ref": copy.deepcopy(resolved_ref),
    }


def build_bundle() -> dict[str, Any]:
    evidence_cases = _load_json(HERE / "evidence_schema_smoke_cases.json")["cases"]
    event_cases = _load_json(HERE / "schema_smoke_cases.json")

    calendar = _evidence_case(evidence_cases, "CalendarRegistryArtifact.valid")
    calendar["artifact_id"] = "calendar-test"
    calendar["scope"] = {"source_feed_id": FEED_ID}
    calendar["effective_from"] = "2026-01-01T00:00:00Z"
    calendar["artifact_body"]["weekly_session_windows"] = [{
        "session_id": "fri",
        "weekday": "FRI",
        "session_label": "all-day",
        "local_open": "00:00",
        "local_close": "23:59",
        "boundary_convention": "[open,close)",
    }]
    calendar["artifact_body"]["timeframe_schedules"].append({
        "timeframe": "H1",
        "rule_id": "h1-bars",
        "rule_version": "1.0.0",
        "bar_alignment_rule": "UTC-aligned one-hour bars",
    })
    calendar = _seal("REGISTRY_ARTIFACT", calendar)
    calendar_ref = _artifact_ref(calendar)

    instrument_spec = _evidence_case(evidence_cases, "InstrumentSpecificationRegistryArtifact.valid")
    instrument_spec["artifact_id"] = "instrument-spec-test"
    instrument_spec["scope"] = {"source_feed_id": FEED_ID}
    instrument_spec["artifact_body"].update({
        "instrument_id": INSTRUMENT_ID,
        "specification_version": "1.0.0",
        "tick_size": "0.00001",
    })
    instrument_spec = _seal("REGISTRY_ARTIFACT", instrument_spec)
    instrument_spec_ref = _artifact_ref(instrument_spec)

    availability_policy = _evidence_case(evidence_cases, "PolicyRegistryArtifact.valid")
    availability_policy["artifact_id"] = "availability-test"
    availability_policy["scope"] = {"source_feed_id": FEED_ID}
    availability_policy["artifact_body"].update({
        "policy_id": "availability-test",
        "policy_version": "1.0.0",
        "policy_family": "AVAILABILITY_ASSUMPTION",
        "policy_body": {"basis": "OBSERVED_RECEIPT"},
    })
    availability_policy = _seal("REGISTRY_ARTIFACT", availability_policy)
    availability_policy_ref = _policy_ref(availability_policy)

    revision_policy = copy.deepcopy(availability_policy)
    revision_policy["artifact_id"] = "revision-select-test"
    revision_policy["artifact_body"].update({
        "policy_id": "revision-select-test",
        "policy_family": "SOURCE_REVISION_SELECTION",
        "policy_body_schema_id": "qf-source-revision-selection",
        "policy_body": {"selection_mode": "DETERMINISTIC"},
    })
    revision_policy = _seal("REGISTRY_ARTIFACT", revision_policy)
    revision_policy_ref = _policy_ref(revision_policy)

    admission_policy = copy.deepcopy(availability_policy)
    admission_policy["artifact_id"] = "source-admission-test"
    admission_policy["artifact_body"].update({
        "policy_id": "source-admission-test",
        "policy_family": "SOURCE_ADMISSION",
        "policy_body_schema_id": "qf-source-admission",
        "policy_body": {"admission_mode": "EXPLICIT_EVIDENCE"},
    })
    admission_policy = _seal("REGISTRY_ARTIFACT", admission_policy)
    admission_policy_ref = _policy_ref(admission_policy)

    profile = _evidence_case(evidence_cases, "SourceCapabilityProfile.valid")
    profile["source_feed_id"] = FEED_ID
    profile["source_adapter_id"] = "adapter-test"
    profile["source_adapter_version"] = "1.0.0"
    profile["supported_timeframes"] = ["M5"]
    profile["applicability_scope"] = {"source_feed_id": FEED_ID}
    profile = _seal("SOURCE_CAPABILITY_PROFILE", profile)
    profile_ref = _profile_ref(profile)

    observation = _evidence_case(evidence_cases, "SourceObservation.valid")
    observation.update({
        "observation_id": "obs-test",
        "source_feed_id": FEED_ID,
        "source_endpoint_id": "endpoint-test",
        "source_capability_profile_ref": copy.deepcopy(profile_ref),
        "instrument_id": INSTRUMENT_ID,
        "provider_symbol": "TEST",
        "timeframe": TIMEFRAME,
        "bar_key": {
            "raw_timestamp": BAR_OPEN,
            "time_basis": "UTC",
            "timestamp_precision": "SECOND",
            "normalized_bar_open_time": BAR_OPEN,
        },
        "acquisition_attempt_id": "attempt-1",
        "acquisition_started_at": BAR_OPEN,
        "acquisition_completed_at": RECEIPT_TIME,
        "observed_receipt_time": RECEIPT_TIME,
        "recorded_at": RECORDED_AT,
    })
    observation = _seal("SOURCE_OBSERVATION", observation)
    observation_ref = _evidence_ref("SOURCE_OBSERVATION", "obs-test", observation, "observation_hash_recipe_version")

    source_event = _event_case(event_cases, "SourceCandleRevision.valid")
    source_event["envelope"].update({
        "event_type": "SOURCE_CANDLE_REVISION",
        "dataset_lineage_id": LINEAGE_ID,
        "source_lineage_id": SOURCE_LINEAGE_ID,
        "recorded_at": RECORDED_AT,
        "availability_time": RECEIPT_TIME,
        "availability_basis": "OBSERVED_RECEIPT",
    })
    source_event["payload"].update({
        "source_observation_id": "obs-test",
        "candle_revision_id": "revision-test",
        "source_feed_id": FEED_ID,
        "source_revision_identity": {"provider_revision_id": "provider-rev-1"},
        "instrument": {
            "instrument_id": INSTRUMENT_ID,
            "display_symbol": "TEST",
            "venue": "TEST",
        },
        "timeframe": TIMEFRAME,
        "bar_open_time": BAR_OPEN,
        "bar_close_time": BAR_CLOSE,
        "source_received_time": RECEIPT_TIME,
        "instrument_specification_snapshot": {
            "specification_version": "1.0.0",
            "tick_size": "0.00001",
        },
        "calendar_reference": {
            "calendar_id": calendar_ref["artifact_id"],
            "calendar_version": calendar_ref["artifact_version"],
        },
        "content_hash": CANDLE_CONTENT_HASH,
    })
    source_event["envelope"]["event_id"] = expected_event_id(source_event)

    admission = _evidence_case(evidence_cases, "SourceAdmissionAssessment.valid")
    admission.update({
        "assessment_id": "admission-test",
        "observation_refs": [copy.deepcopy(observation_ref)],
        "source_revision_ref": {"record_type": "SOURCE_CANDLE_REVISION", "record_id": "revision-test"},
        "source_feed_id": FEED_ID,
        "source_lineage_id": SOURCE_LINEAGE_ID,
        "instrument_id": INSTRUMENT_ID,
        "timeframe": TIMEFRAME,
        "bar_key": copy.deepcopy(observation["bar_key"]),
        "calendar_artifact_ref": copy.deepcopy(calendar_ref),
        "instrument_specification_artifact_ref": copy.deepcopy(instrument_spec_ref),
        "source_admission_policy_ref": copy.deepcopy(admission_policy_ref),
        "source_capability_profile_ref": copy.deepcopy(profile_ref),
        "availability_basis": "OBSERVED_RECEIPT",
        "availability_time": RECEIPT_TIME,
        "receipt_evidence_ref": copy.deepcopy(observation_ref),
        "market_bar_closure_outcome": "CLOSED",
        "source_finality_class": "PROVIDER_EXPLICIT_FINALITY",
        "finality_outcome": "FINALITY_ESTABLISHED",
        "synchronization_assessment_ref": {
            "record_type": "SOURCE_SYNCHRONIZATION_ASSESSMENT",
            "record_id": "sync-test",
        },
        "evaluation_cutoff": CUTOFF,
        "assessment_time": CUTOFF,
        "decision": "ADMITTED",
        "reason_codes": [],
        "recorded_at": RECORDED_AT,
    })
    admission = _seal("SOURCE_ADMISSION_ASSESSMENT", admission)
    admission_ref = _evidence_ref("SOURCE_ADMISSION_ASSESSMENT", "admission-test", admission, "admission_hash_recipe_version")

    source_index = _evidence_case(evidence_cases, "SourceRevisionIndex.valid")
    entry = source_index["entries"][0]
    entry.update({
        "candle_revision_id": "revision-test",
        "source_lineage_id": SOURCE_LINEAGE_ID,
        "source_feed_id": FEED_ID,
        "instrument_id": INSTRUMENT_ID,
        "timeframe": TIMEFRAME,
        "bar_open_time": BAR_OPEN,
        "bar_close_time": BAR_CLOSE,
        "content_hash": CANDLE_CONTENT_HASH,
        "source_revision_identity": {
            "identity_type": "PROVIDER_ISSUED",
            "identity_value": "provider-rev-1",
        },
        "calendar_artifact_ref": copy.deepcopy(calendar_ref),
        "instrument_specification_artifact_ref": copy.deepcopy(instrument_spec_ref),
        "availability_basis": "OBSERVED_RECEIPT",
        "availability_time": RECEIPT_TIME,
        "source_admission_ref": copy.deepcopy(admission_ref),
        "selection_disposition": "SELECTED",
    })
    source_index.update({
        "dataset_lineage_id": LINEAGE_ID,
        "source_feed_id": FEED_ID,
        "revision_entry_count": 1,
        "recorded_at": RECORDED_AT,
    })
    source_index = _seal("SOURCE_REVISION_INDEX", source_index)
    index_ref = {
        "index_id": source_index["index_id"],
        "index_version": source_index["index_version"],
        "hash_recipe_version": source_index["index_hash_recipe_version"],
        "content_hash": source_index["content_hash"],
    }

    ledger = _evidence_case(evidence_cases, "CoverageLedger.valid")
    ledger_scope = copy.deepcopy(ledger["coverage_scope"])
    ledger_scope.update({
        "source_feed_id": FEED_ID,
        "instrument_id": INSTRUMENT_ID,
        "timeframe": TIMEFRAME,
        "market_time_start": BAR_OPEN,
        "market_time_end": BAR_CLOSE,
        "calendar_artifact_refs": [copy.deepcopy(calendar_ref)],
        "instrument_specification_artifact_refs": [copy.deepcopy(instrument_spec_ref)],
    })
    ledger["coverage_scope"] = ledger_scope
    ledger["expected_slots"] = [{
        "expected_slot_id": "slot-test",
        "bar_open_time": BAR_OPEN,
        "bar_close_time": BAR_CLOSE,
        "disposition": "ADMITTED_REVISION",
        "candle_revision_id": "revision-test",
        "reason_codes": [],
    }]
    ledger["expected_slot_generator_version"] = "slotgen-1.0.0"
    ledger["accounting_status"] = "COMPLETE"
    ledger["source_data_status"] = "COMPLETE"
    ledger["coverage_counts"] = {
        "expected_slot_count": 1,
        "admitted_revision_count": 1,
        "missing_count": 0,
        "unavailable_count": 0,
        "quarantined_count": 0,
        "unresolved_count": 0,
        "scheduled_closure_count": 0,
        "exceptional_closure_count": 0,
        "unresolved_non_trading_interval_count": 0,
    }
    ledger["coverage_scope"]["coverage_counts"] = copy.deepcopy(ledger["coverage_counts"])
    ledger["recorded_at"] = RECORDED_AT
    ledger = _seal("COVERAGE_LEDGER", ledger)
    ledger_ref = {
        "ledger_id": ledger["ledger_id"],
        "ledger_version": ledger["ledger_version"],
        "hash_recipe_version": ledger["ledger_hash_recipe_version"],
        "content_hash": ledger["content_hash"],
    }

    sync = _evidence_case(evidence_cases, "SourceSynchronizationAssessment.valid")
    sync.update({
        "assessment_id": "sync-test",
        "source_feed_id": FEED_ID,
        "source_capability_profile_ref": copy.deepcopy(profile_ref),
        "source_adapter_id": "adapter-test",
        "source_adapter_version": "1.0.0",
        "instrument_id": INSTRUMENT_ID,
        "provider_symbol": "TEST",
        "timeframe": TIMEFRAME,
        "requested_range": {
            "market_time_start": BAR_OPEN,
            "market_time_end": BAR_CLOSE,
            "interval_convention": "[start,end)",
        },
        "acquisition_attempt_refs": ["attempt-1"],
        "calendar_artifact_ref": copy.deepcopy(calendar_ref),
        "source_revision_snapshot_ref": copy.deepcopy(index_ref),
        "returned_bounds": {
            "first_returned_bar_key": BAR_OPEN,
            "last_returned_bar_key": BAR_OPEN,
        },
        "expected_count": 1,
        "returned_count": 1,
        "missing_ranges": [],
        "readiness_outcome": "READY_FOR_SCOPE",
        "reason_codes": [],
        "assessment_time": CUTOFF,
        "recorded_at": RECORDED_AT,
    })
    sync = _seal("SOURCE_SYNCHRONIZATION_ASSESSMENT", sync)
    sync_ref = _evidence_ref("SOURCE_SYNCHRONIZATION_ASSESSMENT", "sync-test", sync, "synchronization_hash_recipe_version")

    manifest = _evidence_case(evidence_cases, "DatasetManifest.valid")
    scope = manifest["coverage_scopes"][0]
    scope.update({
        "source_feed_id": FEED_ID,
        "instrument_id": INSTRUMENT_ID,
        "timeframe": TIMEFRAME,
        "market_time_start": BAR_OPEN,
        "market_time_end": BAR_CLOSE,
        "interval_convention": "[start,end)",
        "calendar_artifact_refs": [copy.deepcopy(calendar_ref)],
        "instrument_specification_artifact_refs": [copy.deepcopy(instrument_spec_ref)],
        "expected_slot_generator_version": "slotgen-1.0.0",
        "coverage_ledger_ref": copy.deepcopy(ledger_ref),
        "coverage_counts": copy.deepcopy(ledger["coverage_counts"]),
    })
    manifest.update({
        "dataset_lineage_id": LINEAGE_ID,
        "lineage_mode": "AS_KNOWN_AT_TIME",
        "source_feed_id": FEED_ID,
        "source_adapter_id": "adapter-test",
        "source_adapter_version": "1.0.0",
        "evaluation_cutoff": CUTOFF,
        "availability_basis_policy_ref": copy.deepcopy(availability_policy_ref),
        "calendar_artifact_refs": [copy.deepcopy(calendar_ref)],
        "instrument_specification_artifact_refs": [copy.deepcopy(instrument_spec_ref)],
        "source_revision_selection_policy_ref": copy.deepcopy(revision_policy_ref),
        "source_revision_index_ref": copy.deepcopy(index_ref),
        "coverage_ledger_ref": copy.deepcopy(ledger_ref),
        "synchronization_evidence_refs": [copy.deepcopy(sync_ref)],
        "recorded_at": RECORDED_AT,
    })
    manifest = _seal("DATASET_MANIFEST", manifest)
    manifest_ref = {
        "manifest_id": manifest["manifest_id"],
        "manifest_version": manifest["manifest_version"],
        "content_hash": manifest["content_hash"],
    }

    contract_text = "# RP-01 Test Contract\n\nImmutable smoke-test contract artifact.\n"
    contract = {
        "contract_id": "RP01",
        "contract_version": "1.0.0",
        "content_format": "MARKDOWN",
        "content_utf8": contract_text,
        "content_hash": hashlib.sha256(contract_text.encode("utf-8")).hexdigest(),
    }
    contract_ref = {
        "contract_id": contract["contract_id"],
        "contract_version": contract["contract_version"],
        "content_hash": contract["content_hash"],
    }

    source_event_arrays = {
        "domain_events": [source_event],
        "cisd_events": [],
        "sweep_events": [],
        "displacement_evidence": [],
        "fvg_events": [],
        "htf_bias_snapshots": [],
    }
    source_event_projection = {
        "hash_recipe_version": "1.0.0",
        "record_type": "SOURCE_EVENT_BUNDLE",
        "bundle": {
            "bundle_id": BUNDLE_ID,
            "bundle_version": BUNDLE_VERSION,
            **source_event_arrays,
        },
    }
    source_bundle_ref = {
        "bundle_id": BUNDLE_ID,
        "bundle_version": BUNDLE_VERSION,
        "content_hash": hashlib.sha256(canonical_projection_bytes(source_event_projection)).hexdigest(),
    }

    request = _evidence_case(evidence_cases, "ValidationContextRequest.valid")
    requested_scope = {
        key: scope[key]
        for key in (
            "source_feed_id", "instrument_id", "timeframe",
            "market_time_start", "market_time_end", "interval_convention",
        )
    }
    request.update({
        "context_request_id": "ctx-req-test",
        "dataset_lineage_id": LINEAGE_ID,
        "dataset_manifest_ref": copy.deepcopy(manifest_ref),
        "replay_mode": "AS_KNOWN_AT_TIME",
        "evaluation_cutoff": CUTOFF,
        "requested_scopes": [copy.deepcopy(requested_scope)],
        "required_policy_refs": [
            copy.deepcopy(revision_policy_ref),
            copy.deepcopy(admission_policy_ref),
        ],
        "required_contract_refs": [copy.deepcopy(contract_ref)],
        "source_event_bundle_refs": [copy.deepcopy(source_bundle_ref)],
        "requested_market_time_interval": {
            "market_time_start": BAR_OPEN,
            "market_time_end": BAR_CLOSE,
            "interval_convention": "[start,end)",
        },
        "resolver_version": RESOLVER_VERSION,
        "recorded_at": RECORDED_AT,
    })
    request = _seal("VALIDATION_CONTEXT_REQUEST", request)

    components = [
        _component("dataset-manifest", manifest_ref),
        _component("calendar", calendar_ref),
        _component("instrument-specification", instrument_spec_ref),
        _component("policy-availability", availability_policy_ref),
        _component("policy-revision-selection", revision_policy_ref),
        _component("policy-source-admission", admission_policy_ref),
        _component("source-revision-index", index_ref),
        _component("coverage-ledger", ledger_ref),
        _component("source-admission", admission_ref),
        _component("source-synchronization", sync_ref),
        _component("source-capability-profile", profile_ref),
        _component("source-observation", observation_ref),
        _component("source-candle-revision", {
            "record_type": "SOURCE_CANDLE_REVISION",
            "record_id": "revision-test",
        }),
        _component("rp01-contract", contract_ref),
    ]

    context = _evidence_case(evidence_cases, "ValidationContext.valid")
    context.update({
        "context_id": "context-test",
        "context_request_id": request["context_request_id"],
        "resolver_version": RESOLVER_VERSION,
        "dataset_manifest_ref": copy.deepcopy(manifest_ref),
        "dataset_lineage_id": LINEAGE_ID,
        "lineage_mode": "AS_KNOWN_AT_TIME",
        "replay_mode": "AS_KNOWN_AT_TIME",
        "evaluation_cutoff": CUTOFF,
        "requested_scopes": [copy.deepcopy(requested_scope)],
        "resolved_registry_artifact_refs": [
            copy.deepcopy(calendar_ref),
            copy.deepcopy(instrument_spec_ref),
        ],
        "resolved_policy_refs": [
            copy.deepcopy(availability_policy_ref),
            copy.deepcopy(revision_policy_ref),
            copy.deepcopy(admission_policy_ref),
        ],
        "source_revision_index_ref": copy.deepcopy(index_ref),
        "coverage_ledger_refs": [copy.deepcopy(ledger_ref)],
        "source_admission_evidence_refs": [copy.deepcopy(admission_ref)],
        "source_synchronization_evidence_refs": [copy.deepcopy(sync_ref)],
        "rp06_evidence_refs": [],
        "component_resolutions": components,
        "context_status": "VALIDATION_CONTEXT_READY",
        "recorded_at": RECORDED_AT,
    })
    context = _seal("VALIDATION_CONTEXT", context)

    bundle = {
        "bundle_id": BUNDLE_ID,
        "bundle_version": BUNDLE_VERSION,
        "generated_at": RECORDED_AT,
        "registry_artifacts": [
            calendar, instrument_spec, availability_policy, revision_policy, admission_policy,
        ],
        "dataset_manifests": [manifest],
        "source_revision_indexes": [source_index],
        "coverage_ledgers": [ledger],
        "source_observations": [observation],
        "source_capability_profiles": [profile],
        "source_admission_assessments": [admission],
        "source_synchronization_assessments": [sync],
        "validation_context_requests": [request],
        "validation_contexts": [context],
        "domain_events": [source_event],
        "model_qualifications": [],
        "cisd_events": [],
        "sweep_events": [],
        "displacement_evidence": [],
        "fvg_events": [],
        "htf_bias_snapshots": [],
        "contract_artifacts": [contract],
    }
    return bundle


def build_model_qualified_bundle(model_id: str) -> dict[str, Any]:
    if model_id not in {"A", "B"}:
        raise ValueError("The positive smoke builder currently supports Model A and Model B only.")
    bundle = build_bundle()
    evidence_cases = _load_json(HERE / "evidence_schema_smoke_cases.json")["cases"]
    event_cases = _load_json(HERE / "schema_smoke_cases.json")

    availability_policy = next(item for item in bundle["registry_artifacts"] if item["artifact_id"] == "availability-test")
    model_policy = copy.deepcopy(availability_policy)
    model_policy["artifact_id"] = "model-qualification-test"
    model_policy["artifact_body"].update({
        "policy_id": "model-qualification-test",
        "policy_family": "MODEL_QUALIFICATION",
        "policy_body_schema_id": "qf-model-qualification",
        "policy_body": {"qualification_mode": "EXACT_EVIDENCE_GATES"},
    })
    model_policy = _seal("REGISTRY_ARTIFACT", model_policy)
    model_policy_ref = _policy_ref(model_policy)
    bundle["registry_artifacts"].append(model_policy)

    request = bundle["validation_context_requests"][0]
    request["required_policy_refs"].append(copy.deepcopy(model_policy_ref))
    context = bundle["validation_contexts"][0]
    context["resolved_policy_refs"].append(copy.deepcopy(model_policy_ref))
    context["component_resolutions"].append(_component("policy-model-qualification", model_policy_ref))

    cisd = _event_case(event_cases, "CISDEvent.valid")
    cisd.update({
        "event_id": "cisd-001", "symbol": "TEST", "timeframe": TIMEFRAME, "direction": "BULLISH",
        "availability_time": "2026-11-22T08:00:00Z", "confirmation_time": BAR_OPEN,
        "dataset_lineage_id": LINEAGE_ID, "instrument_id": INSTRUMENT_ID,
    })
    bundle["cisd_events"] = [cisd]

    evidence_ids = {"cisd_event_id": "cisd-001"}
    if model_id == "B":
        sweep = _event_case(event_cases, "SweepEvent.valid")
        sweep.update({
            "sweep_id": "sweep-001", "symbol": "TEST", "timeframe": TIMEFRAME,
            "direction": "BULLISH_REVERSAL", "penetration_time": "2026-11-20T00:01:00Z",
            "reclaim_time": "2026-11-20T00:04:00Z", "availability_time": "2026-11-22T08:05:00Z",
            "dataset_lineage_id": LINEAGE_ID, "instrument_id": INSTRUMENT_ID,
        })
        bundle["sweep_events"] = [sweep]
        evidence_ids["sweep_event_id"] = "sweep-001"

    source_event_arrays = {
        name: bundle[name] for name in (
            "domain_events", "cisd_events", "sweep_events", "displacement_evidence", "fvg_events", "htf_bias_snapshots"
        )
    }
    source_event_projection = {
        "hash_recipe_version": "1.0.0",
        "record_type": "SOURCE_EVENT_BUNDLE",
        "bundle": {
            "bundle_id": bundle["bundle_id"],
            "bundle_version": bundle["bundle_version"],
            **source_event_arrays,
        },
    }
    source_bundle_ref = {
        "bundle_id": bundle["bundle_id"],
        "bundle_version": bundle["bundle_version"],
        "content_hash": hashlib.sha256(canonical_projection_bytes(source_event_projection)).hexdigest(),
    }
    request["source_event_bundle_refs"] = [source_bundle_ref]
    request = _seal("VALIDATION_CONTEXT_REQUEST", request)
    bundle["validation_context_requests"][0] = request

    context = _seal("VALIDATION_CONTEXT", context)
    bundle["validation_contexts"][0] = context
    context_ref = {
        "context_id": context["context_id"],
        "hash_recipe_version": context["context_hash_recipe_version"],
        "content_hash": context["content_hash"],
    }
    manifest = bundle["dataset_manifests"][0]
    manifest_ref = {
        "manifest_id": manifest["manifest_id"],
        "manifest_version": manifest["manifest_version"],
        "content_hash": manifest["content_hash"],
    }
    qualification_case = "ModelQualification.v1.a.valid" if model_id == "A" else "ModelQualification.v1.b.valid"
    qualification = _event_case(event_cases, qualification_case)
    qualification.update({
        "qualification_id": f"qualification-{model_id.lower()}-test",
        "parent_setup_id": "setup-test",
        "model_id": model_id,
        "direction": "BULLISH",
        "evaluation_time": "2026-11-22T09:00:00Z",
        "availability_time": "2026-11-22T09:00:01Z",
        "decision": "QUALIFIED",
        "reason_codes": [],
        "configuration_hash": "sha256:" + ("b" * 64),
        "evaluation_cutoff": CUTOFF,
        "qualification_policy_ref": copy.deepcopy(model_policy_ref),
        "dataset_manifest_ref": copy.deepcopy(manifest_ref),
        "dataset_lineage_id": LINEAGE_ID,
        "replay_mode": "AS_KNOWN_AT_TIME",
        "validation_context_ref": context_ref,
        **evidence_ids,
    })
    qualification = _seal("MODEL_QUALIFICATION", qualification)
    bundle["model_qualifications"] = [qualification]
    return bundle


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the positive Phase 5B-4 Context resolver smoke bundle.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", choices=("context", "A", "B"), default="context")
    args = parser.parse_args()
    bundle = build_bundle() if args.model == "context" else build_model_qualified_bundle(args.model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(bundle, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"READY_SMOKE_BUNDLE_WRITTEN: {args.output}")
    print(f"bundle_id: {bundle['bundle_id']}")
    print(f"source_event_count: {len(bundle['domain_events'])}")
    print(f"contract_artifact_count: {len(bundle['contract_artifacts'])}")
    print(f"model_qualification_count: {len(bundle['model_qualifications'])}")
    if bundle["model_qualifications"]:
        print(f"model_id: {bundle['model_qualifications'][0]['model_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
