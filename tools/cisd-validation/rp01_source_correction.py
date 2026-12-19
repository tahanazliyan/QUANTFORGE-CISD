"""RP-01 SourceCorrection endpoint specialist validator.

Resolves immutable endpoints in the exact parent/output Source Revision Indexes.
Provenance authenticity and RP-06 dependency closure remain outside this module.
"""
from __future__ import annotations
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Mapping
from evidence_hash_contract import EvidenceHashError, verify_record_content_hash

VALIDATOR_VERSION = "0.1.0"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

@dataclass(frozen=True, order=True)
class Finding:
    code: str
    path: str
    severity: str
    message: str

@dataclass(frozen=True)
class SourceCorrectionEvaluation:
    status: str
    correction_record_id: str
    findings: tuple[Finding, ...]
    validator_version: str = VALIDATOR_VERSION

def _add(findings: list[Finding], code: str, path: str, message: str) -> None:
    findings.append(Finding(code, path, "BLOCKER", message))

def _utc(value: Any, path: str, findings: list[Finding]) -> datetime | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        _add(findings, "SOURCE_CORRECTION_TIMESTAMP_INVALID", path, "Timestamp must be canonical ISO-8601 UTC ending in Z.")
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        _add(findings, "SOURCE_CORRECTION_TIMESTAMP_INVALID", path, "Timestamp is not valid ISO-8601 UTC.")
        return None
    if parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        _add(findings, "SOURCE_CORRECTION_TIMESTAMP_INVALID", path, "Timestamp offset must be UTC.")
        return None
    return parsed

def _verify_hash(kind: str, record: Any, path: str, findings: list[Finding]) -> None:
    if not isinstance(record, Mapping):
        _add(findings, "SOURCE_CORRECTION_RECORD_UNRESOLVED", path, f"Exact {kind} record is required.")
        return
    try:
        valid, _, _ = verify_record_content_hash(kind, dict(record))
    except (EvidenceHashError, TypeError, ValueError) as exc:
        _add(findings, "SOURCE_CORRECTION_RECORD_HASH_INVALID", path, f"{kind} hash verification failed: {exc}")
        return
    if not valid:
        _add(findings, "SOURCE_CORRECTION_RECORD_HASH_MISMATCH", path, f"{kind} content_hash differs from the frozen recipe result.")

def _validate_index_binding(manifest: Mapping[str, Any], index: Mapping[str, Any], role: str,
                             findings: list[Finding]) -> None:
    prefix = role.lower()
    ref = manifest.get("source_revision_index_ref")
    if not isinstance(ref, Mapping):
        _add(findings, "SOURCE_CORRECTION_INDEX_REFERENCE_MISSING",
             f"{prefix}_manifest.source_revision_index_ref", "Manifest must pin its exact Source Revision Index.")
    else:
        expected = {"index_id": index.get("index_id"), "index_version": index.get("index_version"),
                    "hash_recipe_version": index.get("index_hash_recipe_version"),
                    "content_hash": index.get("content_hash")}
        if any(ref.get(k) != v for k, v in expected.items()):
            _add(findings, "SOURCE_CORRECTION_INDEX_REFERENCE_MISMATCH",
                 f"{prefix}_manifest.source_revision_index_ref", "Manifest reference does not identify the supplied exact index.")
    if index.get("index_hash_recipe_version") != "1.0.0":
        _add(findings, "SOURCE_CORRECTION_INDEX_RECIPE_UNSUPPORTED",
             f"{prefix}_index.index_hash_recipe_version", "Only frozen Source Revision Index recipe 1.0.0 is supported.")
    if index.get("dataset_lineage_id") != manifest.get("dataset_lineage_id"):
        _add(findings, "SOURCE_CORRECTION_INDEX_LINEAGE_MISMATCH",
             f"{prefix}_index.dataset_lineage_id", "Index dataset lineage differs from its manifest.")
    if index.get("source_feed_id") != manifest.get("source_feed_id"):
        _add(findings, "SOURCE_CORRECTION_INDEX_FEED_MISMATCH",
             f"{prefix}_index.source_feed_id", "Index source feed differs from its manifest.")
    entries = index.get("entries")
    if not isinstance(entries, list):
        _add(findings, "SOURCE_CORRECTION_INDEX_ENTRIES_INVALID", f"{prefix}_index.entries", "Index entries must be an array.")
        return
    if index.get("revision_entry_count") != len(entries):
        _add(findings, "SOURCE_CORRECTION_INDEX_COUNT_MISMATCH",
             f"{prefix}_index.revision_entry_count", "revision_entry_count differs from actual entries length.")
    ids = [e.get("candle_revision_id") for e in entries if isinstance(e, Mapping)]
    if len(ids) != len(set(ids)):
        _add(findings, "SOURCE_CORRECTION_INDEX_REVISION_ID_DUPLICATE",
             f"{prefix}_index.entries", "Index contains duplicate candle_revision_id values.")

def _resolve(index: Mapping[str, Any], revision_id: Any, role: str,
             findings: list[Finding]) -> Mapping[str, Any] | None:
    entries = index.get("entries")
    if not isinstance(entries, list):
        return None
    matches = [e for e in entries if isinstance(e, Mapping) and e.get("candle_revision_id") == revision_id]
    if not matches:
        _add(findings, "SOURCE_CORRECTION_REVISION_NOT_FOUND", f"{role}_revision_id",
             f"{role.capitalize()} revision does not resolve in its required index.")
        return None
    if len(matches) != 1:
        _add(findings, "SOURCE_CORRECTION_REVISION_AMBIGUOUS", f"{role}_revision_id",
             f"{role.capitalize()} revision ID resolves more than once.")
        return None
    return matches[0]

def _validate_revision_availability(entry: Mapping[str, Any], role: str,
                                    manifest: Mapping[str, Any], findings: list[Finding]) -> None:
    basis, prefix = entry.get("availability_basis"), f"{role}_revision"
    if basis == "UNKNOWN":
        _add(findings, "SOURCE_CORRECTION_ENDPOINT_AVAILABILITY_UNKNOWN",
             f"{prefix}.availability_basis", "UNKNOWN availability cannot qualify a point-in-time manifest endpoint.")
        return
    if basis not in ("OBSERVED_RECEIPT", "SIMULATED_BAR_CLOSE"):
        _add(findings, "SOURCE_CORRECTION_ENDPOINT_AVAILABILITY_INVALID",
             f"{prefix}.availability_basis", "Unsupported revision availability basis.")
        return
    available = _utc(entry.get("availability_time"), f"{prefix}.availability_time", findings)
    cutoff = _utc(manifest.get("evaluation_cutoff"), f"{role}_manifest.evaluation_cutoff", findings)
    if available is not None and cutoff is not None and available > cutoff:
        _add(findings, "SOURCE_CORRECTION_ENDPOINT_AFTER_CUTOFF",
             f"{prefix}.availability_time", "Revision availability is later than its manifest cutoff.")
    if basis == "SIMULATED_BAR_CLOSE":
        policy = manifest.get("availability_basis_policy_ref")
        if not isinstance(policy, Mapping) or policy.get("policy_family") != "AVAILABILITY_ASSUMPTION":
            _add(findings, "SOURCE_CORRECTION_AVAILABILITY_POLICY_UNRESOLVED",
                 f"{role}_manifest.availability_basis_policy_ref",
                 "SIMULATED_BAR_CLOSE requires the manifest's versioned availability-assumption policy reference.")

def _validate_endpoint(entry: Mapping[str, Any], role: str, payload: Mapping[str, Any],
                       source_lineage_id: Any, manifest: Mapping[str, Any], expected_hash: Any,
                       findings: list[Finding]) -> None:
    prefix = f"{role}_revision"
    instrument = payload.get("instrument")
    instrument_id = instrument.get("instrument_id") if isinstance(instrument, Mapping) else None
    expected = {"source_lineage_id": source_lineage_id, "source_feed_id": payload.get("source_feed_id"),
                "instrument_id": instrument_id, "timeframe": payload.get("timeframe"),
                "bar_open_time": payload.get("bar_open_time")}
    for field, value in expected.items():
        if not isinstance(value, str) or not value or entry.get(field) != value:
            _add(findings, "SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", f"{prefix}.{field}",
                 f"{role.capitalize()} endpoint differs from the correction logical key/source lineage.")
    actual_hash = entry.get("content_hash")
    if not isinstance(actual_hash, str) or not _SHA256.fullmatch(actual_hash):
        _add(findings, "SOURCE_CORRECTION_ENDPOINT_HASH_INVALID", f"{prefix}.content_hash",
             "Endpoint content_hash must be lowercase SHA-256.")
    elif actual_hash != expected_hash:
        _add(findings, "SOURCE_CORRECTION_ENDPOINT_HASH_MISMATCH", f"{prefix}.content_hash",
             f"{role.capitalize()} endpoint hash differs from its correction payload hash.")
    _validate_revision_availability(entry, role, manifest, findings)

def validate_source_correction(correction_event: Mapping[str, Any] | None,
                               parent_manifest: Mapping[str, Any] | None,
                               parent_revision_index: Mapping[str, Any] | None,
                               corrected_manifest: Mapping[str, Any] | None,
                               corrected_revision_index: Mapping[str, Any] | None) -> SourceCorrectionEvaluation:
    """Validate exact SourceCorrection endpoint identity and lineage bindings."""
    findings: list[Finding] = []
    event = correction_event if isinstance(correction_event, Mapping) else {}
    envelope = event.get("envelope") if isinstance(event.get("envelope"), Mapping) else {}
    payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
    correction_id = payload.get("correction_record_id")
    correction_id = correction_id if isinstance(correction_id, str) else ""
    if envelope.get("event_type") != "SOURCE_CORRECTION":
        _add(findings, "SOURCE_CORRECTION_EVENT_TYPE_INVALID", "correction_event.envelope.event_type", "Expected SOURCE_CORRECTION.")
    source_lineage_id = envelope.get("source_lineage_id")
    if not isinstance(source_lineage_id, str) or not source_lineage_id:
        _add(findings, "SOURCE_CORRECTION_SOURCE_LINEAGE_MISSING",
             "correction_event.envelope.source_lineage_id", "Correction event must carry an exact source_lineage_id.")

    required_records = (
        ("parent_manifest", parent_manifest, "SOURCE_CORRECTION_PARENT_MANIFEST_UNRESOLVED"),
        ("parent_revision_index", parent_revision_index, "SOURCE_CORRECTION_PARENT_INDEX_UNRESOLVED"),
        ("corrected_manifest", corrected_manifest, "SOURCE_CORRECTION_OUTPUT_MANIFEST_UNRESOLVED"),
        ("corrected_revision_index", corrected_revision_index, "SOURCE_CORRECTION_OUTPUT_INDEX_UNRESOLVED"))
    resolved: dict[str, Mapping[str, Any]] = {}
    for name, value, code in required_records:
        if not isinstance(value, Mapping):
            _add(findings, code, name, f"Exact {name.replace('_', ' ')} is required.")
            resolved[name] = {}
        else:
            resolved[name] = value
    parent, parent_index = resolved["parent_manifest"], resolved["parent_revision_index"]
    output, output_index = resolved["corrected_manifest"], resolved["corrected_revision_index"]

    _verify_hash("DATASET_MANIFEST", parent, "parent_manifest", findings)
    _verify_hash("DATASET_MANIFEST", output, "corrected_manifest", findings)
    _verify_hash("SOURCE_REVISION_INDEX", parent_index, "parent_revision_index", findings)
    _verify_hash("SOURCE_REVISION_INDEX", output_index, "corrected_revision_index", findings)
    _validate_index_binding(parent, parent_index, "PARENT", findings)
    _validate_index_binding(output, output_index, "CORRECTED", findings)

    if output.get("lineage_mode") != "CORRECTED_DATASET":
        _add(findings, "SOURCE_CORRECTION_OUTPUT_MODE_INVALID", "corrected_manifest.lineage_mode",
             "Output manifest must declare CORRECTED_DATASET.")
    parent_ref = output.get("parent_manifest_ref")
    expected_parent = {"manifest_id": parent.get("manifest_id"), "manifest_version": parent.get("manifest_version"),
                       "content_hash": parent.get("content_hash")}
    if not isinstance(parent_ref, Mapping) or any(parent_ref.get(k) != v for k, v in expected_parent.items()):
        _add(findings, "SOURCE_CORRECTION_PARENT_MANIFEST_REFERENCE_MISMATCH",
             "corrected_manifest.parent_manifest_ref", "Corrected manifest does not pin the exact supplied parent manifest.")
    if output.get("parent_dataset_lineage_id") != parent.get("dataset_lineage_id"):
        _add(findings, "SOURCE_CORRECTION_PARENT_LINEAGE_MISMATCH",
             "corrected_manifest.parent_dataset_lineage_id", "Corrected manifest parent lineage differs from supplied parent.")
    if output.get("dataset_lineage_id") == parent.get("dataset_lineage_id"):
        _add(findings, "SOURCE_CORRECTION_OUTPUT_LINEAGE_NOT_DISTINCT",
             "corrected_manifest.dataset_lineage_id", "Corrected dataset must have a distinct output lineage.")
    if parent.get("source_feed_id") != output.get("source_feed_id"):
        _add(findings, "SOURCE_CORRECTION_MANIFEST_FEED_MISMATCH",
             "corrected_manifest.source_feed_id", "Parent and corrected manifests must preserve the same source feed.")

    required = ("correction_record_id", "source_feed_id", "instrument", "timeframe", "bar_open_time",
                "original_revision_id", "corrected_revision_id", "original_content_hash",
                "corrected_content_hash", "correction_reason", "correction_provenance")
    for field in required:
        if field not in payload:
            _add(findings, "SOURCE_CORRECTION_PAYLOAD_FIELD_MISSING",
                 f"correction_event.payload.{field}", f"Required field {field} is missing.")
    original_id, corrected_id = payload.get("original_revision_id"), payload.get("corrected_revision_id")
    if original_id == corrected_id:
        _add(findings, "SOURCE_CORRECTION_REVISION_IDS_NOT_DISTINCT",
             "correction_event.payload.corrected_revision_id", "Original and corrected revision IDs must differ.")
    old_hash, new_hash = payload.get("original_content_hash"), payload.get("corrected_content_hash")
    for field, value in (("original_content_hash", old_hash), ("corrected_content_hash", new_hash)):
        if not isinstance(value, str) or not _SHA256.fullmatch(value):
            _add(findings, "SOURCE_CORRECTION_PAYLOAD_HASH_INVALID",
                 f"correction_event.payload.{field}", "Correction endpoint hash must be lowercase SHA-256.")
    if old_hash == new_hash:
        _add(findings, "SOURCE_CORRECTION_HASHES_NOT_DISTINCT",
             "correction_event.payload.corrected_content_hash", "Material correction endpoint hashes must differ.")
    provenance = payload.get("correction_provenance")
    if not isinstance(provenance, Mapping) or provenance.get("source_feed_id") != payload.get("source_feed_id"):
        _add(findings, "SOURCE_CORRECTION_PROVENANCE_FEED_MISMATCH",
             "correction_event.payload.correction_provenance.source_feed_id",
             "Correction provenance source_feed_id must match payload feed.")
    for role, manifest in (("parent_manifest", parent), ("corrected_manifest", output)):
        if payload.get("source_feed_id") != manifest.get("source_feed_id"):
            _add(findings, "SOURCE_CORRECTION_FEED_MISMATCH", f"{role}.source_feed_id",
                 "Correction payload feed differs from its manifest.")

    original = _resolve(parent_index, original_id, "original", findings)
    corrected = _resolve(output_index, corrected_id, "corrected", findings)
    if original is not None:
        _validate_endpoint(original, "original", payload, source_lineage_id, parent, old_hash, findings)
    if corrected is not None:
        _validate_endpoint(corrected, "corrected", payload, source_lineage_id, output, new_hash, findings)

    basis = envelope.get("availability_basis")
    if basis == "UNKNOWN":
        _add(findings, "SOURCE_CORRECTION_AVAILABILITY_UNKNOWN", "correction_event.envelope.availability_basis",
             "UNKNOWN correction availability cannot qualify a corrected dataset.")
    elif basis not in ("OBSERVED_RECEIPT", "SIMULATED_BAR_CLOSE"):
        _add(findings, "SOURCE_CORRECTION_AVAILABILITY_INVALID", "correction_event.envelope.availability_basis",
             "Unsupported correction availability basis.")
    else:
        available = _utc(envelope.get("availability_time"), "correction_event.envelope.availability_time", findings)
        cutoff = _utc(output.get("evaluation_cutoff"), "corrected_manifest.evaluation_cutoff", findings)
        if available is not None and cutoff is not None and available > cutoff:
            _add(findings, "SOURCE_CORRECTION_AFTER_CUTOFF", "correction_event.envelope.availability_time",
                 "Correction became available after corrected manifest cutoff.")
        if basis == "OBSERVED_RECEIPT":
            receipt = _utc(payload.get("correction_source_received_time"),
                           "correction_event.payload.correction_source_received_time", findings)
            if available is not None and receipt is not None and available < receipt:
                _add(findings, "SOURCE_CORRECTION_AVAILABILITY_PRECEDES_RECEIPT",
                     "correction_event.envelope.availability_time", "Correction availability cannot precede observed source receipt.")
        if basis == "SIMULATED_BAR_CLOSE":
            policy = envelope.get("availability_assumption_ref")
            if not isinstance(policy, Mapping) or policy.get("policy_family") != "AVAILABILITY_ASSUMPTION":
                _add(findings, "SOURCE_CORRECTION_AVAILABILITY_POLICY_UNRESOLVED",
                     "correction_event.envelope.availability_assumption_ref",
                     "SIMULATED_BAR_CLOSE requires a versioned AVAILABILITY_ASSUMPTION reference.")

    ordered = tuple(sorted(set(findings)))
    return SourceCorrectionEvaluation("BLOCKED" if ordered else "PASSED", correction_id, ordered)

def evaluation_to_dict(result: SourceCorrectionEvaluation) -> dict[str, Any]:
    return {"status": result.status, "validator_version": result.validator_version,
            "correction_record_id": result.correction_record_id,
            "findings": [asdict(item) for item in result.findings]}
