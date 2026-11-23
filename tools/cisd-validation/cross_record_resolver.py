"""RP-07 Phase 5B-4 deterministic cross-record resolver (read-only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ImportError:
    print("CROSS_RECORD_VALIDATION_BLOCKED: jsonschema dependency missing")
    raise SystemExit(2)

from evidence_hash_contract import EvidenceHashError, canonical_projection_bytes, verify_record_content_hash
from identity_contract import IdentityError, strict_json_loads, validate_identity_events
from validate_semantics import SemanticValidator

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json"
EVENT_SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json"
DEFAULT_BUNDLE = Path(__file__).resolve().parent / "cross_record_blocked_smoke_bundle.json"
RESOLVER_ID = "QUANTFORGE_CISD_RP07_PHASE_5B4"
RESOLVER_VERSION = "0.1.0"

COLLECTIONS = {
    "registry_artifacts": ("REGISTRY_ARTIFACT", "artifact_id"),
    "dataset_manifests": ("DATASET_MANIFEST", "manifest_id"),
    "source_revision_indexes": ("SOURCE_REVISION_INDEX", "index_id"),
    "coverage_ledgers": ("COVERAGE_LEDGER", "ledger_id"),
    "source_observations": ("SOURCE_OBSERVATION", "observation_id"),
    "source_capability_profiles": ("SOURCE_CAPABILITY_PROFILE", "profile_id"),
    "source_admission_assessments": ("SOURCE_ADMISSION_ASSESSMENT", "assessment_id"),
    "source_synchronization_assessments": ("SOURCE_SYNCHRONIZATION_ASSESSMENT", "assessment_id"),
    "validation_context_requests": ("VALIDATION_CONTEXT_REQUEST", "context_request_id"),
    "validation_contexts": ("VALIDATION_CONTEXT", "context_id"),
    "domain_events": ("DOMAIN_EVENT", "event_id"),
    "model_qualifications": ("MODEL_QUALIFICATION", "qualification_id"),
    "cisd_events": ("CISD_EVENT", "event_id"),
    "sweep_events": ("SWEEP_EVENT", "sweep_id"),
    "displacement_evidence": ("DISPLACEMENT_EVIDENCE", "evidence_id"),
    "fvg_events": ("FVG_EVENT", "fvg_id"),
    "htf_bias_snapshots": ("HTF_BIAS_SNAPSHOT", "snapshot_id"),
    "contract_artifacts": ("CONTRACT_ARTIFACT", "contract_id"),
}

HASH_RECIPE_FIELDS = {
    "REGISTRY_ARTIFACT": "registry_hash_recipe_version",
    "DATASET_MANIFEST": "manifest_hash_recipe_version",
    "SOURCE_REVISION_INDEX": "index_hash_recipe_version",
    "COVERAGE_LEDGER": "ledger_hash_recipe_version",
    "SOURCE_OBSERVATION": "observation_hash_recipe_version",
    "SOURCE_CAPABILITY_PROFILE": "profile_hash_recipe_version",
    "SOURCE_ADMISSION_ASSESSMENT": "admission_hash_recipe_version",
    "SOURCE_SYNCHRONIZATION_ASSESSMENT": "synchronization_hash_recipe_version",
    "VALIDATION_CONTEXT_REQUEST": "context_request_hash_recipe_version",
    "VALIDATION_CONTEXT": "context_hash_recipe_version",
    "MODEL_QUALIFICATION": "qualification_hash_recipe_version",
}
HASH_COLLECTIONS = {
    "registry_artifacts": "REGISTRY_ARTIFACT",
    "dataset_manifests": "DATASET_MANIFEST",
    "source_revision_indexes": "SOURCE_REVISION_INDEX",
    "coverage_ledgers": "COVERAGE_LEDGER",
    "source_observations": "SOURCE_OBSERVATION",
    "source_capability_profiles": "SOURCE_CAPABILITY_PROFILE",
    "source_admission_assessments": "SOURCE_ADMISSION_ASSESSMENT",
    "source_synchronization_assessments": "SOURCE_SYNCHRONIZATION_ASSESSMENT",
    "validation_context_requests": "VALIDATION_CONTEXT_REQUEST",
    "validation_contexts": "VALIDATION_CONTEXT",
    "model_qualifications": "MODEL_QUALIFICATION",
}

EVIDENCE_COLLECTIONS = tuple(name for name in COLLECTIONS if name not in {"domain_events", "model_qualifications"})
REQUIRED_BUNDLE_MEMBERS = frozenset({"bundle_id", "bundle_version", "generated_at", *COLLECTIONS})
EVENT_ID_FIELDS = {
    "SOURCE_CANDLE_REVISION": ("candle_revision_id", "SOURCE_CANDLE_REVISION"),
    "SOURCE_CORRECTION": ("correction_record_id", "SOURCE_CORRECTION"),
    "SWING_CONFIRMATION": ("swing_id", "SWING_CONFIRMATION"),
    "STRUCTURAL_BREAK": ("structural_break_id", "STRUCTURAL_BREAK"),
    "STRUCTURAL_TRANSITION_SNAPSHOT": ("transition_snapshot_id", "STRUCTURAL_TRANSITION_SNAPSHOT"),
    "BOS_ROLE": ("bos_role_id", "BOS_ROLE"),
    "MSS_CANDIDATE": ("mss_candidate_id", "MSS_CANDIDATE"),
    "MSS_ROLE_ACCEPTED": ("mss_role_id", "MSS_ROLE_ACCEPTED"),
    "CONSUMPTION_RECORDED": ("consumption_record_id", "CONSUMPTION_RECORDED"),
    "LIFECYCLE_TRANSITION": ("lifecycle_record_id", "LIFECYCLE_TRANSITION"),
    "FRESHNESS_ASSESSMENT": ("freshness_assessment_id", "FRESHNESS_ASSESSMENT"),
    "CONSUMER_ELIGIBILITY_DECISION": ("eligibility_decision_id", "CONSUMER_ELIGIBILITY_DECISION"),
    "DEPENDENCY_EDGE_RECORDED": ("dependency_edge_id", "DEPENDENCY_EDGE_RECORDED"),
    "INVALIDATION_RECORDED": ("invalidation_record_id", "INVALIDATION_RECORDED"),
    "REEVALUATION_RECORDED": ("reevaluation_record_id", "REEVALUATION_RECORDED"),
    "REPLAY_MANIFEST": ("replay_manifest_id", "REPLAY_MANIFEST"),
}


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        return None
    return parsed


def _scope_key(scope: dict[str, Any]) -> tuple[Any, ...]:
    calendar_refs = tuple(sorted(_canonical(item) for item in scope.get("calendar_artifact_refs", [])))
    instrument_refs = tuple(sorted(_canonical(item) for item in scope.get("instrument_specification_artifact_refs", [])))
    return (
        scope.get("source_feed_id"), scope.get("instrument_id"), scope.get("timeframe"),
        scope.get("market_time_start"), scope.get("market_time_end"),
        scope.get("interval_convention"), calendar_refs, instrument_refs,
    )


def _revision_identity_matches(event_identity: Any, index_identity: Any, profile: Any) -> bool:
    if not isinstance(event_identity, dict) or not isinstance(index_identity, dict) or not isinstance(profile, dict):
        return False
    capability = profile.get("revision_identity_capability", {})
    identity_type = index_identity.get("identity_type")
    identity_value = index_identity.get("identity_value")
    if identity_type == "PROVIDER_ISSUED":
        return capability.get("provider_revision_id_available") is True and event_identity == {"provider_revision_id": identity_value}
    if identity_type == "LOCAL_MONOTONIC":
        try:
            expected = int(identity_value)
        except (TypeError, ValueError):
            return False
        if str(expected) != str(identity_value):
            return False
        return (
            bool(capability.get("local_allocator_id"))
            and capability.get("allocator_version") == index_identity.get("allocator_version")
            and event_identity == {"local_observation_revision": expected}
        )
    return False

def _coverage_counts(ledger: dict[str, Any]) -> dict[str, int]:
    slots = ledger.get("expected_slots", [])
    intervals = ledger.get("non_trading_intervals", [])
    return {
        "expected_slot_count": len(slots),
        "admitted_revision_count": sum(1 for item in slots if item.get("disposition") == "ADMITTED_REVISION"),
        "missing_count": sum(1 for item in slots if item.get("disposition") == "MISSING"),
        "unavailable_count": sum(1 for item in slots if item.get("disposition") == "UNAVAILABLE"),
        "quarantined_count": sum(1 for item in slots if item.get("disposition") == "QUARANTINED"),
        "unresolved_count": sum(1 for item in slots if item.get("disposition") == "UNRESOLVED"),
        "scheduled_closure_count": sum(1 for item in intervals if item.get("disposition") == "SCHEDULED_CLOSURE"),
        "exceptional_closure_count": sum(1 for item in intervals if item.get("disposition") == "EVIDENCED_EXCEPTIONAL_CLOSURE"),
        "unresolved_non_trading_interval_count": sum(1 for item in intervals if item.get("disposition") == "UNRESOLVED_NON_TRADING_INTERVAL"),
    }


def _record_identity(collection: str, record: dict[str, Any]) -> tuple[str, str, str]:
    family, id_field = COLLECTIONS[collection]
    record_id = record.get(id_field, "")
    if collection == "registry_artifacts":
        family = str(record.get("artifact_type", family))
        version = str(record.get("artifact_version", ""))
    elif collection == "domain_events":
        envelope = record.get("envelope", {})
        envelope = envelope if isinstance(envelope, dict) else {}
        record_id = envelope.get("event_id", "")
        family = str(envelope.get("event_type", family))
        version = ""
    elif collection == "model_qualifications":
        version = ""
    elif collection == "dataset_manifests":
        version = str(record.get("manifest_version", ""))
    elif collection == "source_revision_indexes":
        version = str(record.get("index_version", ""))
    elif collection == "coverage_ledgers":
        version = str(record.get("ledger_version", ""))
    elif collection == "source_capability_profiles":
        version = str(record.get("profile_version", ""))
    elif collection == "contract_artifacts":
        version = str(record.get("contract_version", ""))
    else:
        # Source evidence and context records have one immutable ID; schema
        # version is metadata, not a second identity namespace.
        version = ""
    return family, str(record_id), version


class CrossRecordResolver:
    """Read-only report generator. It never changes source records."""

    def __init__(self, bundle: dict[str, Any], evidence_schema: dict[str, Any], event_schema: dict[str, Any]):
        self.bundle = bundle
        self.evidence_schema = evidence_schema
        self.event_schema = event_schema
        self.findings: list[dict[str, Any]] = []
        self.context_results: list[dict[str, Any]] = []
        self.qualification_results: list[dict[str, Any]] = []
        self.index: dict[tuple[str, str, str], dict[str, Any]] = {}
        self.by_family_id: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        self.by_event_id: dict[str, dict[str, Any]] = {}
        self.by_event_typed: dict[tuple[str, str, str], dict[str, Any]] = {}
        self.invalid_event_ids: set[str] = set()
        self.ambiguous_event_typed_keys: set[tuple[str, str, str]] = set()
        self.invalid_record_keys: set[tuple[str, str, str]] = set()
        self.invalid_hash_keys: set[tuple[str, str, str]] = set()
        self.manifest_correction_event_ids: dict[tuple[str, str, str], set[str]] = {}
        self.duplicates: dict[tuple[str, str, str], int] = defaultdict(int)
        self.legacy_qualifications: list[str] = []
        self._evidence_validator = jsonschema.Draft202012Validator(evidence_schema, format_checker=jsonschema.FormatChecker())
        self._event_validator = jsonschema.Draft202012Validator(event_schema, format_checker=jsonschema.FormatChecker())

    def add(self, stage: str, code: str, collection: str, record_id: str, path: str, message: str,
            severity: str = "ERROR", related_refs: list[dict[str, str]] | None = None) -> None:
        self.findings.append({
            "stage": stage, "severity": severity, "code": code,
            "record_type": collection, "record_id": record_id,
            "path": path, "related_refs": related_refs or [], "message": message,
        })

    def _schema_errors(self, validator: Any, record: dict[str, Any], collection: str, record_id: str, index: int) -> bool:
        errors = sorted(
            validator.iter_errors(record),
            key=lambda error: (tuple(str(part) for part in error.absolute_path), error.validator or "", error.message),
        )
        for error in errors:
            self.add("SCHEMA", "SCHEMA_PREREQUISITE_FAILED", collection, record_id,
                     f"/{collection}/{index}/" + "/".join(map(str, error.absolute_path)), error.message)
        return not errors

    def validate_envelope(self) -> bool:
        if not isinstance(self.bundle, dict):
            self.add("BUNDLE", "BUNDLE_NOT_OBJECT", "bundle", "", "/", "Bundle root must be an object.")
            self.bundle = {"bundle_id": "", "bundle_version": "", "generated_at": "", **{name: [] for name in COLLECTIONS}}
            return False
        missing = sorted(REQUIRED_BUNDLE_MEMBERS - set(self.bundle))
        unknown = sorted(set(self.bundle) - REQUIRED_BUNDLE_MEMBERS)
        for key in missing:
            self.add("BUNDLE", "BUNDLE_MEMBER_MISSING", "bundle", "", f"/{key}", "Required bundle member is missing.")
            if key in COLLECTIONS:
                self.bundle[key] = []
        for key in unknown:
            self.add("BUNDLE", "BUNDLE_UNKNOWN_MEMBER", "bundle", "", f"/{key}", "Unknown bundle member is forbidden.")
        for collection in COLLECTIONS:
            if collection in self.bundle and not isinstance(self.bundle[collection], list):
                self.add("BUNDLE", "BUNDLE_COLLECTION_NOT_ARRAY", collection, "", f"/{collection}", "Collection must be an array.")
                self.bundle[collection] = []
        if not isinstance(self.bundle.get("bundle_id"), str) or not self.bundle.get("bundle_id", "").strip():
            self.add("BUNDLE", "BUNDLE_ID_INVALID", "bundle", "", "/bundle_id", "bundle_id must be a non-empty string.")
        if self.bundle.get("bundle_version") != "1.0.0":
            self.add("BUNDLE", "BUNDLE_VERSION_UNSUPPORTED", "bundle", "", "/bundle_version", "Only bundle_version 1.0.0 is supported.", "BLOCKER")
        if _parse_utc(self.bundle.get("generated_at")) is None:
            self.add("BUNDLE", "BUNDLE_GENERATED_AT_INVALID", "bundle", "", "/generated_at",
                     "generated_at must be a canonical UTC timestamp ending in Z.")
        return not any(item["stage"] == "BUNDLE" for item in self.findings)

    def _validate_contract_artifact(self, record: dict[str, Any], record_id: str, position: int) -> bool:
        path = f"/contract_artifacts/{position}"
        required = {"contract_id", "contract_version", "content_format", "content_utf8", "content_hash"}
        unknown = sorted(set(record) - required)
        missing = sorted(required - set(record))
        valid = True
        for field in missing:
            self.add("CONTRACT", "CONTRACT_ARTIFACT_MEMBER_MISSING", "contract_artifacts", record_id,
                     path + "/" + field, "Required ContractArtifact member is missing.")
            valid = False
        for field in unknown:
            self.add("CONTRACT", "CONTRACT_ARTIFACT_UNKNOWN_MEMBER", "contract_artifacts", record_id,
                     path + "/" + field, "Unknown ContractArtifact member is forbidden.")
            valid = False
        for field in ("contract_id", "contract_version"):
            if not isinstance(record.get(field), str) or not record.get(field, "").strip():
                self.add("CONTRACT", "CONTRACT_ARTIFACT_IDENTITY_INVALID", "contract_artifacts", record_id,
                         path + "/" + field, f"{field} must be a non-empty string.")
                valid = False
        if not isinstance(record.get("content_utf8"), str):
            self.add("CONTRACT", "CONTRACT_ARTIFACT_CONTENT_INVALID", "contract_artifacts", record_id,
                     path + "/content_utf8", "content_utf8 must be a Unicode string.")
            return False
        try:
            raw = record["content_utf8"].encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            self.add("CONTRACT", "CONTRACT_ARTIFACT_UTF8_INVALID", "contract_artifacts", record_id,
                     path + "/content_utf8", "Contract content cannot be encoded as strict UTF-8.")
            return False
        if record.get("content_format") not in {"MARKDOWN", "JSON", "TEXT"}:
            self.add("CONTRACT", "CONTRACT_ARTIFACT_FORMAT_UNSUPPORTED", "contract_artifacts", record_id,
                     path + "/content_format", "Only MARKDOWN, JSON and TEXT content formats are supported.", "BLOCKER")
            valid = False
        if record.get("content_format") == "JSON":
            try:
                strict_json_loads(record["content_utf8"])
            except Exception as exc:
                self.add("CONTRACT", "CONTRACT_ARTIFACT_JSON_INVALID", "contract_artifacts", record_id,
                         path + "/content_utf8", f"Contract JSON is not strict JSON: {type(exc).__name__}: {exc}")
                valid = False
        stored_hash = record.get("content_hash", "")
        if not isinstance(stored_hash, str) or len(stored_hash) != 64 or any(ch not in "0123456789abcdef" for ch in stored_hash):
            self.add("CONTRACT", "CONTRACT_ARTIFACT_HASH_FORMAT_INVALID", "contract_artifacts", record_id,
                     path + "/content_hash", "Contract content_hash must be 64 lowercase hexadecimal characters.")
            valid = False
        else:
            expected_hash = hashlib.sha256(raw).hexdigest()
            if stored_hash != expected_hash:
                self.add("CONTRACT", "CONTRACT_ARTIFACT_HASH_MISMATCH", "contract_artifacts", record_id,
                         path + "/content_hash", "Contract content hash does not match exact UTF-8 bytes.")
                valid = False
        return valid

    def validate_records(self) -> None:
        for collection, (family, id_field) in COLLECTIONS.items():
            records = self.bundle.get(collection, [])
            if not isinstance(records, list):
                continue
            for position, record in enumerate(records):
                if not isinstance(record, dict):
                    self.add("SCHEMA", "RECORD_NOT_OBJECT", collection, "", f"/{collection}/{position}", "Record must be an object.")
                    continue
                record_id = str(record.get(id_field, ""))
                if collection == "domain_events":
                    envelope = record.get("envelope", {})
                    record_id = str(envelope.get("event_id", "")) if isinstance(envelope, dict) else ""
                    valid = self._schema_errors(self._event_validator, record, collection, record_id, position)
                elif collection in {"model_qualifications", "cisd_events", "sweep_events", "displacement_evidence", "fvg_events", "htf_bias_snapshots"}:
                    valid = self._schema_errors(self._event_validator, record, collection, record_id, position)
                elif collection == "contract_artifacts":
                    valid = self._validate_contract_artifact(record, record_id, position)
                else:
                    valid = self._schema_errors(self._evidence_validator, record, collection, record_id, position)
                try:
                    identity_key = _record_identity(collection, record)
                    if not valid:
                        self.invalid_record_keys.add(identity_key)
                except Exception:
                    pass

    def validate_hashes(self) -> None:
        for collection, record_type in HASH_COLLECTIONS.items():
            for position, record in enumerate(self.bundle.get(collection, [])):
                if not isinstance(record, dict):
                    continue
                identity_key = _record_identity(collection, record)
                record_id = identity_key[1]
                if identity_key in self.invalid_record_keys:
                    continue
                if collection == "model_qualifications" and "qualification_schema_version" not in record:
                    self.legacy_qualifications.append(record_id)
                    continue
                try:
                    valid, stored, expected = verify_record_content_hash(record_type, record)
                except EvidenceHashError as exc:
                    code = str(exc).split(":", 1)[0]
                    self.add("HASH", code, collection, record_id, f"/{collection}/{position}", str(exc),
                             "BLOCKER" if "UNSUPPORTED" in code else "ERROR")
                    self.invalid_hash_keys.add(identity_key)
                    continue
                if not valid:
                    self.add("HASH", "CONTENT_HASH_MISMATCH", collection, record_id,
                             f"/{collection}/{position}/content_hash",
                             f"Stored digest {stored} does not match recomputed digest {expected}.")
                    self.invalid_hash_keys.add(identity_key)

    def build_indexes(self) -> None:
        for collection, (default_family, id_field) in COLLECTIONS.items():
            for position, record in enumerate(self.bundle.get(collection, [])):
                if not isinstance(record, dict):
                    continue
                family, record_id, version = _record_identity(collection, record)
                identity_key = (family, record_id, version)
                if identity_key in self.invalid_record_keys or identity_key in self.invalid_hash_keys:
                    continue
                if not record_id:
                    self.add("INDEX", "RECORD_ID_MISSING", collection, "", f"/{collection}/{position}/{id_field}",
                             "Stable typed record identifier is missing.")
                    continue
                if collection == "domain_events":
                    prior_event = self.by_event_id.get(record_id)
                    if prior_event is not None:
                        if _canonical(prior_event) == _canonical(record):
                            self.duplicates[(family, record_id, version)] += 1
                            continue
                        self.invalid_event_ids.add(record_id)
                        self.add("INDEX", "EVENT_ID_IMMUTABLE_CONFLICT", collection, record_id,
                                 f"/{collection}/{position}/envelope/event_id",
                                 "A global event_id is associated with different immutable event content.")
                        continue
                    self.by_event_id[record_id] = record
                    envelope = record.get("envelope", {})
                    payload = record.get("payload", {})
                    typed = EVENT_ID_FIELDS.get(family)
                    if typed and isinstance(payload, dict):
                        payload_id = payload.get(typed[0], "")
                        dataset_id = envelope.get("dataset_lineage_id", "")
                        if payload_id:
                            typed_key = (str(dataset_id), family, str(payload_id))
                            prior_typed = self.by_event_typed.get(typed_key)
                            if prior_typed is not None and _canonical(prior_typed) != _canonical(record):
                                self.ambiguous_event_typed_keys.add(typed_key)
                                self.add("INDEX", "DOMAIN_RECORD_ID_CONFLICT", collection, str(payload_id),
                                         f"/{collection}/{position}/payload/{typed[0]}",
                                         "Typed domain record ID conflicts within the same dataset lineage.")
                            else:
                                self.by_event_typed[typed_key] = record

                key = (family, record_id, version)
                prior = self.index.get(key)
                if prior is None:
                    self.index[key] = record
                    self.by_family_id[(family, record_id)].append(record)
                    continue
                if _canonical(prior) == _canonical(record):
                    self.duplicates[key] += 1
                    continue
                self.add("INDEX", "IMMUTABLE_KEY_CONFLICT", collection, record_id,
                         f"/{collection}/{position}/{id_field}",
                         f"Typed key {family}:{record_id} has non-identical immutable content.")

    def resolve(self, family: str, record_id: str, version: str, expected_hash: str | None = None,
                path: str = "") -> dict[str, Any] | None:
        target = self.index.get((family, record_id, version))
        if target is None:
            self.add("REFERENCE", "REFERENCE_NOT_FOUND", family, record_id, path,
                     f"No exact target exists for {family}:{record_id}@{version}.", "BLOCKER")
            return None
        if expected_hash is not None and target.get("content_hash") != expected_hash:
            self.add("REFERENCE", "REFERENCE_HASH_MISMATCH", family, record_id, path,
                     "Reference content_hash does not equal the resolved immutable target hash.")
            return None
        return target

    def resolve_content_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        family = reference.get("record_type", "")
        record_id = reference.get("record_id", "")
        recipe_version = reference.get("hash_recipe_version", "")
        expected_hash = reference.get("content_hash", "")
        candidates = self.by_family_id.get((family, record_id), [])
        recipe_field = HASH_RECIPE_FIELDS.get(family)
        matches = [
            item for item in candidates
            if recipe_field is not None
            and item.get("content_hash") == expected_hash
            and item.get(recipe_field) == recipe_version
        ]
        if len(matches) == 1:
            return matches[0]
        code = "REFERENCE_NOT_FOUND" if not candidates else ("REFERENCE_HASH_MISMATCH" if not matches else "REFERENCE_AMBIGUOUS")
        self.add("REFERENCE", code, family, record_id, path,
                 "Content-addressed typed reference did not resolve to exactly one immutable target.",
                 "BLOCKER" if code == "REFERENCE_NOT_FOUND" else "ERROR")
        return None

    def resolve_registry_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        return self.resolve(
            str(reference.get("artifact_type", "")), str(reference.get("artifact_id", "")),
            str(reference.get("artifact_version", "")), str(reference.get("content_hash", "")), path,
        )

    def resolve_policy_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        expected_hash = reference.get("content_hash")
        if expected_hash == "":
            expected_hash = None
        target = self.resolve(
            "POLICY", str(reference.get("policy_id", "")), str(reference.get("policy_version", "")),
            expected_hash, path,
        )
        if target is None:
            return None
        body = target.get("artifact_body", {})
        reference_family = reference.get("policy_family")
        if not isinstance(body, dict) or (
            body.get("policy_id") != reference.get("policy_id")
            or body.get("policy_version") != reference.get("policy_version")
            or (reference_family is not None and body.get("policy_family") != reference_family)
        ):
            self.add("REFERENCE", "POLICY_REFERENCE_IDENTITY_MISMATCH", "POLICY",
                     str(reference.get("policy_id", "")), path,
                     "Policy reference identity/family does not match the resolved artifact body.")
            return None
        return target

    def resolve_event_reference(self, reference: dict[str, Any], dataset_lineage_id: str | None = None,
                                exact_event_id: bool = False, path: str = "") -> dict[str, Any] | None:
        event_type = str(reference.get("record_type", ""))
        record_id = str(reference.get("record_id", ""))
        if exact_event_id:
            target = self.by_event_id.get(record_id)
            if record_id in self.invalid_event_ids:
                target = None
            if target is not None and target.get("envelope", {}).get("event_type") == event_type:
                if dataset_lineage_id is None or target.get("envelope", {}).get("dataset_lineage_id") == dataset_lineage_id:
                    return target
        elif dataset_lineage_id is not None:
            typed_key = (dataset_lineage_id, event_type, record_id)
            target = self.by_event_typed.get(typed_key)
            if target is not None and typed_key not in self.ambiguous_event_typed_keys:
                return target
        else:
            candidates = [
                (key, value) for key, value in self.by_event_typed.items()
                if key[1] == event_type and key[2] == record_id
            ]
            if len(candidates) == 1 and candidates[0][0] not in self.ambiguous_event_typed_keys:
                return candidates[0][1]
            if len(candidates) > 1:
                self.add("REFERENCE", "DOMAIN_EVENT_REFERENCE_AMBIGUOUS", event_type, record_id, path,
                         "Typed domain event ID exists in multiple dataset lineages; an exact lineage is required.")
                return None
        self.add("REFERENCE", "DOMAIN_EVENT_REFERENCE_NOT_RESOLVED", event_type, record_id, path,
                 "Domain event reference did not resolve by its exact declared identity and lineage.", "BLOCKER")
        return None

    def resolve_contract_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        return self.resolve(
            "CONTRACT_ARTIFACT", str(reference.get("contract_id", "")),
            str(reference.get("contract_version", "")), str(reference.get("content_hash", "")), path,
        )

    def resolve_source_event_bundle_reference(self, reference: dict[str, Any], path: str) -> bool:
        if reference.get("bundle_id") != self.bundle.get("bundle_id") or reference.get("bundle_version") != self.bundle.get("bundle_version"):
            self.add("EVENT_BUNDLE", "SOURCE_EVENT_BUNDLE_IDENTITY_MISMATCH", "source_event_bundle",
                     str(reference.get("bundle_id", "")), path,
                     "Version-1 transport supports only the exact top-level source-event bundle identity.", "BLOCKER")
            return False
        arrays = {
            "domain_events": ("envelope", "event_id"),
            "cisd_events": (None, "event_id"),
            "sweep_events": (None, "sweep_id"),
            "displacement_evidence": (None, "evidence_id"),
            "fvg_events": (None, "fvg_id"),
            "htf_bias_snapshots": (None, "snapshot_id"),
        }
        projected: dict[str, Any] = {}
        if not any(self.bundle.get(collection, []) for collection in arrays):
            self.add("EVENT_BUNDLE", "SOURCE_EVENT_BUNDLE_EMPTY", "source_event_bundle",
                     str(reference.get("bundle_id", "")), path,
                     "A referenced source-event bundle must contain at least one source event or strategy evidence record.", "BLOCKER")
            return False
        for collection, (nested, id_field) in arrays.items():
            records = self.bundle.get(collection, [])
            normalized = []
            for record in records:
                if not isinstance(record, dict):
                    continue
                if nested:
                    identity = record.get(nested, {})
                    identity = identity if isinstance(identity, dict) else {}
                else:
                    identity = record
                normalized.append((str(identity.get(id_field, "")), _canonical(record), record))
            normalized.sort(key=lambda item: (item[0], item[1]))
            unique_records = []
            seen_content = set()
            for _, canonical_record, record in normalized:
                if canonical_record not in seen_content:
                    unique_records.append(record)
                    seen_content.add(canonical_record)
            projected[collection] = unique_records
        invalid_source_records = [
            (collection, _record_identity(collection, record))
            for collection in arrays
            for record in self.bundle.get(collection, [])
            if isinstance(record, dict) and _record_identity(collection, record) in self.invalid_record_keys
        ]
        if invalid_source_records:
            self.add("EVENT_BUNDLE", "SOURCE_EVENT_BUNDLE_CONTAINS_INVALID_RECORD", "source_event_bundle",
                     str(reference.get("bundle_id", "")), path,
                     "Source event bundle cannot be sealed over records that failed their existing schema gate.", "BLOCKER")
            return False
        projection = {
            "hash_recipe_version": "1.0.0",
            "record_type": "SOURCE_EVENT_BUNDLE",
            "bundle": {
                "bundle_id": self.bundle.get("bundle_id"),
                "bundle_version": self.bundle.get("bundle_version"),
                **projected,
            },
        }
        try:
            expected_hash = hashlib.sha256(canonical_projection_bytes(projection)).hexdigest()
        except Exception as exc:
            self.add("EVENT_BUNDLE", "SOURCE_EVENT_BUNDLE_HASH_BLOCKED", "source_event_bundle",
                     str(reference.get("bundle_id", "")), path,
                     f"JCS source-event bundle projection failed: {type(exc).__name__}: {exc}", "BLOCKER")
            return False
        if reference.get("content_hash") != expected_hash:
            self.add("EVENT_BUNDLE", "SOURCE_EVENT_BUNDLE_HASH_MISMATCH", "source_event_bundle",
                     str(reference.get("bundle_id", "")), path,
                     f"Declared source-event bundle digest does not match recomputed digest {expected_hash}.")
            return False
        return True

    def resolve_profile_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        return self.resolve(
            "SOURCE_CAPABILITY_PROFILE", str(reference.get("profile_id", "")),
            str(reference.get("profile_version", "")), str(reference.get("content_hash", "")), path,
        )

    def resolve_unhashed_record_reference(self, reference: dict[str, Any], path: str) -> dict[str, Any] | None:
        record_type = str(reference.get("record_type", ""))
        record_id = str(reference.get("record_id", ""))
        candidates = self.by_family_id.get((record_type, record_id), [])
        if len(candidates) == 1:
            return candidates[0]
        code = "REFERENCE_NOT_FOUND" if not candidates else "REFERENCE_AMBIGUOUS"
        self.add("REFERENCE", code, record_type, record_id, path,
                 "Unhashed typed reference must resolve to exactly one immutable record ID.",
                 "BLOCKER" if not candidates else "ERROR")
        return None

    def _validate_artifact_effective_scope(self, artifact: dict[str, Any], at_time: str,
                                           source_feed_id: str, instrument_id: str,
                                           timeframe: str, path: str) -> None:
        effective_from = _parse_utc(artifact.get("effective_from"))
        effective_to = _parse_utc(artifact.get("effective_to")) if artifact.get("effective_to") else None
        instant = _parse_utc(at_time)
        if instant is None or effective_from is None or instant < effective_from or (effective_to is not None and instant >= effective_to):
            self.add("REGISTRY", "ARTIFACT_OUT_OF_EFFECTIVE_RANGE", "REGISTRY_ARTIFACT",
                     str(artifact.get("artifact_id", "")), path,
                     "Registry artifact is not effective at the exact source bar time.", "BLOCKER")
        scope = artifact.get("scope", {})
        if scope.get("source_feed_id") and scope.get("source_feed_id") != source_feed_id:
            self.add("REGISTRY", "ARTIFACT_SOURCE_FEED_SCOPE_MISMATCH", "REGISTRY_ARTIFACT",
                     str(artifact.get("artifact_id", "")), path, "Registry artifact scope excludes this source feed.")
        if scope.get("source_feed_ids") and source_feed_id not in scope.get("source_feed_ids", []):
            self.add("REGISTRY", "ARTIFACT_SOURCE_FEED_SCOPE_MISMATCH", "REGISTRY_ARTIFACT",
                     str(artifact.get("artifact_id", "")), path, "Registry artifact scope excludes this source feed.")
        if scope.get("instrument_ids") and instrument_id not in scope.get("instrument_ids", []):
            self.add("REGISTRY", "ARTIFACT_INSTRUMENT_SCOPE_MISMATCH", "REGISTRY_ARTIFACT",
                     str(artifact.get("artifact_id", "")), path, "Registry artifact scope excludes this instrument.")
        if scope.get("timeframes") and timeframe not in scope.get("timeframes", []):
            self.add("REGISTRY", "ARTIFACT_TIMEFRAME_SCOPE_MISMATCH", "REGISTRY_ARTIFACT",
                     str(artifact.get("artifact_id", "")), path, "Registry artifact scope excludes this timeframe.")
        if artifact.get("artifact_type") == "INSTRUMENT_SPECIFICATION":
            if artifact.get("artifact_body", {}).get("instrument_id") != instrument_id:
                self.add("REGISTRY", "INSTRUMENT_SPECIFICATION_ID_MISMATCH", "REGISTRY_ARTIFACT",
                         str(artifact.get("artifact_id", "")), path,
                         "Instrument Specification body instrument_id differs from the selected source instrument.")
        if artifact.get("artifact_type") == "CALENDAR":
            schedules = artifact.get("artifact_body", {}).get("timeframe_schedules", [])
            if timeframe not in [item.get("timeframe") for item in schedules]:
                self.add("REGISTRY", "CALENDAR_TIMEFRAME_SCHEDULE_MISSING", "REGISTRY_ARTIFACT",
                         str(artifact.get("artifact_id", "")), path,
                         "Calendar artifact does not declare a schedule for the selected timeframe.")

    def _validate_policy_effective(self, reference: dict[str, Any], at_time: str, path: str,
                                   expected_family: str | None = None) -> None:
        artifact = self.resolve_policy_reference(reference, path)
        if artifact is None:
            return
        body = artifact.get("artifact_body", {})
        if expected_family is not None and body.get("policy_family") != expected_family:
            self.add("REGISTRY", "POLICY_FAMILY_MISMATCH", "POLICY",
                     str(reference.get("policy_id", "")), path,
                     f"Resolved policy must belong to the exact {expected_family} family.")
        instant = _parse_utc(at_time)
        start = _parse_utc(artifact.get("effective_from"))
        end = _parse_utc(artifact.get("effective_to")) if artifact.get("effective_to") else None
        if instant is None or start is None or instant < start or (end is not None and instant >= end):
            self.add("REGISTRY", "POLICY_OUT_OF_EFFECTIVE_RANGE", "POLICY",
                     str(reference.get("policy_id", "")), path,
                     "Policy artifact is not effective at the exact evaluation cutoff.", "BLOCKER")

    def _resolve_policy_list(self, refs: list[dict[str, Any]], path: str) -> None:
        for index, reference in enumerate(refs):
            self.resolve_policy_reference(reference, f"{path}/{index}")

    def _resolve_registry_list(self, refs: list[dict[str, Any]], path: str) -> None:
        for index, reference in enumerate(refs):
            self.resolve_registry_reference(reference, f"{path}/{index}")

    def _resolve_manifest_parent(self, manifest: dict[str, Any], path: str) -> dict[str, Any] | None:
        reference = manifest.get("parent_manifest_ref")
        lineage_mode = manifest.get("lineage_mode")
        manifest_id = str(manifest.get("manifest_id", ""))
        if not isinstance(reference, dict):
            if lineage_mode == "CORRECTED_DATASET":
                self.add("DATASET", "MANIFEST_PARENT_REFERENCE_REQUIRED", "DATASET_MANIFEST", manifest_id,
                         path + "/parent_manifest_ref",
                         "A CORRECTED_DATASET must resolve its exact parent Dataset Manifest.", "BLOCKER")
            return None

        parent = self.resolve(
            "DATASET_MANIFEST", str(reference.get("manifest_id", "")),
            str(reference.get("manifest_version", "")), str(reference.get("content_hash", "")),
            path + "/parent_manifest_ref",
        )
        if parent is None:
            return None

        if _record_identity("dataset_manifests", parent) == _record_identity("dataset_manifests", manifest):
            self.add("DATASET", "MANIFEST_CANNOT_PARENT_ITSELF", "DATASET_MANIFEST", manifest_id,
                     path + "/parent_manifest_ref",
                     "A Dataset Manifest cannot identify itself as its parent.")
        parent_lineage = parent.get("dataset_lineage_id")
        declared_parent_lineage = manifest.get("parent_dataset_lineage_id")
        if declared_parent_lineage is not None and declared_parent_lineage != parent_lineage:
            self.add("DATASET", "MANIFEST_PARENT_LINEAGE_MISMATCH", "DATASET_MANIFEST", manifest_id,
                     path + "/parent_dataset_lineage_id",
                     "parent_dataset_lineage_id must equal the exact resolved parent Manifest lineage.")
        if lineage_mode == "CORRECTED_DATASET":
            if not parent_lineage or not declared_parent_lineage:
                self.add("DATASET", "MANIFEST_PARENT_LINEAGE_REQUIRED", "DATASET_MANIFEST", manifest_id,
                         path + "/parent_dataset_lineage_id",
                         "A corrected Manifest requires an exact parent dataset lineage.", "BLOCKER")
            elif manifest.get("dataset_lineage_id") == parent_lineage:
                self.add("DATASET", "CORRECTED_MANIFEST_LINEAGE_NOT_DISTINCT", "DATASET_MANIFEST", manifest_id,
                         path + "/dataset_lineage_id",
                         "A corrected Dataset Manifest must use a lineage distinct from its exact parent.")
        return parent

    def _resolve_manifest_correction_set(
        self, manifest: dict[str, Any], path: str
    ) -> set[str]:
        manifest_id = str(manifest.get("manifest_id", ""))
        lineage_mode = manifest.get("lineage_mode")
        references = manifest.get("correction_set_refs", [])
        declared_parent_lineage = str(manifest.get("parent_dataset_lineage_id", ""))
        cutoff = _parse_utc(manifest.get("evaluation_cutoff"))
        resolved_event_ids: set[str] = set()
        seen_references: set[tuple[str, str]] = set()

        if lineage_mode == "AS_KNOWN_AT_TIME" and references:
            self.add("DATASET", "AS_KNOWN_MANIFEST_HAS_CORRECTIONS", "DATASET_MANIFEST", manifest_id,
                     path + "/correction_set_refs",
                     "AS_KNOWN_AT_TIME manifests cannot declare correction records.")
        if lineage_mode == "CORRECTED_DATASET" and not references:
            self.add("DATASET", "CORRECTED_MANIFEST_CORRECTION_SET_REQUIRED", "DATASET_MANIFEST", manifest_id,
                     path + "/correction_set_refs",
                     "A CORRECTED_DATASET must pin a non-empty exact correction set.", "BLOCKER")

        for position, reference in enumerate(references):
            reference_path = f"{path}/correction_set_refs/{position}"
            record_type = str(reference.get("record_type", ""))
            record_id = str(reference.get("record_id", ""))
            identity = (record_type, record_id)
            if identity in seen_references:
                self.add("DATASET", "MANIFEST_CORRECTION_REFERENCE_DUPLICATE", "DATASET_MANIFEST", manifest_id,
                         reference_path, "A correction reference may appear only once.")
                continue
            seen_references.add(identity)
            if record_type != "SOURCE_CORRECTION":
                self.add("DATASET", "MANIFEST_CORRECTION_REFERENCE_TYPE_INVALID", "DATASET_MANIFEST", manifest_id,
                         reference_path, "Manifest correction_set_refs must use the SOURCE_CORRECTION record type.")
                continue
            if not declared_parent_lineage:
                self.add("DATASET", "MANIFEST_CORRECTION_PARENT_LINEAGE_MISSING", "DATASET_MANIFEST", manifest_id,
                         reference_path, "Correction records require the exact declared parent/input dataset lineage.",
                         "BLOCKER")
                continue

            event = self.resolve_event_reference(reference, declared_parent_lineage, path=reference_path)
            if event is None:
                continue
            envelope = event.get("envelope", {})
            payload = event.get("payload", {})
            event_id = str(envelope.get("event_id", ""))
            if envelope.get("source_lineage_id") in (None, ""):
                self.add("DATASET", "MANIFEST_CORRECTION_SOURCE_LINEAGE_MISSING", "SOURCE_CORRECTION", record_id,
                         reference_path, "A source correction must retain its exact source lineage.", "BLOCKER")
            if payload.get("source_feed_id") != manifest.get("source_feed_id"):
                self.add("DATASET", "MANIFEST_CORRECTION_SOURCE_FEED_MISMATCH", "SOURCE_CORRECTION", record_id,
                         reference_path, "Correction source_feed_id must match the corrected Dataset Manifest feed.")

            availability_basis = envelope.get("availability_basis")
            available_at = _parse_utc(envelope.get("availability_time"))
            received_at = _parse_utc(payload.get("correction_source_received_time"))
            if availability_basis != "OBSERVED_RECEIPT" or available_at is None or received_at is None:
                self.add("DATASET", "MANIFEST_CORRECTION_AVAILABILITY_UNPROVEN", "SOURCE_CORRECTION", record_id,
                         reference_path,
                         "A correction included in a corrected Manifest requires observed receipt and canonical availability/receipt times.",
                         "BLOCKER")
            else:
                if available_at < received_at:
                    self.add("DATASET", "MANIFEST_CORRECTION_AVAILABILITY_BACKDATED", "SOURCE_CORRECTION", record_id,
                             reference_path,
                             "Correction availability_time cannot precede correction_source_received_time.")
                if cutoff is None or available_at > cutoff or received_at > cutoff:
                    self.add("DATASET", "MANIFEST_CORRECTION_AFTER_CUTOFF", "SOURCE_CORRECTION", record_id,
                             reference_path,
                             "Both observed correction availability and source receipt must be no later than the Manifest cutoff.",
                             "BLOCKER")
            if event_id:
                resolved_event_ids.add(event_id)

        identity = _record_identity("dataset_manifests", manifest)
        self.manifest_correction_event_ids[identity] = resolved_event_ids
        return resolved_event_ids

    def _validate_replay_correction_set(
        self, manifest: dict[str, Any], replay_payload: dict[str, Any], path: str
    ) -> None:
        manifest_identity = _record_identity("dataset_manifests", manifest)
        expected_event_ids = self.manifest_correction_event_ids.get(manifest_identity, set())
        declared_event_ids = replay_payload.get("correction_event_ids", [])
        input_lineages = set(replay_payload.get("input_dataset_lineage_ids", []))
        seen: set[str] = set()
        for position, event_id_value in enumerate(declared_event_ids):
            event_id = str(event_id_value)
            item_path = f"{path}/correction_event_ids/{position}"
            if event_id in seen:
                self.add("CONTEXT", "REPLAY_CORRECTION_EVENT_DUPLICATE", "REPLAY_MANIFEST", 
                         str(replay_payload.get("replay_manifest_id", "")), item_path,
                         "Replay Manifest correction_event_ids must be unique.")
                continue
            seen.add(event_id)
            event = self.by_event_id.get(event_id)
            if (event is None
                or event.get("envelope", {}).get("event_type") != "SOURCE_CORRECTION"
                or event.get("envelope", {}).get("dataset_lineage_id") not in input_lineages):
                self.add("CONTEXT", "REPLAY_CORRECTION_EVENT_NOT_RESOLVED", "REPLAY_MANIFEST",
                         str(replay_payload.get("replay_manifest_id", "")), item_path,
                         "Each replay correction event must resolve exactly by event_id to SOURCE_CORRECTION in a declared input lineage.",
                         "BLOCKER")
        if seen != expected_event_ids:
            self.add("CONTEXT", "REPLAY_MANIFEST_CORRECTION_SET_MISMATCH", "REPLAY_MANIFEST",
                     str(replay_payload.get("replay_manifest_id", "")), path + "/correction_event_ids",
                     "Replay correction_event_ids must exactly equal the event identities resolved from the Dataset Manifest correction_set_refs.")

    def validate_dataset_manifests(self) -> None:
        """Reconcile manifest scope, revision index and immutable coverage ledgers."""
        for manifest_position, manifest in enumerate(self.bundle.get("dataset_manifests", [])):
            if not isinstance(manifest, dict):
                continue
            manifest_identity = _record_identity("dataset_manifests", manifest)
            if self.index.get(manifest_identity) is not manifest:
                continue
            manifest_id = str(manifest.get("manifest_id", ""))
            base = f"/dataset_manifests/{manifest_position}"
            cutoff = _parse_utc(manifest.get("evaluation_cutoff"))
            if cutoff is None:
                self.add("DATASET", "MANIFEST_CUTOFF_INVALID", "DATASET_MANIFEST", manifest_id,
                         base + "/evaluation_cutoff", "Manifest evaluation_cutoff is not a canonical UTC timestamp.")
                continue

            self._resolve_manifest_parent(manifest, base)
            self._resolve_manifest_correction_set(manifest, base)

            index_ref = manifest.get("source_revision_index_ref", {})
            index_record = self.resolve(
                "SOURCE_REVISION_INDEX", str(index_ref.get("index_id", "")),
                str(index_ref.get("index_version", "")), str(index_ref.get("content_hash", "")),
                base + "/source_revision_index_ref",
            )
            if index_record is None:
                continue
            if index_record.get("dataset_lineage_id") != manifest.get("dataset_lineage_id"):
                self.add("DATASET", "INDEX_LINEAGE_MISMATCH", "DATASET_MANIFEST", manifest_id,
                         base + "/source_revision_index_ref", "Manifest and Source Revision Index lineage IDs differ.")
            if index_record.get("source_feed_id") != manifest.get("source_feed_id"):
                self.add("DATASET", "INDEX_SOURCE_FEED_MISMATCH", "DATASET_MANIFEST", manifest_id,
                         base + "/source_revision_index_ref", "Manifest and Source Revision Index source_feed_id differ.")
            entries = index_record.get("entries", [])
            if index_record.get("revision_entry_count") != len(entries):
                self.add("DATASET", "REVISION_ENTRY_COUNT_MISMATCH", "SOURCE_REVISION_INDEX",
                         str(index_record.get("index_id", "")), "/source_revision_indexes",
                         "revision_entry_count does not equal the actual entries length.")
            entry_order = [
                (item.get("source_feed_id", ""), item.get("instrument_id", ""), item.get("timeframe", ""),
                 item.get("bar_open_time", ""), item.get("candle_revision_id", ""))
                for item in entries
            ]
            if entry_order != sorted(entry_order):
                self.add("DATASET", "REVISION_INDEX_ORDER_INVALID", "SOURCE_REVISION_INDEX",
                         str(index_record.get("index_id", "")), "/source_revision_indexes",
                         "Revision index entries do not follow the frozen canonical ordering.")

            self._resolve_registry_list(manifest.get("calendar_artifact_refs", []), base + "/calendar_artifact_refs")
            self._resolve_registry_list(manifest.get("instrument_specification_artifact_refs", []), base + "/instrument_specification_artifact_refs")
            self._validate_policy_effective(manifest.get("availability_basis_policy_ref", {}), manifest.get("evaluation_cutoff", ""), base + "/availability_basis_policy_ref")
            self._validate_policy_effective(manifest.get("source_revision_selection_policy_ref", {}), manifest.get("evaluation_cutoff", ""), base + "/source_revision_selection_policy_ref")
            if manifest.get("availability_basis_policy_ref", {}).get("policy_family") != "AVAILABILITY_ASSUMPTION":
                self.add("DATASET", "MANIFEST_AVAILABILITY_POLICY_FAMILY_INVALID", "DATASET_MANIFEST", manifest_id,
                         base + "/availability_basis_policy_ref", "Manifest requires an AVAILABILITY_ASSUMPTION policy.")
            if manifest.get("source_revision_selection_policy_ref", {}).get("policy_family") != "SOURCE_REVISION_SELECTION":
                self.add("DATASET", "MANIFEST_REVISION_POLICY_FAMILY_INVALID", "DATASET_MANIFEST", manifest_id,
                         base + "/source_revision_selection_policy_ref", "Manifest requires a SOURCE_REVISION_SELECTION policy.")
            self.resolve("COVERAGE_LEDGER", str(manifest.get("coverage_ledger_ref", {}).get("ledger_id", "")),
                         str(manifest.get("coverage_ledger_ref", {}).get("ledger_version", "")),
                         str(manifest.get("coverage_ledger_ref", {}).get("content_hash", "")),
                         base + "/coverage_ledger_ref")
            for sync_position, sync_ref in enumerate(manifest.get("synchronization_evidence_refs", [])):
                self.resolve_content_reference(sync_ref, f"{base}/synchronization_evidence_refs/{sync_position}")

            scopes = manifest.get("coverage_scopes", [])
            for scope_position, scope in enumerate(scopes):
                scope_path = f"{base}/coverage_scopes/{scope_position}"
                scope_key = _scope_key(scope)
                scope_start = _parse_utc(scope.get("market_time_start"))
                scope_end = _parse_utc(scope.get("market_time_end"))
                if scope_start is None or scope_end is None or scope_start >= scope_end:
                    self.add("DATASET", "COVERAGE_SCOPE_INTERVAL_INVALID", "DATASET_MANIFEST", manifest_id,
                             scope_path, "Coverage scope must be a non-empty canonical UTC half-open interval.")
                ledger_ref = scope.get("coverage_ledger_ref", {})
                ledger = self.resolve(
                    "COVERAGE_LEDGER", str(ledger_ref.get("ledger_id", "")),
                    str(ledger_ref.get("ledger_version", "")), str(ledger_ref.get("content_hash", "")),
                    scope_path + "/coverage_ledger_ref",
                )
                self._resolve_registry_list(scope.get("calendar_artifact_refs", []), scope_path + "/calendar_artifact_refs")
                self._resolve_registry_list(scope.get("instrument_specification_artifact_refs", []), scope_path + "/instrument_specification_artifact_refs")
                if ledger is None:
                    continue

                ledger_scope = ledger.get("coverage_scope", {})
                if _scope_key(ledger_scope) != scope_key:
                    self.add("DATASET", "COVERAGE_SCOPE_IDENTITY_MISMATCH", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path + "/coverage_ledger_ref",
                             "Coverage Ledger scope identity differs from its Manifest CoverageScope.")
                if ledger.get("expected_slot_generator_version") != scope.get("expected_slot_generator_version"):
                    self.add("DATASET", "SLOT_GENERATOR_VERSION_MISMATCH", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path + "/expected_slot_generator_version",
                             "Manifest and Coverage Ledger slot-generator versions differ.")

                computed = _coverage_counts(ledger)
                ledger_counts = ledger.get("coverage_counts", {})
                manifest_counts = scope.get("coverage_counts", {})
                if computed != ledger_counts:
                    self.add("DATASET", "LEDGER_COVERAGE_COUNTS_MISMATCH", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path + "/coverage_counts",
                             "Stored Coverage Ledger counts do not match counts recomputed from its slots and intervals.")
                if computed != manifest_counts:
                    self.add("DATASET", "MANIFEST_COVERAGE_COUNTS_MISMATCH", "DATASET_MANIFEST",
                             manifest_id, scope_path + "/coverage_counts",
                             "Manifest CoverageScope counts do not match the referenced Coverage Ledger contents.")

                slots = ledger.get("expected_slots", [])
                slot_ids = [item.get("expected_slot_id") for item in slots]
                if len(slot_ids) != len(set(slot_ids)):
                    self.add("DATASET", "DUPLICATE_EXPECTED_SLOT_ID", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path,
                             "Expected slot IDs must be unique within a ledger.")
                admitted_slots = [item for item in slots if item.get("disposition") == "ADMITTED_REVISION"]
                selected_entries = [
                    item for item in entries
                    if item.get("selection_disposition") == "SELECTED"
                    and item.get("source_feed_id") == scope.get("source_feed_id")
                    and item.get("instrument_id") == scope.get("instrument_id")
                    and item.get("timeframe") == scope.get("timeframe")
                    and scope.get("market_time_start") <= item.get("bar_open_time", "")
                    and item.get("bar_open_time", "") < scope.get("market_time_end")
                ]
                slot_revision_ids = [item.get("candle_revision_id") for item in admitted_slots]
                selected_revision_ids = [item.get("candle_revision_id") for item in selected_entries]
                if len(slot_revision_ids) != len(set(slot_revision_ids)):
                    self.add("DATASET", "DUPLICATE_ADMITTED_SLOT_REVISION", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path,
                             "An admitted candle revision is assigned to more than one expected slot.")
                if len(selected_revision_ids) != len(set(selected_revision_ids)):
                    self.add("DATASET", "DUPLICATE_SELECTED_REVISION", "SOURCE_REVISION_INDEX",
                             str(index_record.get("index_id", "")), scope_path,
                             "A selected candle revision appears more than once in the index.")
                slot_by_revision = {item.get("candle_revision_id"): item for item in admitted_slots}
                for slot_position, slot in enumerate(admitted_slots):
                    revision_id = slot.get("candle_revision_id")
                    matches = [item for item in selected_entries if item.get("candle_revision_id") == revision_id]
                    if len(matches) != 1:
                        self.add("DATASET", "ADMITTED_SLOT_REVISION_NOT_UNIQUE", "COVERAGE_LEDGER",
                                 str(ledger.get("ledger_id", "")), f"{scope_path}/expected_slots/{slot_position}",
                                 "An ADMITTED_REVISION slot must map to exactly one selected revision index entry.")
                        continue
                    entry = matches[0]
                    if entry.get("bar_open_time") != slot.get("bar_open_time") or entry.get("bar_close_time") != slot.get("bar_close_time"):
                        self.add("DATASET", "SLOT_REVISION_TIME_MISMATCH", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"{scope_path}/expected_slots/{slot_position}",
                                 "Expected slot and selected revision have different bar-open or bar-close times.")
                for entry_position, entry in enumerate(selected_entries):
                    revision_id = entry.get("candle_revision_id")
                    if revision_id not in slot_by_revision:
                        self.add("DATASET", "ORPHAN_SELECTED_REVISION", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}",
                                 "Selected revision does not map to an ADMITTED_REVISION slot in this scope.")
                    open_time = _parse_utc(entry.get("bar_open_time"))
                    close_time = _parse_utc(entry.get("bar_close_time"))
                    start_time = _parse_utc(scope.get("market_time_start"))
                    end_time = _parse_utc(scope.get("market_time_end"))
                    if None in (open_time, close_time, start_time, end_time) or not (start_time <= open_time < end_time and open_time < close_time <= end_time):
                        self.add("DATASET", "SELECTED_REVISION_OUTSIDE_SCOPE", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}",
                                 "Selected revision bar interval is not contained by the exact Manifest scope.")
                    if entry.get("availability_basis") == "UNKNOWN":
                        self.add("DATASET", "SELECTED_REVISION_AVAILABILITY_UNKNOWN", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}/availability_basis",
                                 "UNKNOWN availability cannot support a selected point-in-time revision.")
                    availability = _parse_utc(entry.get("availability_time"))
                    if availability is None or availability > cutoff:
                        self.add("DATASET", "SELECTED_REVISION_AFTER_CUTOFF", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}/availability_time",
                                 "Selected revision availability is missing or later than the Manifest evaluation cutoff.")
                    if _canonical(entry.get("calendar_artifact_ref", {})) not in {
                        _canonical(item) for item in scope.get("calendar_artifact_refs", [])
                    }:
                        self.add("DATASET", "REVISION_CALENDAR_SCOPE_MISMATCH", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}/calendar_artifact_ref",
                                 "Selected revision calendar reference is not declared by its exact scope.")
                    if _canonical(entry.get("instrument_specification_artifact_ref", {})) not in {
                        _canonical(item) for item in scope.get("instrument_specification_artifact_refs", [])
                    }:
                        self.add("DATASET", "REVISION_INSTRUMENT_SPEC_SCOPE_MISMATCH", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}/instrument_specification_artifact_ref",
                                 "Selected revision instrument specification is not declared by its exact scope.")
                    calendar_artifact = self.resolve_registry_reference(entry.get("calendar_artifact_ref", {}),
                        f"/source_revision_indexes/entries/{entry_position}/calendar_artifact_ref")
                    if calendar_artifact is not None:
                        self._validate_artifact_effective_scope(calendar_artifact, entry.get("bar_open_time", ""),
                            str(entry.get("source_feed_id", "")), str(entry.get("instrument_id", "")),
                            str(entry.get("timeframe", "")), f"/source_revision_indexes/entries/{entry_position}/calendar_artifact_ref")
                    instrument_artifact = self.resolve_registry_reference(entry.get("instrument_specification_artifact_ref", {}),
                        f"/source_revision_indexes/entries/{entry_position}/instrument_specification_artifact_ref")
                    if instrument_artifact is not None:
                        self._validate_artifact_effective_scope(instrument_artifact, entry.get("bar_open_time", ""),
                            str(entry.get("source_feed_id", "")), str(entry.get("instrument_id", "")),
                            str(entry.get("timeframe", "")), f"/source_revision_indexes/entries/{entry_position}/instrument_specification_artifact_ref")
                    admission_ref = entry.get("source_admission_ref")
                    if not isinstance(admission_ref, dict):
                        self.add("DATASET", "SELECTED_REVISION_ADMISSION_REF_MISSING", "SOURCE_REVISION_INDEX",
                                 str(index_record.get("index_id", "")), f"/source_revision_indexes/entries/{entry_position}/source_admission_ref",
                                 "Selected revision requires an exact Source Admission Assessment reference.", "BLOCKER")
                    else:
                        self.resolve_content_reference(admission_ref, f"/source_revision_indexes/entries/{entry_position}/source_admission_ref")

                if ledger.get("source_data_status") == "COMPLETE" and (
                    computed["missing_count"] or computed["unavailable_count"]
                    or computed["quarantined_count"] or computed["unresolved_count"]
                    or computed["admitted_revision_count"] != computed["expected_slot_count"]
                ):
                    self.add("DATASET", "FALSE_SOURCE_DATA_COMPLETENESS", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path + "/source_data_status",
                             "Ledger declares COMPLETE while its slot dispositions include unresolved or non-admitted slots.")
                if ledger.get("accounting_status") == "COMPLETE" and computed["unresolved_non_trading_interval_count"]:
                    self.add("DATASET", "FALSE_COVERAGE_ACCOUNTING_COMPLETENESS", "COVERAGE_LEDGER",
                             str(ledger.get("ledger_id", "")), scope_path + "/accounting_status",
                             "Ledger declares accounting COMPLETE with unresolved non-trading intervals.")

    def _validate_admission_record(self, admission: dict[str, Any], manifest: dict[str, Any],
                                    index_record: dict[str, Any], scope: dict[str, Any],
                                    entry: dict[str, Any], path: str) -> None:
        assessment_id = str(admission.get("assessment_id", ""))
        if admission.get("decision") != "ADMITTED":
            self.add("SOURCE", "SELECTED_REVISION_NOT_ADMITTED", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/decision", "A selected revision must resolve to an ADMITTED assessment.", "BLOCKER")
        if admission.get("source_feed_id") != entry.get("source_feed_id") or admission.get("instrument_id") != entry.get("instrument_id") or admission.get("timeframe") != entry.get("timeframe"):
            self.add("SOURCE", "ADMISSION_SCOPE_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id, path,
                     "Admission feed, instrument or timeframe differs from its selected revision index entry.")
        if admission.get("source_lineage_id") != entry.get("source_lineage_id"):
            self.add("SOURCE", "ADMISSION_SOURCE_LINEAGE_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id, path,
                     "Admission source_lineage_id differs from the selected revision index entry.")
        if admission.get("evaluation_cutoff") != manifest.get("evaluation_cutoff"):
            self.add("SOURCE", "ADMISSION_CUTOFF_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/evaluation_cutoff", "Admission evaluation cutoff must equal the owning Manifest cutoff.")

        profile_ref = admission.get("source_capability_profile_ref", {})
        profile = self.resolve_profile_reference(profile_ref, path + "/source_capability_profile_ref")
        calendar_artifact = self.resolve_registry_reference(admission.get("calendar_artifact_ref", {}), path + "/calendar_artifact_ref")
        instrument_specification = self.resolve_registry_reference(admission.get("instrument_specification_artifact_ref", {}), path + "/instrument_specification_artifact_ref")
        self._validate_policy_effective(admission.get("source_admission_policy_ref", {}), admission.get("evaluation_cutoff", ""), path + "/source_admission_policy_ref")
        if admission.get("source_admission_policy_ref", {}).get("policy_family") != "SOURCE_ADMISSION":
            self.add("SOURCE", "SOURCE_ADMISSION_POLICY_FAMILY_INVALID", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/source_admission_policy_ref", "Source admission requires a SOURCE_ADMISSION policy.")
        if admission.get("calendar_artifact_ref") != entry.get("calendar_artifact_ref"):
            self.add("SOURCE", "ADMISSION_CALENDAR_REFERENCE_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/calendar_artifact_ref", "Admission and selected revision must use the same exact Calendar Artifact.")
        if admission.get("instrument_specification_artifact_ref") != entry.get("instrument_specification_artifact_ref"):
            self.add("SOURCE", "ADMISSION_INSTRUMENT_SPEC_REFERENCE_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/instrument_specification_artifact_ref", "Admission and selected revision must use the same exact Instrument Specification.")
        if profile is not None:
            if profile.get("source_feed_id") != admission.get("source_feed_id"):
                self.add("SOURCE", "CAPABILITY_PROFILE_SCOPE_MISMATCH", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile does not match the admission source feed.")
            if admission.get("timeframe") not in profile.get("supported_timeframes", []):
                self.add("SOURCE", "CAPABILITY_PROFILE_TIMEFRAME_UNSUPPORTED", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile does not declare support for the admitted timeframe.")
            applicability = profile.get("applicability_scope", {})
            if applicability.get("source_feed_id") and applicability.get("source_feed_id") != admission.get("source_feed_id"):
                self.add("SOURCE", "CAPABILITY_PROFILE_FEED_SCOPE_MISMATCH", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile applicability scope excludes this source feed.")
            if applicability.get("source_feed_ids") and admission.get("source_feed_id") not in applicability.get("source_feed_ids", []):
                self.add("SOURCE", "CAPABILITY_PROFILE_FEED_SCOPE_MISMATCH", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile applicability scope excludes this source feed.")
            if applicability.get("instrument_ids") and admission.get("instrument_id") not in applicability.get("instrument_ids", []):
                self.add("SOURCE", "CAPABILITY_PROFILE_INSTRUMENT_SCOPE_MISMATCH", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile applicability scope excludes this instrument.")
            if applicability.get("timeframes") and admission.get("timeframe") not in applicability.get("timeframes", []):
                self.add("SOURCE", "CAPABILITY_PROFILE_TIMEFRAME_SCOPE_MISMATCH", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_capability_profile_ref",
                         "Capability profile applicability scope excludes this timeframe.")
            if admission.get("source_finality_class") not in profile.get("finality_evidence_classes", []):
                self.add("SOURCE", "CAPABILITY_PROFILE_FINALITY_UNSUPPORTED", "SOURCE_CAPABILITY_PROFILE",
                         str(profile.get("profile_id", "")), path + "/source_finality_class",
                         "Capability profile does not declare the finality evidence class used by admission.")

        observation_targets = []
        for observation_position, observation_ref in enumerate(admission.get("observation_refs", [])):
            observation = self.resolve_content_reference(observation_ref, f"{path}/observation_refs/{observation_position}")
            if observation is None:
                continue
            observation_targets.append(observation)
            for field in ("source_feed_id", "instrument_id", "timeframe", "bar_key"):
                if observation.get(field) != admission.get(field):
                    self.add("SOURCE", "OBSERVATION_ADMISSION_SCOPE_MISMATCH", "SOURCE_OBSERVATION",
                             str(observation.get("observation_id", "")), f"{path}/observation_refs/{observation_position}/{field}",
                             f"Observation and admission differ on {field}.")
            if observation.get("source_capability_profile_ref") != profile_ref:
                self.add("SOURCE", "OBSERVATION_PROFILE_REFERENCE_MISMATCH", "SOURCE_OBSERVATION",
                         str(observation.get("observation_id", "")), f"{path}/observation_refs/{observation_position}/source_capability_profile_ref",
                         "Observation and admission do not reference the same exact capability profile.")
            if profile is not None and (
                observation.get("source_adapter_id") != profile.get("source_adapter_id")
                or observation.get("source_adapter_version") != profile.get("source_adapter_version")
            ):
                self.add("SOURCE", "OBSERVATION_CAPABILITY_ADAPTER_MISMATCH", "SOURCE_OBSERVATION",
                         str(observation.get("observation_id", "")), f"{path}/observation_refs/{observation_position}",
                         "Observation adapter identity differs from the resolved Source Capability Profile.")

        revision_ref = admission.get("source_revision_ref", {})
        revision_event = self.resolve_event_reference(revision_ref, str(manifest.get("dataset_lineage_id", "")),
                                                      path=path + "/source_revision_ref")
        if revision_event is not None:
            payload = revision_event.get("payload", {})
            envelope = revision_event.get("envelope", {})
            if envelope.get("source_lineage_id") != admission.get("source_lineage_id"):
                self.add("SOURCE", "SOURCE_REVISION_LINEAGE_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/source_revision_ref",
                         "Source Candle Revision event has a different source lineage.")
            checks = {
                "source_feed_id": admission.get("source_feed_id"),
                "timeframe": admission.get("timeframe"),
                "bar_open_time": entry.get("bar_open_time"),
                "bar_close_time": entry.get("bar_close_time"),
            }
            for field, expected in checks.items():
                if payload.get(field) != expected:
                    self.add("SOURCE", "SOURCE_REVISION_ADMISSION_MISMATCH", "SOURCE_CANDLE_REVISION",
                             str(revision_ref.get("record_id", "")), path + "/source_revision_ref",
                             f"Source revision and admission/index entry differ on {field}.")
            instrument = payload.get("instrument", {})
            if instrument.get("instrument_id") != admission.get("instrument_id"):
                self.add("SOURCE", "SOURCE_REVISION_INSTRUMENT_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/source_revision_ref",
                         "Source revision instrument_id differs from admission.")
            calendar_reference = payload.get("calendar_reference", {})
            if calendar_artifact is not None and (
                calendar_reference.get("calendar_id") != calendar_artifact.get("artifact_id")
                or calendar_reference.get("calendar_version") != calendar_artifact.get("artifact_version")
            ):
                self.add("SOURCE", "SOURCE_REVISION_CALENDAR_REFERENCE_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/source_revision_ref/calendar_reference",
                         "Source revision must identify the exact Calendar Artifact version used by admission.")
            specification_snapshot = payload.get("instrument_specification_snapshot", {})
            specification_body = (instrument_specification or {}).get("artifact_body", {})
            if instrument_specification is not None and (
                specification_snapshot.get("specification_version") != specification_body.get("specification_version")
                or specification_snapshot.get("tick_size") != specification_body.get("tick_size")
            ):
                self.add("SOURCE", "SOURCE_REVISION_INSTRUMENT_SPECIFICATION_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/source_revision_ref/instrument_specification_snapshot",
                         "Source revision must preserve the exact historical Instrument Specification version and tick size.")
            if (payload.get("candle_revision_id") != entry.get("candle_revision_id")
                or payload.get("content_hash") != entry.get("content_hash")
                or not _revision_identity_matches(payload.get("source_revision_identity"), entry.get("source_revision_identity"), profile)):
                self.add("SOURCE", "SOURCE_REVISION_IDENTITY_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/source_revision_ref",
                         "Source revision ID, source revision identity or candle content hash differs from the selected index entry.")
            if envelope.get("availability_basis") != admission.get("availability_basis"):
                self.add("SOURCE", "SOURCE_REVISION_AVAILABILITY_BASIS_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/availability_basis",
                         "Source revision event and admission availability bases differ.")
            if envelope.get("availability_time") != admission.get("availability_time"):
                self.add("SOURCE", "SOURCE_REVISION_AVAILABILITY_TIME_MISMATCH", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/availability_time",
                         "Source revision event and admission availability times differ.")
            observation_ids = {str(item.get("observation_id", "")) for item in observation_targets}
            if payload.get("source_observation_id") not in observation_ids:
                self.add("SOURCE", "SOURCE_REVISION_OBSERVATION_LINK_MISSING", "SOURCE_CANDLE_REVISION",
                         str(revision_ref.get("record_id", "")), path + "/observation_refs",
                         "Source revision source_observation_id is not among the exact admitted observation references.")

        if admission.get("availability_basis") != entry.get("availability_basis") or admission.get("availability_time") != entry.get("availability_time"):
            self.add("SOURCE", "ADMISSION_INDEX_AVAILABILITY_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path, "Admission availability basis/time differs from its selected Revision Index entry.")

        basis = admission.get("availability_basis")
        if basis == "OBSERVED_RECEIPT":
            receipt_ref = admission.get("receipt_evidence_ref", {})
            receipt = self.resolve_content_reference(receipt_ref, path + "/receipt_evidence_ref")
            if receipt is None or receipt not in observation_targets:
                self.add("SOURCE", "RECEIPT_OBSERVATION_NOT_IN_ADMISSION_SET", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                         path + "/receipt_evidence_ref", "Receipt evidence must resolve to one of this admission's exact observation references.")
            elif not receipt.get("observed_receipt_time") or receipt.get("observed_receipt_time") != admission.get("availability_time"):
                self.add("SOURCE", "OBSERVED_RECEIPT_TIME_MISMATCH", "SOURCE_OBSERVATION",
                         str(receipt.get("observation_id", "")), path + "/availability_time",
                         "OBSERVED_RECEIPT availability_time must equal the exact observation's observed_receipt_time.")
        elif basis == "SIMULATED_BAR_CLOSE":
            policy_ref = admission.get("availability_assumption_policy_ref", {})
            policy = self.resolve_policy_reference(policy_ref, path + "/availability_assumption_policy_ref")
            self._validate_policy_effective(policy_ref, admission.get("evaluation_cutoff", ""), path + "/availability_assumption_policy_ref")
            if policy_ref.get("policy_family") != "AVAILABILITY_ASSUMPTION":
                self.add("SOURCE", "AVAILABILITY_ASSUMPTION_POLICY_FAMILY_INVALID", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                         path + "/availability_assumption_policy_ref", "SIMULATED_BAR_CLOSE requires an AVAILABILITY_ASSUMPTION policy.")
            if revision_event is not None and admission.get("availability_time") != revision_event.get("payload", {}).get("bar_close_time"):
                self.add("SOURCE", "SIMULATED_AVAILABILITY_NOT_BAR_CLOSE", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                         path + "/availability_time", "SIMULATED_BAR_CLOSE availability must equal the source bar close time.")
        elif basis == "UNKNOWN" and admission.get("decision") == "ADMITTED":
            self.add("SOURCE", "UNKNOWN_AVAILABILITY_ADMITTED", "SOURCE_ADMISSION_ASSESSMENT", assessment_id,
                     path + "/availability_basis", "UNKNOWN availability cannot be admitted.")

        if admission.get("decision") == "ADMITTED":
            if admission.get("market_bar_closure_outcome") != "CLOSED" or admission.get("finality_outcome") != "FINALITY_ESTABLISHED" or basis == "UNKNOWN":
                self.add("SOURCE", "ADMISSION_FINALITY_GATE_FAILED", "SOURCE_ADMISSION_ASSESSMENT", assessment_id, path,
                         "ADMITTED requires CLOSED bar, FINALITY_ESTABLISHED and non-UNKNOWN availability.")
        if admission.get("source_finality_class") == "UNPROVEN" and admission.get("finality_outcome") == "FINALITY_ESTABLISHED":
            self.add("SOURCE", "UNPROVEN_FINALITY_CANNOT_BE_ESTABLISHED", "SOURCE_ADMISSION_ASSESSMENT", assessment_id, path,
                     "UNPROVEN source finality cannot produce FINALITY_ESTABLISHED.")
        if admission.get("source_finality_class") == "CONFLICTED" and admission.get("finality_outcome") != "FINALITY_CONFLICTED":
            self.add("SOURCE", "CONFLICTED_FINALITY_OUTCOME_MISMATCH", "SOURCE_ADMISSION_ASSESSMENT", assessment_id, path,
                     "CONFLICTED source finality requires FINALITY_CONFLICTED.")

        sync_ref = admission.get("synchronization_assessment_ref", {})
        sync = self.resolve_unhashed_record_reference(sync_ref, path + "/synchronization_assessment_ref")
        if sync is not None:
            if sync.get("source_feed_id") != manifest.get("source_feed_id") or sync.get("instrument_id") != entry.get("instrument_id") or sync.get("timeframe") != entry.get("timeframe"):
                self.add("SOURCE", "SYNCHRONIZATION_SCOPE_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref",
                         "Synchronization assessment does not match the selected dataset scope.")
            snapshot_ref = sync.get("source_revision_snapshot_ref", {})
            manifest_index_ref = manifest.get("source_revision_index_ref", {})
            if any(snapshot_ref.get(key) != manifest_index_ref.get(key) for key in ("index_id", "index_version", "content_hash")):
                self.add("SOURCE", "SYNCHRONIZATION_INDEX_REFERENCE_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/source_revision_snapshot_ref",
                         "Synchronization assessment must reference the exact Manifest Source Revision Index.")
            requested = sync.get("requested_range", {})
            if requested.get("market_time_start", "") > scope.get("market_time_start", "") or requested.get("market_time_end", "") < scope.get("market_time_end", ""):
                self.add("SOURCE", "SYNCHRONIZATION_RANGE_DOES_NOT_COVER_SCOPE", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/requested_range",
                         "Synchronization requested range does not contain the complete exact Manifest scope.")
            if sync.get("source_capability_profile_ref") != profile_ref:
                self.add("SOURCE", "SYNCHRONIZATION_PROFILE_REFERENCE_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/source_capability_profile_ref",
                         "Synchronization and admission do not reference the same exact capability profile.")
            if sync.get("source_adapter_id") != (profile or {}).get("source_adapter_id") or sync.get("source_adapter_version") != (profile or {}).get("source_adapter_version"):
                self.add("SOURCE", "SYNCHRONIZATION_ADAPTER_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref",
                         "Synchronization adapter identity differs from the resolved capability profile.")
            if sync.get("calendar_artifact_ref") != admission.get("calendar_artifact_ref"):
                self.add("SOURCE", "SYNCHRONIZATION_CALENDAR_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/calendar_artifact_ref",
                         "Synchronization and admission must use the same exact Calendar Artifact.")
            observation_attempts = {str(item.get("acquisition_attempt_id", "")) for item in observation_targets}
            if not observation_attempts.issubset(set(sync.get("acquisition_attempt_refs", []))):
                self.add("SOURCE", "SYNCHRONIZATION_ATTEMPT_LINK_MISSING", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/acquisition_attempt_refs",
                         "Synchronization record does not include every acquisition attempt used by this admission.")
            if sync.get("readiness_outcome") != "READY_FOR_SCOPE" or sync.get("missing_ranges"):
                self.add("SOURCE", "SYNCHRONIZATION_NOT_READY_FOR_SELECTED_REVISION", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref/readiness_outcome",
                         "Selected revision requires READY_FOR_SCOPE synchronization with no missing ranges.", "BLOCKER")
            if sync.get("readiness_outcome") == "READY_FOR_SCOPE" and sync.get("expected_count") != sync.get("returned_count"):
                self.add("SOURCE", "SYNCHRONIZATION_READY_COUNT_MISMATCH", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref",
                         "READY_FOR_SCOPE requires expected_count to equal returned_count.")
            manifest_sync_refs = manifest.get("synchronization_evidence_refs", [])
            matching_sync_refs = [
                item for item in manifest_sync_refs
                if item.get("record_type") == "SOURCE_SYNCHRONIZATION_ASSESSMENT"
                and item.get("record_id") == sync.get("assessment_id")
                and item.get("content_hash") == sync.get("content_hash")
            ]
            if len(matching_sync_refs) != 1:
                self.add("SOURCE", "SYNCHRONIZATION_NOT_DECLARED_BY_MANIFEST", "SOURCE_SYNCHRONIZATION_ASSESSMENT",
                         str(sync.get("assessment_id", "")), path + "/synchronization_assessment_ref",
                         "Exact synchronization evidence must be declared by the owning Dataset Manifest.")

    def validate_source_evidence(self) -> None:
        visited: dict[tuple[str, str], str] = {}
        for manifest_position, manifest in enumerate(self.bundle.get("dataset_manifests", [])):
            if not isinstance(manifest, dict):
                continue
            manifest_identity = _record_identity("dataset_manifests", manifest)
            if self.index.get(manifest_identity) is not manifest:
                continue
            index_ref = manifest.get("source_revision_index_ref", {})
            index_record = self.resolve("SOURCE_REVISION_INDEX", str(index_ref.get("index_id", "")),
                                        str(index_ref.get("index_version", "")), str(index_ref.get("content_hash", "")),
                                        f"/dataset_manifests/{manifest_position}/source_revision_index_ref")
            if index_record is None:
                continue
            for scope_position, scope in enumerate(manifest.get("coverage_scopes", [])):
                scope_start = scope.get("market_time_start", "")
                scope_end = scope.get("market_time_end", "")
                for entry_position, entry in enumerate(index_record.get("entries", [])):
                    if entry.get("selection_disposition") != "SELECTED":
                        continue
                    if not (entry.get("source_feed_id") == scope.get("source_feed_id") and entry.get("instrument_id") == scope.get("instrument_id") and entry.get("timeframe") == scope.get("timeframe") and scope_start <= entry.get("bar_open_time", "") < scope_end):
                        continue
                    admission_ref = entry.get("source_admission_ref", {})
                    admission = self.resolve_content_reference(admission_ref,
                        f"/source_revision_indexes/entries/{entry_position}/source_admission_ref")
                    if admission is None:
                        continue
                    pair = (str(admission.get("assessment_id", "")), str(manifest.get("manifest_id", "")))
                    revision_id = str(entry.get("candle_revision_id", ""))
                    if pair in visited:
                        if visited[pair] != revision_id:
                            self.add("SOURCE", "ADMISSION_ASSESSMENT_REUSED_ACROSS_REVISIONS", "SOURCE_ADMISSION_ASSESSMENT",
                                     pair[0], f"/source_revision_indexes/entries/{entry_position}/source_admission_ref",
                                     "One Source Admission Assessment cannot admit multiple distinct candle revisions.")
                        continue
                    visited[pair] = revision_id
                    self._validate_admission_record(admission, manifest, index_record, scope, entry,
                        f"/source_admission_assessments/{admission.get('assessment_id', '')}")

    def _resolve_context_component(self, reference: dict[str, Any], dataset_lineage_id: str, path: str) -> dict[str, Any] | None:
        if "artifact_type" in reference:
            return self.resolve_registry_reference(reference, path)
        if "policy_id" in reference:
            return self.resolve_policy_reference(reference, path)
        if "contract_id" in reference:
            return self.resolve_contract_reference(reference, path)
        if "manifest_id" in reference:
            return self.resolve("DATASET_MANIFEST", str(reference.get("manifest_id", "")),
                                str(reference.get("manifest_version", "")), str(reference.get("content_hash", "")), path)
        if "index_id" in reference:
            return self.resolve("SOURCE_REVISION_INDEX", str(reference.get("index_id", "")),
                                str(reference.get("index_version", "")), str(reference.get("content_hash", "")), path)
        if "ledger_id" in reference:
            return self.resolve("COVERAGE_LEDGER", str(reference.get("ledger_id", "")),
                                str(reference.get("ledger_version", "")), str(reference.get("content_hash", "")), path)
        if "profile_id" in reference:
            return self.resolve_profile_reference(reference, path)
        if "record_type" in reference and "hash_recipe_version" in reference:
            return self.resolve_content_reference(reference, path)
        if "record_type" in reference and "record_id" in reference:
            rp06_types = {
                "LIFECYCLE_TRANSITION", "FRESHNESS_ASSESSMENT", "CONSUMER_ELIGIBILITY_DECISION",
                "DEPENDENCY_EDGE_RECORDED", "INVALIDATION_RECORDED", "REEVALUATION_RECORDED", "REPLAY_MANIFEST",
            }
            return self.resolve_event_reference(
                reference, dataset_lineage_id,
                exact_event_id=str(reference.get("record_type", "")) in rp06_types,
                path=path,
            )
        self.add("CONTEXT", "CONTEXT_COMPONENT_REFERENCE_TYPE_UNSUPPORTED", "validation_contexts", "", path,
                 "Context component reference does not match any approved typed reference family.", "BLOCKER")
        return None

    def _reference_set(self, values: list[dict[str, Any]]) -> set[str]:
        return {_canonical(item) for item in values}

    def _resolve_typed_event(self, dataset_lineage_id: str, event_type: str, payload_id: str, path: str) -> dict[str, Any] | None:
        return self.resolve_event_reference(
            {"record_type": event_type, "record_id": payload_id},
            dataset_lineage_id, exact_event_id=False, path=path,
        )

    def _event_available_by(self, event: dict[str, Any], cutoff_text: str, path: str) -> bool:
        available = _parse_utc(event.get("envelope", {}).get("availability_time"))
        cutoff = _parse_utc(cutoff_text)
        if available is None or cutoff is None or available > cutoff:
            self.add("PROTECTED", "DOMAIN_EVENT_NOT_AVAILABLE_BY_CUTOFF", "domain_events",
                     str(event.get("envelope", {}).get("event_id", "")), path,
                     "Domain event availability must be known and no later than the exact evaluation cutoff.")
            return False
        return True

    def _resolve_snapshot(self, dataset_lineage_id: str, snapshot_id: str, path: str) -> tuple[dict[str, Any], dict[str, Any]] | None:
        event = self._resolve_typed_event(dataset_lineage_id, "STRUCTURAL_TRANSITION_SNAPSHOT", snapshot_id, path)
        if event is None:
            return None
        return event, event.get("payload", {})

    def _validate_protected_swing(self, dataset_lineage_id: str, instrument_id: str, timeframe: str,
                                  direction: str, protected_level_id: str, protection_epoch_id: str,
                                  cutoff: str, path: str) -> dict[str, Any] | None:
        if not protected_level_id or not protection_epoch_id:
            self.add("PROTECTED", "ACTIVE_PROTECTED_LEVEL_IDENTITY_INCOMPLETE", "STRUCTURAL_TRANSITION_SNAPSHOT",
                     protected_level_id, path, "An active ProtectedLevel requires exact Swing ID and protection epoch.", "BLOCKER")
            return None
        swing_event = self._resolve_typed_event(dataset_lineage_id, "SWING_CONFIRMATION", protected_level_id, path)
        if swing_event is None:
            return None
        swing = swing_event.get("payload", {})
        expected_swing_type = "SWING_HIGH" if direction == "BEARISH" else "SWING_LOW" if direction == "BULLISH" else None
        if expected_swing_type is None or swing.get("swing_type") != expected_swing_type:
            self.add("PROTECTED", "PROTECTED_SWING_POLARITY_MISMATCH", "SWING_CONFIRMATION", protected_level_id, path,
                     "Active ProtectedLevel polarity must match the exact structural direction.")
        if swing.get("swing_id") != protected_level_id:
            self.add("PROTECTED", "PROTECTED_LEVEL_SWING_ALIAS_MISMATCH", "SWING_CONFIRMATION", protected_level_id, path,
                     "ProtectedLevelId must be the exact SwingId string alias.")
        if swing.get("instrument", {}).get("instrument_id") != instrument_id or swing.get("timeframe") != timeframe:
            self.add("PROTECTED", "PROTECTED_SWING_SCOPE_MISMATCH", "SWING_CONFIRMATION", protected_level_id, path,
                     "Protected Swing instrument/timeframe differs from the active StructuralTransitionSnapshot.")
        cutoff_dt = _parse_utc(cutoff)
        pivot_dt = _parse_utc(swing.get("pivot_time"))
        confirmation_dt = _parse_utc(swing.get("confirmation_time"))
        if cutoff_dt is None or pivot_dt is None or confirmation_dt is None or pivot_dt > cutoff_dt or confirmation_dt > cutoff_dt:
            self.add("PROTECTED", "PROTECTED_SWING_AFTER_CUTOFF", "SWING_CONFIRMATION", protected_level_id, path,
                     "Protected Swing pivot and confirmation times must both be at or before the exact evaluation cutoff.")
        if pivot_dt is not None and confirmation_dt is not None and confirmation_dt < pivot_dt:
            self.add("PROTECTED", "PROTECTED_SWING_CONFIRMATION_PRECEDES_PIVOT", "SWING_CONFIRMATION", protected_level_id, path,
                     "Swing confirmation cannot precede its pivot time.")
        available_dt = _parse_utc(swing_event.get("envelope", {}).get("availability_time"))
        if available_dt is not None and confirmation_dt is not None and available_dt < confirmation_dt:
            self.add("PROTECTED", "PROTECTED_SWING_AVAILABLE_BEFORE_CONFIRMATION", "SWING_CONFIRMATION", protected_level_id, path,
                     "Swing event cannot be available before its confirmation time.")
        self._event_available_by(swing_event, cutoff, path)
        return swing_event

    def validate_protected_levels(self) -> None:
        for position, event in enumerate(self.bundle.get("domain_events", [])):
            if not isinstance(event, dict) or not isinstance(event.get("envelope"), dict) or not isinstance(event.get("payload"), dict):
                continue
            if _record_identity("domain_events", event) in self.invalid_record_keys:
                continue
            if event["envelope"].get("event_type") != "STRUCTURAL_TRANSITION_SNAPSHOT":
                continue
            envelope = event.get("envelope", {})
            payload = event.get("payload", {})
            dataset_id = str(envelope.get("dataset_lineage_id", ""))
            snapshot_id = str(payload.get("transition_snapshot_id", ""))
            direction = payload.get("structural_direction")
            active_id = payload.get("active_protected_level_id")
            cutoff = payload.get("evaluation_cutoff", "")
            if direction == "UNKNOWN":
                if active_id is not None or payload.get("protection_epoch_id") is not None or payload.get("directional_state_epoch_id") is not None:
                    self.add("PROTECTED", "UNKNOWN_SNAPSHOT_HAS_ACTIVE_PROTECTION", "STRUCTURAL_TRANSITION_SNAPSHOT", snapshot_id,
                             f"/domain_events/{position}/payload",
                             "UNKNOWN pending snapshot cannot expose active protection or epochs.")
                continue
            if direction in {"BULLISH", "BEARISH"}:
                instrument_id = str(payload.get("instrument", {}).get("instrument_id", ""))
                timeframe = str(payload.get("timeframe", ""))
                self._validate_protected_swing(dataset_id, instrument_id, timeframe, direction,
                    str(active_id or ""), str(payload.get("protection_epoch_id", "")), cutoff,
                    f"/domain_events/{position}/payload/active_protected_level_id")

        for position, event in enumerate(self.bundle.get("domain_events", [])):
            if not isinstance(event, dict) or not isinstance(event.get("envelope"), dict) or not isinstance(event.get("payload"), dict):
                continue
            if _record_identity("domain_events", event) in self.invalid_record_keys:
                continue
            event_type = event.get("envelope", {}).get("event_type")
            if event_type not in {"MSS_CANDIDATE", "MSS_ROLE_ACCEPTED"}:
                continue
            envelope = event.get("envelope", {})
            payload = event.get("payload", {})
            dataset_id = str(envelope.get("dataset_lineage_id", ""))
            path = f"/domain_events/{position}/payload"
            level_id = str(payload.get("protected_level_id", ""))
            swing_id = str(payload.get("protected_swing_id", ""))
            pre_id = str(payload.get("pre_transition_snapshot_id", ""))
            if level_id != swing_id:
                self.add("PROTECTED", "MSS_PROTECTED_LEVEL_SWING_ALIAS_MISMATCH", "domain_events",
                         str(envelope.get("event_id", "")), path,
                         "MSS protected_level_id must equal the exact protected_swing_id.")
            pre = self._resolve_snapshot(dataset_id, pre_id, path + "/pre_transition_snapshot_id")
            if pre is None:
                continue
            pre_event, pre_payload = pre
            if pre_payload.get("structural_direction") == "UNKNOWN":
                self.add("PROTECTED", "MSS_CANNOT_USE_UNKNOWN_PRE_SNAPSHOT", "domain_events",
                         str(envelope.get("event_id", "")), path + "/pre_transition_snapshot_id",
                         "Pending UNKNOWN protection cannot satisfy MSS acceptance.")
            expected_pre_direction = "BEARISH" if payload.get("direction") == "BULLISH" else "BULLISH"
            if pre_payload.get("structural_direction") != expected_pre_direction:
                self.add("PROTECTED", "MSS_PRE_DIRECTION_NOT_OPPOSITE", "domain_events",
                         str(envelope.get("event_id", "")), path + "/pre_transition_snapshot_id",
                         "MSS must reverse the exact opposite pre-transition structural direction.")
            self._event_available_by(pre_event, str(payload.get("evaluation_cutoff", "")), path + "/pre_transition_snapshot_id")
            if _parse_utc(pre_payload.get("evaluation_cutoff")) is None or _parse_utc(pre_payload.get("evaluation_cutoff")) > _parse_utc(payload.get("evaluation_cutoff")):
                self.add("PROTECTED", "MSS_PRE_SNAPSHOT_AFTER_CUTOFF", "domain_events",
                         str(envelope.get("event_id", "")), path + "/pre_transition_snapshot_id",
                         "MSS pre-transition snapshot evaluation cutoff cannot be later than MSS evaluation cutoff.")
            if pre_payload.get("active_protected_level_id") != level_id or pre_payload.get("protection_epoch_id") != payload.get("protection_epoch_id"):
                self.add("PROTECTED", "MSS_PRE_SNAPSHOT_PROTECTION_MISMATCH", "domain_events",
                         str(envelope.get("event_id", "")), path,
                         "MSS level and protection epoch must match the exact pre-transition snapshot.")
            instrument_id = str(pre_payload.get("instrument", {}).get("instrument_id", ""))
            timeframe = str(pre_payload.get("timeframe", ""))
            protected_swing_event = self._validate_protected_swing(dataset_id, instrument_id, timeframe,
                str(pre_payload.get("structural_direction", "")), level_id,
                str(payload.get("protection_epoch_id", "")), str(payload.get("evaluation_cutoff", "")),
                path + "/protected_level_id")
            self._event_available_by(event, str(payload.get("evaluation_cutoff", "")), path)
            self._validate_policy_effective(payload.get("mss_policy_ref", {}),
                str(payload.get("evaluation_cutoff", "")), path + "/mss_policy_ref", "PROTECTED_LEVEL_SELECTOR")
            break_event_id = str(payload.get("source_structural_break_event_id", ""))
            break_event = self.by_event_id.get(break_event_id)
            if (break_event is None
                or break_event.get("envelope", {}).get("event_type") != "STRUCTURAL_BREAK"
                or break_event.get("envelope", {}).get("dataset_lineage_id") != dataset_id):
                self.add("PROTECTED", "MSS_SOURCE_BREAK_NOT_RESOLVED", "STRUCTURAL_BREAK", break_event_id,
                         path + "/source_structural_break_event_id",
                         "MSS candidate/accepted role must reference the exact StructuralBreak event.", "BLOCKER")
            else:
                break_payload = break_event.get("payload", {})
                self._event_available_by(break_event, str(payload.get("evaluation_cutoff", "")), path + "/source_structural_break_event_id")
                expected_level_type = "SWING_HIGH" if expected_pre_direction == "BEARISH" else "SWING_LOW"
                if (break_payload.get("source_level_id") != level_id
                    or break_payload.get("source_swing_id") != swing_id
                    or break_payload.get("source_level_type") != expected_level_type
                    or break_payload.get("break_direction") != payload.get("direction")
                    or break_payload.get("instrument", {}).get("instrument_id") != instrument_id
                    or break_payload.get("timeframe") != timeframe
                    or break_payload.get("break_candle_revision_id") != payload.get("break_candle_revision_id")):
                    self.add("PROTECTED", "MSS_SOURCE_BREAK_PROTECTED_LEVEL_MISMATCH", "STRUCTURAL_BREAK", break_event_id,
                             path + "/source_structural_break_event_id",
                             "StructuralBreak source level/swing/candle does not match the exact MSS evidence.")
                break_close_dt = _parse_utc(break_payload.get("break_candle_close_time"))
                cutoff_dt = _parse_utc(payload.get("evaluation_cutoff"))
                swing_confirmation_dt = _parse_utc((protected_swing_event or {}).get("payload", {}).get("confirmation_time"))
                if (break_close_dt is None or cutoff_dt is None or break_close_dt > cutoff_dt
                    or swing_confirmation_dt is None or break_close_dt <= swing_confirmation_dt):
                    self.add("PROTECTED", "MSS_BREAK_NOT_AFTER_PROTECTED_SWING_CONFIRMATION", "STRUCTURAL_BREAK",
                             break_event_id, path + "/source_structural_break_event_id",
                             "MSS break must close strictly after the exact Protected Swing confirmation and no later than the evaluation cutoff.")
            if event_type == "MSS_ROLE_ACCEPTED":
                accepted = self._resolve_snapshot(dataset_id, str(payload.get("accepted_transition_snapshot_id", "")),
                                                  path + "/accepted_transition_snapshot_id")
                if accepted is not None:
                    accepted_event, accepted_payload = accepted
                    if accepted_payload.get("structural_direction") != payload.get("direction") or accepted_payload.get("transition_kind") != "REVERSAL":
                        self.add("PROTECTED", "MSS_ACCEPTED_TRANSITION_MISMATCH", "domain_events",
                                 str(envelope.get("event_id", "")), path + "/accepted_transition_snapshot_id",
                                 "Accepted MSS must link to a direction-matched REVERSAL transition snapshot.")
                    if accepted_payload.get("instrument", {}).get("instrument_id") != instrument_id or accepted_payload.get("timeframe") != timeframe:
                        self.add("PROTECTED", "MSS_ACCEPTED_SNAPSHOT_SCOPE_MISMATCH", "domain_events",
                                 str(envelope.get("event_id", "")), path + "/accepted_transition_snapshot_id",
                                 "Accepted MSS snapshot must preserve the exact instrument/timeframe scope.")
                    if (
                        accepted_payload.get("directional_state_epoch_id") == pre_payload.get("directional_state_epoch_id")
                        or accepted_payload.get("active_protected_level_id") == pre_payload.get("active_protected_level_id")
                        or accepted_payload.get("protection_epoch_id") == pre_payload.get("protection_epoch_id")
                    ):
                        self.add("PROTECTED", "MSS_ACCEPTED_REVERSAL_EPOCHS_NOT_ADVANCED", "STRUCTURAL_TRANSITION_SNAPSHOT",
                                 str(payload.get("accepted_transition_snapshot_id", "")), path + "/accepted_transition_snapshot_id",
                                 "An accepted reversal must advance directional_state_epoch_id and replace the active ProtectedLevel/protection_epoch_id.")
                    if (accepted_payload.get("previous_snapshot_id") != pre_id
                        or accepted_payload.get("controlling_break_event_id") != payload.get("source_structural_break_event_id")
                        or payload.get("source_structural_break_event_id") not in accepted_payload.get("source_break_event_ids", [])):
                        self.add("PROTECTED", "MSS_ACCEPTED_TRANSITION_LINEAGE_MISMATCH", "domain_events",
                                 str(envelope.get("event_id", "")), path + "/accepted_transition_snapshot_id",
                                 "Accepted transition must reference the exact pre-snapshot and controlling structural break.")
                    if accepted_payload.get("evaluation_cutoff") != payload.get("evaluation_cutoff"):
                        self.add("PROTECTED", "MSS_ACCEPTED_SNAPSHOT_CUTOFF_MISMATCH", "STRUCTURAL_TRANSITION_SNAPSHOT",
                                 str(payload.get("accepted_transition_snapshot_id", "")), path + "/accepted_transition_snapshot_id",
                                 "Accepted reversal snapshot evaluation cutoff must equal the MSS role cutoff.")
                    self._event_available_by(accepted_event, str(payload.get("evaluation_cutoff", "")), path)
                candidate = self._resolve_typed_event(dataset_id, "MSS_CANDIDATE",
                    str(payload.get("mss_candidate_id", "")), path + "/mss_candidate_id")
                if candidate is not None:
                    candidate_payload = candidate.get("payload", {})
                    for field in ("direction", "source_structural_break_event_id", "protected_level_id",
                                  "protected_swing_id", "protection_epoch_id", "pre_transition_snapshot_id",
                                  "break_candle_revision_id"):
                        if candidate_payload.get(field) != payload.get(field):
                            self.add("PROTECTED", "MSS_ACCEPTED_CANDIDATE_MISMATCH", "domain_events",
                                     str(envelope.get("event_id", "")), path + "/mss_candidate_id",
                                     f"Accepted MSS differs from its exact candidate on {field}.")

    def _context_dependency_ids(self, context: dict[str, Any], request: dict[str, Any],
                                manifest: dict[str, Any]) -> set[str]:
        """Collect immutable IDs belonging to one context's declared dependency closure."""
        identifiers: set[str] = set()
        reference_id_fields = {
            "context_id", "context_request_id", "manifest_id", "artifact_id", "policy_id",
            "index_id", "ledger_id", "observation_id", "profile_id", "assessment_id",
            "event_id", "record_id", "qualification_id", "sweep_id", "evidence_id",
            "fvg_id", "snapshot_id", "contract_id", "bundle_id", "source_revision_id",
            "revision_id", "source_candle_revision_id", "source_admission_id",
            "source_observation_id", "synchronization_assessment_id", "consumption_record_id",
            "swing_id", "structural_break_id", "mss_candidate_id", "mss_role_id",
            "bos_role_id", "cisd_event_id", "calendar_id", "instrument_specification_id",
            "transition_snapshot_id", "structural_transition_snapshot_id",
            "active_protected_level_id", "protected_level_id", "protected_swing_id",
            "continuation_swing_id", "source_swing_id", "source_level_id",
            "pre_transition_snapshot_id", "accepted_transition_snapshot_id",
            "previous_snapshot_id", "controlling_break_event_id", "consuming_event_id",
            "consumed_object_id", "source_structural_break_event_id", "source_break_event_ids",
            "break_candle_revision_id", "candle_revision_id", "source_candle_revision_id",
            "mss_event_id", "sweep_event_id", "displacement_evidence_id", "fvg_event_id",
            "htf_bias_snapshot_id", "lifecycle_transition_id", "lifecycle_event_id",
            "correction_event_id", "correction_event_ids", "source_event_id", "source_event_ids",
            "candidate_id", "expected_slot_id", "coverage_scope_id",
        }

        def visit(value: Any) -> None:
            if isinstance(value, dict):
                for key, item in value.items():
                    if key in reference_id_fields:
                        if isinstance(item, str) and item:
                            identifiers.add(item)
                        elif isinstance(item, list):
                            identifiers.update(child for child in item if isinstance(child, str) and child)
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)

        visit(context)
        visit(request)
        visit(manifest)

        referenced_bundle_ids = {
            str(reference.get("bundle_id", ""))
            for reference in request.get("source_event_bundle_refs", [])
            if isinstance(reference, dict) and reference.get("bundle_id")
        }
        if referenced_bundle_ids:
            # SOURCE_EVENT_BUNDLE v1.0.0 is a projection over these exact
            # top-level arrays, not a separate stored collection.
            for collection in (
                "domain_events", "cisd_events", "sweep_events",
                "displacement_evidence", "fvg_events", "htf_bias_snapshots",
            ):
                visit(self.bundle.get(collection, []))
        return identifiers

    def validate_contexts(self) -> None:
        request_use_counts: dict[str, int] = defaultdict(int)
        seen_context_deliveries: set[tuple[tuple[str, str, str], str]] = set()
        for context in self.bundle.get("validation_contexts", []):
            if not isinstance(context, dict):
                continue
            identity = _record_identity("validation_contexts", context)
            delivery_key = (identity, _canonical(context))
            if delivery_key in seen_context_deliveries:
                continue
            seen_context_deliveries.add(delivery_key)
            request_use_counts[str(context.get("context_request_id", ""))] += 1
        for request_position, request in enumerate(self.bundle.get("validation_context_requests", [])):
            if isinstance(request, dict):
                request_id = str(request.get("context_request_id", ""))
                if request_use_counts.get(request_id, 0) != 1:
                    self.add("CONTEXT", "CONTEXT_REQUEST_USE_COUNT_INVALID", "VALIDATION_CONTEXT_REQUEST", request_id,
                             f"/validation_context_requests/{request_position}",
                             "Each immutable Context Request must be consumed by exactly one sealed Validation Context.", "BLOCKER")
        for context_position, context in enumerate(self.bundle.get("validation_contexts", [])):
            if not isinstance(context, dict):
                continue
            context_identity = _record_identity("validation_contexts", context)
            if self.index.get(context_identity) is not context:
                continue
            context_id = str(context.get("context_id", ""))
            base = f"/validation_contexts/{context_position}"
            request_id = str(context.get("context_request_id", ""))
            context_finding_start = len(self.findings)
            request = self.resolve("VALIDATION_CONTEXT_REQUEST", request_id, "", None, base + "/context_request_id")
            if request is None:
                self.context_results.append({
                    "context_id": context_id,
                    "declared_status": context.get("context_status"),
                    "resolver_status": "VALIDATION_CONTEXT_BLOCKED",
                })
                continue
            request_manifest_ref = request.get("dataset_manifest_ref", {})
            context_manifest_ref = context.get("dataset_manifest_ref", {})
            if request_manifest_ref != context_manifest_ref:
                self.add("CONTEXT", "CONTEXT_REQUEST_MANIFEST_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/dataset_manifest_ref", "Context and request must reference the exact same manifest identity/version/hash.")
            manifest = self.resolve("DATASET_MANIFEST", str(context_manifest_ref.get("manifest_id", "")),
                                    str(context_manifest_ref.get("manifest_version", "")),
                                    str(context_manifest_ref.get("content_hash", "")), base + "/dataset_manifest_ref")
            if manifest is None:
                self.context_results.append({
                    "context_id": context_id,
                    "declared_status": context.get("context_status"),
                    "resolver_status": "VALIDATION_CONTEXT_BLOCKED",
                })
                continue
            exact_fields = (
                "dataset_lineage_id", "replay_mode", "evaluation_cutoff", "requested_scopes",
                "specialist_id", "consumer_profile_id", "required_invariant_ids",
            )
            for field in exact_fields:
                if context.get(field) != request.get(field):
                    self.add("CONTEXT", "CONTEXT_REQUEST_FIELD_MISMATCH", "VALIDATION_CONTEXT", context_id,
                             base + "/" + field, f"Context field {field} differs from its immutable request.")
            if context.get("resolver_version") != request.get("resolver_version") or request.get("resolver_version") != RESOLVER_VERSION:
                self.add("CONTEXT", "CONTEXT_RESOLVER_VERSION_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/resolver_version", "Context/request resolver version must equal the executing frozen resolver version.")
            if context.get("dataset_lineage_id") != manifest.get("dataset_lineage_id") or request.get("dataset_lineage_id") != manifest.get("dataset_lineage_id"):
                self.add("CONTEXT", "CONTEXT_DATASET_LINEAGE_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/dataset_lineage_id", "Request, Context and Dataset Manifest lineage IDs must be identical.")
            if context.get("lineage_mode") != manifest.get("lineage_mode"):
                self.add("CONTEXT", "CONTEXT_LINEAGE_MODE_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/lineage_mode", "Context lineage_mode differs from its exact Dataset Manifest.")
            if context.get("replay_mode") != manifest.get("lineage_mode"):
                self.add("CONTEXT", "CONTEXT_REPLAY_LINEAGE_MODE_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/replay_mode", "Replay mode must match the Dataset Manifest lineage mode.")
            if context.get("evaluation_cutoff") != manifest.get("evaluation_cutoff"):
                self.add("CONTEXT", "CONTEXT_MANIFEST_CUTOFF_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/evaluation_cutoff", "Context cutoff differs from the exact Dataset Manifest cutoff.")

            requested_scope_keys = {_canonical(item) for item in request.get("requested_scopes", [])}
            manifest_scope_keys = {
                _canonical({key: scope.get(key) for key in (
                    "source_feed_id", "instrument_id", "timeframe", "market_time_start",
                    "market_time_end", "interval_convention"
                )}) for scope in manifest.get("coverage_scopes", [])
            }
            if not requested_scope_keys.issubset(manifest_scope_keys):
                self.add("CONTEXT", "REQUESTED_SCOPE_NOT_IN_MANIFEST", "VALIDATION_CONTEXT_REQUEST", request_id,
                         base + "/requested_scopes", "Every requested scope must be wholly represented by an exact Manifest CoverageScope.")
            interval = request.get("requested_market_time_interval", {})
            interval_start = _parse_utc(interval.get("market_time_start"))
            interval_end = _parse_utc(interval.get("market_time_end"))
            for scope in request.get("requested_scopes", []):
                start = _parse_utc(scope.get("market_time_start"))
                end = _parse_utc(scope.get("market_time_end"))
                if None in (start, end, interval_start, interval_end) or start < interval_start or end > interval_end:
                    self.add("CONTEXT", "REQUESTED_SCOPE_OUTSIDE_MARKET_INTERVAL", "VALIDATION_CONTEXT_REQUEST", request_id,
                             base + "/requested_market_time_interval", "Requested market-time interval must contain every requested scope.")
                    break

            index_ref = manifest.get("source_revision_index_ref", {})
            if context.get("source_revision_index_ref") != index_ref:
                self.add("CONTEXT", "CONTEXT_REVISION_INDEX_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/source_revision_index_ref", "Context must reference the exact Manifest Source Revision Index.")
            expected_ledger_refs = [scope.get("coverage_ledger_ref", {}) for scope in manifest.get("coverage_scopes", [])]
            if self._reference_set(context.get("coverage_ledger_refs", [])) != self._reference_set(expected_ledger_refs):
                self.add("CONTEXT", "CONTEXT_COVERAGE_LEDGER_SET_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/coverage_ledger_refs", "Context Coverage Ledger references must exactly match Manifest scope ledgers.")
            expected_registry_refs = list(manifest.get("calendar_artifact_refs", [])) + list(manifest.get("instrument_specification_artifact_refs", []))
            for scope in manifest.get("coverage_scopes", []):
                expected_registry_refs.extend(scope.get("calendar_artifact_refs", []))
                expected_registry_refs.extend(scope.get("instrument_specification_artifact_refs", []))
            expected_registry_set = self._reference_set(expected_registry_refs)
            context_registry_set = self._reference_set(context.get("resolved_registry_artifact_refs", []))
            if expected_registry_set != context_registry_set:
                self.add("CONTEXT", "CONTEXT_REGISTRY_SET_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/resolved_registry_artifact_refs", "Context Registry Artifact set must exactly equal the Manifest's global and scope artifact references.")
            for ref_position, reference in enumerate(context.get("resolved_registry_artifact_refs", [])):
                self.resolve_registry_reference(reference, f"{base}/resolved_registry_artifact_refs/{ref_position}")

            required_policies = list(request.get("required_policy_refs", [])) + [
                manifest.get("availability_basis_policy_ref", {}), manifest.get("source_revision_selection_policy_ref", {})
            ]
            for admission_position, admission_ref in enumerate(context.get("source_admission_evidence_refs", [])):
                admission_record = self.resolve_content_reference(admission_ref,
                    f"{base}/source_admission_evidence_refs/{admission_position}")
                if admission_record is not None:
                    required_policies.append(admission_record.get("source_admission_policy_ref", {}))
                    if admission_record.get("availability_assumption_policy_ref"):
                        required_policies.append(admission_record.get("availability_assumption_policy_ref"))
            context_policy_set = self._reference_set(context.get("resolved_policy_refs", []))
            if not self._reference_set(required_policies).issubset(context_policy_set):
                self.add("CONTEXT", "CONTEXT_POLICY_SET_INCOMPLETE", "VALIDATION_CONTEXT", context_id,
                         base + "/resolved_policy_refs", "Context omits one or more required exact Policy Artifacts.")
            for policy_position, reference in enumerate(context.get("resolved_policy_refs", [])):
                self._validate_policy_effective(reference, context.get("evaluation_cutoff", ""),
                                                f"{base}/resolved_policy_refs/{policy_position}")

            required_contract_refs = request.get("required_contract_refs", [])
            resolved_component_refs = [
                item.get("resolved_ref") for item in context.get("component_resolutions", [])
                if item.get("status") == "RESOLVED" and isinstance(item.get("resolved_ref"), dict)
            ]
            resolved_contract_set = self._reference_set([
                item for item in resolved_component_refs if "contract_id" in item
            ])
            for contract_position, reference in enumerate(required_contract_refs):
                self.resolve_contract_reference(reference, f"{base}/required_contract_refs/{contract_position}")
                if _canonical(reference) not in resolved_contract_set:
                    self.add("CONTEXT", "CONTEXT_REQUIRED_CONTRACT_COMPONENT_MISSING", "VALIDATION_CONTEXT", context_id,
                             base + "/component_resolutions",
                             "Every required ContractReference must appear as a RESOLVED Context component.", "BLOCKER")
            source_bundle_refs = request.get("source_event_bundle_refs", [])
            if len(source_bundle_refs) > 1:
                self.add("CONTEXT", "SOURCE_EVENT_BUNDLE_COMPOSITION_UNSUPPORTED", "VALIDATION_CONTEXT_REQUEST", request_id,
                         base + "/source_event_bundle_refs",
                         "Transport bundle version 1.0.0 supports exactly one source-event bundle reference.", "BLOCKER")
            for bundle_position, reference in enumerate(source_bundle_refs):
                self.resolve_source_event_bundle_reference(reference, f"{base}/source_event_bundle_refs/{bundle_position}")

            expected_sync_refs = manifest.get("synchronization_evidence_refs", [])
            if self._reference_set(context.get("source_synchronization_evidence_refs", [])) != self._reference_set(expected_sync_refs):
                self.add("CONTEXT", "CONTEXT_SYNCHRONIZATION_SET_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/source_synchronization_evidence_refs", "Context synchronization evidence must exactly match Manifest synchronization evidence.")
            for ref_position, reference in enumerate(context.get("source_synchronization_evidence_refs", [])):
                self.resolve_content_reference(reference, f"{base}/source_synchronization_evidence_refs/{ref_position}")

            expected_admission_refs = []
            index_record = self.resolve("SOURCE_REVISION_INDEX", str(index_ref.get("index_id", "")),
                                        str(index_ref.get("index_version", "")), str(index_ref.get("content_hash", "")),
                                        base + "/source_revision_index_ref")
            if index_record is not None:
                expected_admission_refs = [
                    entry.get("source_admission_ref") for entry in index_record.get("entries", [])
                    if entry.get("selection_disposition") == "SELECTED" and entry.get("source_admission_ref")
                ]
            if self._reference_set(expected_admission_refs) != self._reference_set(context.get("source_admission_evidence_refs", [])):
                self.add("CONTEXT", "CONTEXT_ADMISSION_SET_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/source_admission_evidence_refs", "Context admission evidence set must exactly equal all selected Revision Index admission references.")
            for ref_position, reference in enumerate(context.get("source_admission_evidence_refs", [])):
                self.resolve_content_reference(reference, f"{base}/source_admission_evidence_refs/{ref_position}")

            for ref_position, reference in enumerate(context.get("rp06_evidence_refs", [])):
                rp06_event = self.resolve_event_reference(reference, str(context.get("dataset_lineage_id", "")),
                                                          exact_event_id=True, path=f"{base}/rp06_evidence_refs/{ref_position}")
                if rp06_event is not None:
                    available_at = _parse_utc(rp06_event.get("envelope", {}).get("availability_time"))
                    cutoff = _parse_utc(context.get("evaluation_cutoff"))
                    if available_at is None or cutoff is None or available_at > cutoff:
                        self.add("RP06", "RP06_EVIDENCE_AFTER_CUTOFF", "domain_events",
                                 str(reference.get("record_id", "")), f"{base}/rp06_evidence_refs/{ref_position}",
                                 "RP-06 event availability must be known and no later than the exact Context cutoff.")

            replay_ref = context.get("replay_manifest_ref")
            request_replay_ref = request.get("replay_manifest_ref")
            if replay_ref != request_replay_ref:
                self.add("CONTEXT", "CONTEXT_REPLAY_MANIFEST_REFERENCE_MISMATCH", "VALIDATION_CONTEXT", context_id,
                         base + "/replay_manifest_ref", "Context and request must use the exact same Replay Manifest reference.")
            if context.get("replay_mode") == "CORRECTED_DATASET":
                if not isinstance(replay_ref, dict):
                    self.add("CONTEXT", "CORRECTED_REPLAY_MANIFEST_REQUIRED", "VALIDATION_CONTEXT", context_id,
                             base + "/replay_manifest_ref", "CORRECTED_DATASET requires an exact Replay Manifest reference.", "BLOCKER")
                else:
                    replay_event = self.resolve_event_reference(replay_ref, str(context.get("dataset_lineage_id", "")),
                                                                 path=base + "/replay_manifest_ref")
                    if replay_event is not None:
                        replay_payload = replay_event.get("payload", {})
                        if replay_payload.get("replay_mode") != "CORRECTED_DATASET" or replay_payload.get("output_dataset_lineage_id") != context.get("dataset_lineage_id") or replay_payload.get("evaluation_cutoff") != context.get("evaluation_cutoff"):
                            self.add("CONTEXT", "REPLAY_MANIFEST_CONTEXT_MISMATCH", "REPLAY_MANIFEST",
                                     str(replay_ref.get("record_id", "")), base + "/replay_manifest_ref",
                                     "Replay Manifest mode, output lineage and cutoff must match the Context.")
                        parent_lineage = manifest.get("parent_dataset_lineage_id")
                        if parent_lineage and parent_lineage not in replay_payload.get("input_dataset_lineage_ids", []):
                            self.add("CONTEXT", "REPLAY_PARENT_LINEAGE_MISMATCH", "REPLAY_MANIFEST",
                                     str(replay_ref.get("record_id", "")), base + "/replay_manifest_ref",
                                     "Corrected replay must explicitly consume the Manifest parent dataset lineage.")
                        request_contract_set = self._reference_set(required_contract_refs)
                        for contract_position, contract_ref in enumerate(replay_payload.get("contract_refs", [])):
                            self.resolve_contract_reference(contract_ref, f"{base}/replay_manifest_ref/contract_refs/{contract_position}")
                            if _canonical(contract_ref) not in request_contract_set:
                                self.add("CONTEXT", "REPLAY_CONTRACT_NOT_IN_CONTEXT_REQUEST", "REPLAY_MANIFEST",
                                         str(replay_ref.get("record_id", "")), f"{base}/replay_manifest_ref/contract_refs/{contract_position}",
                                         "Every Replay Manifest contract reference must also be pinned by the immutable Context Request.", "BLOCKER")
                        for policy_position, policy_ref in enumerate(replay_payload.get("policy_refs", [])):
                            self._validate_policy_effective(policy_ref, context.get("evaluation_cutoff", ""),
                                f"{base}/replay_manifest_ref/policy_refs/{policy_position}")
                        self._validate_replay_correction_set(
                            manifest, replay_payload, base + "/replay_manifest_ref"
                        )
            elif replay_ref is not None:
                replay_event = self.resolve_event_reference(replay_ref, str(context.get("dataset_lineage_id", "")),
                                                             path=base + "/replay_manifest_ref")
                if replay_event is not None and replay_event.get("payload", {}).get("replay_mode") != "AS_KNOWN_AT_TIME":
                    self.add("CONTEXT", "AS_KNOWN_REPLAY_MANIFEST_MODE_MISMATCH", "REPLAY_MANIFEST",
                             str(replay_ref.get("record_id", "")), base + "/replay_manifest_ref",
                             "AS_KNOWN_AT_TIME Context cannot reference a corrected replay manifest.")

            required_component_refs = (
                [context_manifest_ref]
                + list(context.get("resolved_registry_artifact_refs", []))
                + list(context.get("resolved_policy_refs", []))
                + [context.get("source_revision_index_ref", {})]
                + list(context.get("coverage_ledger_refs", []))
                + list(context.get("source_admission_evidence_refs", []))
                + list(context.get("source_synchronization_evidence_refs", []))
                + list(context.get("rp06_evidence_refs", []))
                + list(required_contract_refs)
            )
            if not self._reference_set(required_component_refs).issubset(self._reference_set(resolved_component_refs)):
                self.add("CONTEXT", "CONTEXT_COMPONENT_SET_INCOMPLETE", "VALIDATION_CONTEXT", context_id,
                         base + "/component_resolutions",
                         "Every manifest, registry, policy, index, ledger, admission, synchronization, RP-06 and contract reference must have a RESOLVED component.")
            component_ids = [item.get("component_id") for item in context.get("component_resolutions", [])]
            if len(component_ids) != len(set(component_ids)):
                self.add("CONTEXT", "DUPLICATE_CONTEXT_COMPONENT_ID", "VALIDATION_CONTEXT", context_id,
                         base + "/component_resolutions", "Context component_id values must be unique.")
            if not context.get("component_resolutions"):
                self.add("CONTEXT", "CONTEXT_COMPONENTS_EMPTY", "VALIDATION_CONTEXT", context_id,
                         base + "/component_resolutions", "A sealed context must contain at least one component resolution.", "BLOCKER")
            for component_position, component in enumerate(context.get("component_resolutions", [])):
                component_path = f"{base}/component_resolutions/{component_position}"
                if component.get("status") == "RESOLVED":
                    resolved_ref = component.get("resolved_ref")
                    if not isinstance(resolved_ref, dict):
                        self.add("CONTEXT", "RESOLVED_COMPONENT_REFERENCE_MISSING", "VALIDATION_CONTEXT", context_id,
                                 component_path + "/resolved_ref", "RESOLVED component must include an exact typed resolved_ref.")
                    else:
                        self._resolve_context_component(resolved_ref, str(context.get("dataset_lineage_id", "")),
                                                        component_path + "/resolved_ref")
                elif not component.get("reason_codes"):
                    self.add("CONTEXT", "UNRESOLVED_COMPONENT_REASON_MISSING", "VALIDATION_CONTEXT", context_id,
                             component_path + "/reason_codes", "Non-RESOLVED component must include at least one reason code.")
                elif component.get("resolved_ref") is not None:
                    self.add("CONTEXT", "UNRESOLVED_COMPONENT_HAS_TARGET", "VALIDATION_CONTEXT", context_id,
                             component_path + "/resolved_ref", "Non-RESOLVED component cannot claim a resolved target.")

            nonresolved_components = [item for item in context.get("component_resolutions", []) if item.get("status") != "RESOLVED"]
            incomplete_components = [item for item in nonresolved_components if item.get("status") == "INCOMPLETE_SCOPE"]
            expected_ledgers = []
            for ledger_ref in expected_ledger_refs:
                ledger_target = self.resolve("COVERAGE_LEDGER", str(ledger_ref.get("ledger_id", "")),
                    str(ledger_ref.get("ledger_version", "")), str(ledger_ref.get("content_hash", "")), base + "/coverage_ledger_refs")
                if ledger_target is not None:
                    expected_ledgers.append(ledger_target)
            scope_incomplete = any(ledger.get("source_data_status") != "COMPLETE" or ledger.get("accounting_status") != "COMPLETE" for ledger in expected_ledgers)
            dependency_ids = self._context_dependency_ids(context, request, manifest)
            context_findings = []
            global_unscoped_stages = {"BUNDLE", "SCHEMA", "HASH", "IDENTITY", "INDEX", "PHASE4E"}
            for finding_position, finding in enumerate(self.findings):
                record_id = str(finding.get("record_id", ""))
                if (finding_position >= context_finding_start
                    or record_id in dependency_ids
                    or (not record_id and finding.get("stage") in global_unscoped_stages)):
                    context_findings.append(finding)
            all_integrity_findings = [item for item in context_findings if item["severity"] == "ERROR"]
            all_blockers = [item for item in context_findings if item["severity"] == "BLOCKER"]
            if all_integrity_findings:
                expected_status = "VALIDATION_CONTEXT_INVALID"
            elif all_blockers or (nonresolved_components and not incomplete_components):
                expected_status = "VALIDATION_CONTEXT_BLOCKED"
            elif scope_incomplete or incomplete_components:
                expected_status = "VALIDATION_CONTEXT_INCOMPLETE"
            else:
                expected_status = "VALIDATION_CONTEXT_READY"
            if context.get("context_status") != expected_status:
                code = "FALSE_VALIDATION_CONTEXT_READY" if context.get("context_status") == "VALIDATION_CONTEXT_READY" else "VALIDATION_CONTEXT_STATUS_MISMATCH"
                self.add("CONTEXT", code, "VALIDATION_CONTEXT", context_id, base + "/context_status",
                         f"Declared context_status {context.get('context_status')} differs from recomputed status {expected_status}.")
            self.context_results.append({
                "context_id": context_id,
                "declared_status": context.get("context_status"),
                "resolver_status": expected_status,
            })


    def validate_bos_and_consumption(self) -> None:
        events = self.bundle.get("domain_events", [])
        for position, event in enumerate(events):
            if not isinstance(event, dict) or not isinstance(event.get("envelope"), dict) or not isinstance(event.get("payload"), dict):
                continue
            if _record_identity("domain_events", event) in self.invalid_record_keys:
                continue
            if event["envelope"].get("event_type") != "BOS_ROLE":
                continue
            envelope = event.get("envelope", {})
            payload = event.get("payload", {})
            dataset_id = str(envelope.get("dataset_lineage_id", ""))
            path = f"/domain_events/{position}/payload"
            direction = str(payload.get("direction", ""))
            pre = self._resolve_snapshot(dataset_id, str(payload.get("pre_transition_snapshot_id", "")), path + "/pre_transition_snapshot_id")
            post = self._resolve_snapshot(dataset_id, str(payload.get("accepted_transition_snapshot_id", "")), path + "/accepted_transition_snapshot_id")
            if pre is None or post is None:
                continue
            pre_event, pre_payload = pre
            post_event, post_payload = post
            self._event_available_by(pre_event, str(payload.get("evaluation_cutoff", "")), path + "/pre_transition_snapshot_id")
            pre_snapshot_cutoff_dt = _parse_utc(pre_payload.get("evaluation_cutoff"))
            bos_cutoff_dt = _parse_utc(payload.get("evaluation_cutoff"))
            if pre_snapshot_cutoff_dt is None or bos_cutoff_dt is None or pre_snapshot_cutoff_dt > bos_cutoff_dt:
                self.add("BOS", "BOS_PRE_SNAPSHOT_AFTER_CUTOFF", "STRUCTURAL_TRANSITION_SNAPSHOT",
                         str(payload.get("pre_transition_snapshot_id", "")), path + "/pre_transition_snapshot_id",
                         "Pre-BOS snapshot evaluation cutoff cannot be later than the BOS cutoff.")
            if post_payload.get("evaluation_cutoff") != payload.get("evaluation_cutoff"):
                self.add("BOS", "BOS_POST_SNAPSHOT_CUTOFF_MISMATCH", "STRUCTURAL_TRANSITION_SNAPSHOT",
                         str(payload.get("accepted_transition_snapshot_id", "")), path + "/accepted_transition_snapshot_id",
                         "BOS continuation snapshot evaluation cutoff must equal the BOS role cutoff.")
            if pre_payload.get("structural_direction") != direction or post_payload.get("structural_direction") != direction or post_payload.get("transition_kind") != "CONTINUATION":
                self.add("BOS", "BOS_DIRECTIONAL_CONTINUITY_MISMATCH", "BOS_ROLE",
                         str(envelope.get("event_id", "")), path,
                         "BOS must preserve the active direction and produce a CONTINUATION snapshot.")
            if post_payload.get("previous_snapshot_id") != pre_payload.get("transition_snapshot_id"):
                self.add("BOS", "BOS_SNAPSHOT_CHAIN_MISMATCH", "BOS_ROLE", str(envelope.get("event_id", "")), path,
                         "BOS accepted snapshot must reference its exact pre-transition snapshot.")
            if (pre_payload.get("instrument", {}).get("instrument_id") != post_payload.get("instrument", {}).get("instrument_id")
                or pre_payload.get("timeframe") != post_payload.get("timeframe")
                or pre_payload.get("directional_state_epoch_id") != post_payload.get("directional_state_epoch_id")):
                self.add("BOS", "BOS_SNAPSHOT_SCOPE_OR_DIRECTIONAL_EPOCH_MISMATCH", "BOS_ROLE",
                         str(envelope.get("event_id", "")), path,
                         "Same-direction BOS must preserve instrument, timeframe and directional-state epoch.")
            break_id = str(payload.get("source_structural_break_event_id", ""))
            break_event = self.by_event_id.get(break_id)
            if (break_event is None
                or break_event.get("envelope", {}).get("event_type") != "STRUCTURAL_BREAK"
                or break_event.get("envelope", {}).get("dataset_lineage_id") != dataset_id):
                self.add("BOS", "BOS_SOURCE_BREAK_NOT_RESOLVED", "BOS_ROLE", str(envelope.get("event_id", "")),
                         path + "/source_structural_break_event_id", "BOS must reference an exact StructuralBreak event.", "BLOCKER")
            else:
                break_payload = break_event.get("payload", {})
                self._event_available_by(break_event, str(payload.get("evaluation_cutoff", "")), path + "/source_structural_break_event_id")
                expected_level_type = "SWING_HIGH" if direction == "BULLISH" else "SWING_LOW"
                if (break_payload.get("break_direction") != direction
                    or break_payload.get("source_level_id") != payload.get("continuation_swing_id")
                    or break_payload.get("source_swing_id") != payload.get("continuation_swing_id")
                    or break_payload.get("source_level_type") != expected_level_type
                    or break_payload.get("break_candle_revision_id") != payload.get("break_candle_revision_id")):
                    self.add("BOS", "BOS_BREAK_REFERENCE_MISMATCH", "STRUCTURAL_BREAK", break_id, path,
                             "BOS source break must match direction, polarity, exact continuation Swing and break candle.")
            continuation = self._resolve_typed_event(dataset_id, "SWING_CONFIRMATION",
                str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id")
            if continuation is not None:
                swing_payload = continuation.get("payload", {})
                expected_type = "SWING_HIGH" if direction == "BULLISH" else "SWING_LOW"
                if swing_payload.get("swing_type") != expected_type:
                    self.add("BOS", "BOS_CONTINUATION_SWING_POLARITY_MISMATCH", "SWING_CONFIRMATION",
                             str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id",
                             "BOS continuation swing polarity does not match its direction.")
                if (swing_payload.get("instrument", {}).get("instrument_id") != pre_payload.get("instrument", {}).get("instrument_id")
                    or swing_payload.get("timeframe") != pre_payload.get("timeframe")):
                    self.add("BOS", "BOS_CONTINUATION_SWING_SCOPE_MISMATCH", "SWING_CONFIRMATION",
                             str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id",
                             "Continuation Swing must match the exact pre-transition instrument/timeframe.")
                self._event_available_by(continuation, str(payload.get("evaluation_cutoff", "")), path)
                swing_pivot_dt = _parse_utc(swing_payload.get("pivot_time"))
                swing_confirmation_dt = _parse_utc(swing_payload.get("confirmation_time"))
                swing_available_dt = _parse_utc(continuation.get("envelope", {}).get("availability_time"))
                if swing_available_dt is not None and swing_confirmation_dt is not None and swing_available_dt < swing_confirmation_dt:
                    self.add("BOS", "BOS_CONTINUATION_SWING_AVAILABLE_BEFORE_CONFIRMATION", "SWING_CONFIRMATION",
                             str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id",
                             "Continuation Swing event cannot be available before its confirmation time.")
                bos_cutoff_dt = _parse_utc(payload.get("evaluation_cutoff"))
                if (swing_pivot_dt is None or swing_confirmation_dt is None or bos_cutoff_dt is None
                    or swing_pivot_dt > bos_cutoff_dt or swing_confirmation_dt > bos_cutoff_dt):
                    self.add("BOS", "BOS_CONTINUATION_SWING_AFTER_CUTOFF", "SWING_CONFIRMATION",
                             str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id",
                             "Continuation Swing pivot and confirmation must be available by the BOS evaluation cutoff.")
                if break_event is not None:
                    bos_break_close_dt = _parse_utc(break_event.get("payload", {}).get("break_candle_close_time"))
                    if (bos_break_close_dt is None or swing_confirmation_dt is None or bos_cutoff_dt is None
                        or bos_break_close_dt <= swing_confirmation_dt or bos_break_close_dt > bos_cutoff_dt):
                        self.add("BOS", "BOS_BREAK_PRECEDES_CONTINUATION_CONFIRMATION", "STRUCTURAL_BREAK", break_id,
                                 path + "/source_structural_break_event_id",
                                 "The BOS break candle must close strictly after the exact continuation Swing is confirmed.")
            controlling_break_id = str(pre_payload.get("controlling_break_event_id") or "")
            controlling_break = self.by_event_id.get(controlling_break_id)
            if (controlling_break is None
                or controlling_break.get("envelope", {}).get("event_type") != "STRUCTURAL_BREAK"
                or controlling_break.get("envelope", {}).get("dataset_lineage_id") != dataset_id):
                self.add("BOS", "BOS_PRE_SNAPSHOT_CONTROLLING_BREAK_UNRESOLVED", "STRUCTURAL_TRANSITION_SNAPSHOT",
                         str(pre_payload.get("transition_snapshot_id", "")), path + "/pre_transition_snapshot_id",
                         "The pre-BOS snapshot must resolve its exact controlling StructuralBreak.", "BLOCKER")
            elif continuation is not None:
                controlling_payload = controlling_break.get("payload", {})
                self._event_available_by(controlling_break, str(payload.get("evaluation_cutoff", "")), path + "/pre_transition_snapshot_id")
                controlling_close_dt = _parse_utc(controlling_payload.get("break_candle_close_time"))
                continuation_pivot_dt = _parse_utc(continuation.get("payload", {}).get("pivot_time"))
                if controlling_break_id == break_id or controlling_payload.get("break_direction") != direction:
                    self.add("BOS", "BOS_CONTROLLING_BREAK_IDENTITY_OR_DIRECTION_INVALID", "STRUCTURAL_BREAK",
                             controlling_break_id, path + "/pre_transition_snapshot_id",
                             "The controlling break must be distinct from the BOS break and preserve the active direction.")
                if controlling_break_id not in pre_payload.get("source_break_event_ids", []):
                    self.add("BOS", "BOS_PRE_SNAPSHOT_CONTROLLING_BREAK_NOT_IN_SOURCE_SET", "STRUCTURAL_TRANSITION_SNAPSHOT",
                             str(pre_payload.get("transition_snapshot_id", "")), path + "/pre_transition_snapshot_id",
                             "The pre-BOS snapshot source-break set must contain its exact controlling break.")
                if (controlling_payload.get("instrument", {}).get("instrument_id") != pre_payload.get("instrument", {}).get("instrument_id")
                    or controlling_payload.get("timeframe") != pre_payload.get("timeframe")):
                    self.add("BOS", "BOS_CONTROLLING_BREAK_SCOPE_MISMATCH", "STRUCTURAL_BREAK",
                             controlling_break_id, path + "/pre_transition_snapshot_id",
                             "The controlling break must match the pre-transition snapshot instrument/timeframe.")
                pre_snapshot_cutoff_dt = _parse_utc(pre_payload.get("evaluation_cutoff"))
                if (controlling_close_dt is None or continuation_pivot_dt is None or pre_snapshot_cutoff_dt is None
                    or controlling_close_dt > pre_snapshot_cutoff_dt or continuation_pivot_dt <= controlling_close_dt):
                    self.add("BOS", "BOS_CONTINUATION_SWING_NOT_AFTER_CONTROLLING_BREAK", "SWING_CONFIRMATION",
                             str(payload.get("continuation_swing_id", "")), path + "/continuation_swing_id",
                             "Continuation Swing pivot must be strictly after the exact pre-snapshot controlling break close.")
            previous_id = pre_payload.get("active_protected_level_id")
            previous_epoch = pre_payload.get("protection_epoch_id")
            new_id = payload.get("new_protected_level_id")
            outcome = payload.get("protection_update_outcome")
            if payload.get("previous_protected_level_id") != previous_id:
                self.add("BOS", "BOS_PREVIOUS_PROTECTED_LEVEL_MISMATCH", "BOS_ROLE",
                         str(envelope.get("event_id", "")), path + "/previous_protected_level_id",
                         "BOS previous_protected_level_id must equal the exact pre-snapshot active ProtectedLevel.")
            if outcome == "PROTECTION_UPDATED":
                if not new_id or new_id == previous_id or post_payload.get("active_protected_level_id") != new_id or post_payload.get("protection_epoch_id") == previous_epoch:
                    self.add("BOS", "BOS_PROTECTION_UPDATE_IDENTITY_INVALID", "BOS_ROLE",
                             str(envelope.get("event_id", "")), path,
                             "A protection update must change the active ProtectedLevel identity and protection epoch.")
                new_protected_swing = self._validate_protected_swing(dataset_id, str(pre_payload.get("instrument", {}).get("instrument_id", "")),
                    str(pre_payload.get("timeframe", "")), direction, str(new_id or ""),
                    str(post_payload.get("protection_epoch_id", "")), str(payload.get("evaluation_cutoff", "")),
                    path + "/new_protected_level_id")
                if new_protected_swing is not None and continuation is not None and break_event is not None:
                    new_swing_payload = new_protected_swing.get("payload", {})
                    new_pivot_dt = _parse_utc(new_swing_payload.get("pivot_time"))
                    continuation_pivot_dt = _parse_utc(swing_payload.get("pivot_time"))
                    new_confirmation_dt = _parse_utc(new_swing_payload.get("confirmation_time"))
                    bos_break_close_dt = _parse_utc(break_event.get("payload", {}).get("break_candle_close_time"))
                    if new_pivot_dt is None or continuation_pivot_dt is None or new_pivot_dt <= continuation_pivot_dt:
                        self.add("BOS", "BOS_PROTECTION_UPDATE_SWING_NOT_AFTER_CONTINUATION_PIVOT", "SWING_CONFIRMATION",
                                 str(new_id), path + "/new_protected_level_id",
                                 "Strengthening protection Swing pivot must be strictly after the continuation pivot.")
                    if new_confirmation_dt is None or bos_break_close_dt is None or new_confirmation_dt >= bos_break_close_dt:
                        self.add("BOS", "BOS_PROTECTION_UPDATE_SWING_NOT_CONFIRMED_BEFORE_BREAK", "SWING_CONFIRMATION",
                                 str(new_id), path + "/new_protected_level_id",
                                 "Strengthening protection Swing must be confirmed strictly before the BOS break candle closes.")
            else:
                if new_id is not None or post_payload.get("active_protected_level_id") != previous_id or post_payload.get("protection_epoch_id") != previous_epoch:
                    self.add("BOS", "BOS_NO_UPDATE_CHANGED_PROTECTION", "BOS_ROLE",
                             str(envelope.get("event_id", "")), path,
                             "NO_STRENGTHENING or AMBIGUOUS outcome cannot change active ProtectedLevel or protection epoch.")
            if post_payload.get("controlling_break_event_id") != break_id or break_id not in post_payload.get("source_break_event_ids", []):
                self.add("BOS", "BOS_ACCEPTED_SNAPSHOT_BREAK_LINK_MISMATCH", "BOS_ROLE",
                         str(envelope.get("event_id", "")), path + "/accepted_transition_snapshot_id",
                         "BOS accepted snapshot must identify the exact controlling break event.")
            self._event_available_by(event, str(payload.get("evaluation_cutoff", "")), path)
            self._validate_policy_effective(payload.get("continuation_policy_ref", {}),
                str(payload.get("evaluation_cutoff", "")), path + "/continuation_policy_ref", "CONTINUATION_SELECTOR")

        consumption_keys: dict[tuple[str, str, str, str, str], str] = {}
        consumption_by_consumer: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
        purpose_types = {
            "STRUCTURAL_BREAK_REFERENCE": ("STRUCTURAL_BREAK", "SWING"),
            "CONTINUATION_BOS": ("BOS_ROLE", "SWING"),
            # RP-05 consumes the protected level when the breach creates an MSS
            # candidate, even if reversal acceptance is still pending.
            "PROTECTED_LEVEL_REVERSAL": ("MSS_CANDIDATE", "PROTECTED_LEVEL"),
        }
        for position, event in enumerate(events):
            if not isinstance(event, dict) or not isinstance(event.get("envelope"), dict) or not isinstance(event.get("payload"), dict):
                continue
            if _record_identity("domain_events", event) in self.invalid_record_keys:
                continue
            if event["envelope"].get("event_type") != "CONSUMPTION_RECORDED":
                continue
            envelope = event.get("envelope", {})
            payload = event.get("payload", {})
            dataset_id = str(envelope.get("dataset_lineage_id", ""))
            path = f"/domain_events/{position}/payload"
            purpose = str(payload.get("purpose", ""))
            expected = purpose_types.get(purpose)
            consumer_id = str(payload.get("consuming_event_id", ""))
            consumer = self.by_event_id.get(consumer_id)
            if expected is None:
                self.add("CONSUMPTION", "CONSUMPTION_PURPOSE_UNSUPPORTED", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path + "/purpose", "Consumption purpose is not recognized.")
                continue
            expected_type, expected_object_type = expected
            if payload.get("consumed_object_type") != expected_object_type:
                self.add("CONSUMPTION", "CONSUMPTION_OBJECT_TYPE_PURPOSE_MISMATCH", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path, "Consumed object type does not match the declared purpose.")
            if consumer is None or consumer.get("envelope", {}).get("event_type") != expected_type:
                self.add("CONSUMPTION", "CONSUMING_EVENT_TYPE_MISMATCH", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path + "/consuming_event_id",
                         f"{purpose} must reference an exact {expected_type} event.", "BLOCKER")
                continue
            if consumer.get("envelope", {}).get("dataset_lineage_id") != dataset_id:
                self.add("CONSUMPTION", "CONSUMPTION_CROSS_LINEAGE", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path + "/consuming_event_id",
                         "Consumption and consuming event must share the exact dataset lineage.", "BLOCKER")
                continue
            consumption_by_consumer[consumer_id].append((event, payload))
            consumer_payload = consumer.get("payload", {})
            if expected_type == "STRUCTURAL_BREAK":
                expected_object_id = consumer_payload.get("source_swing_id")
                event_time = consumer_payload.get("break_candle_close_time")
            elif expected_type == "BOS_ROLE":
                expected_object_id = consumer_payload.get("continuation_swing_id")
                event_time = consumer_payload.get("evaluation_cutoff")
            else:
                expected_object_id = consumer_payload.get("protected_level_id")
                event_time = consumer_payload.get("evaluation_cutoff")
            event_time_text = str(event_time or "")
            if payload.get("consumed_object_id") != expected_object_id:
                self.add("CONSUMPTION", "CONSUMED_OBJECT_ID_MISMATCH", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path + "/consumed_object_id",
                         "Consumed object ID does not match the exact object used by its consumer event.")
            if payload.get("event_time") != event_time:
                self.add("CONSUMPTION", "CONSUMPTION_EVENT_TIME_MISMATCH", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path + "/event_time",
                         "Consumption event_time must equal the exact consumer event time.")

            consumer_available_text = str(consumer.get("envelope", {}).get("availability_time", "") or "")
            consumer_available = _parse_utc(consumer_available_text)
            if expected_type == "STRUCTURAL_BREAK":
                break_close_dt = _parse_utc(consumer_payload.get("break_candle_close_time"))
                if consumer_available is None or break_close_dt is None or consumer_available < break_close_dt:
                    self.add("CONSUMPTION", "RAW_BREAK_AVAILABLE_BEFORE_BAR_CLOSE", "STRUCTURAL_BREAK",
                             consumer_id, path + "/consuming_event_id",
                             "A StructuralBreak cannot become available before its exact break candle has closed.")
            consumption_available = _parse_utc(envelope.get("availability_time"))
            if (consumer_available is None or consumption_available is None
                or consumption_available < consumer_available):
                self.add("CONSUMPTION", "CONSUMPTION_AVAILABILITY_PRECEDES_CONSUMER", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path,
                         "A consumption fact cannot become available before its exact consuming event.")

            # For raw break references, event_time is the market bar close,
            # not the source's receipt/availability time. Late observed receipt
            # is valid; the append-only consumption fact must not be backdated.
            # BOS and MSS-candidate event_time is an evaluation cutoff, so both
            # the consumer and consumption fact must be available by that cutoff.
            if expected_type != "STRUCTURAL_BREAK":
                self._event_available_by(event, event_time_text, path)
                self._event_available_by(consumer, event_time_text, path + "/consuming_event_id")

            policy_ref = payload.get("policy_ref", {})
            expected_policy_families = {
                "STRUCTURAL_BREAK_REFERENCE": "BREAK_REFERENCE_SELECTOR",
                "CONTINUATION_BOS": "CONTINUATION_SELECTOR",
                "PROTECTED_LEVEL_REVERSAL": "PROTECTED_LEVEL_SELECTOR",
            }
            expected_policy_family = expected_policy_families[purpose]
            self._validate_policy_effective(
                policy_ref, event_time_text, path + "/policy_ref", expected_policy_family
            )

            if expected_object_type == "SWING":
                swing = self._resolve_typed_event(dataset_id, "SWING_CONFIRMATION",
                    str(payload.get("consumed_object_id", "")), path + "/consumed_object_id")
                if swing is not None:
                    if expected_type == "STRUCTURAL_BREAK":
                        self._event_available_by(swing, consumer_available_text, path + "/consumed_object_id")
                        swing_payload = swing.get("payload", {})
                        break_close = _parse_utc(event_time_text)
                        confirmation = _parse_utc(swing_payload.get("confirmation_time"))
                        if break_close is None or confirmation is None or confirmation > break_close:
                            self.add("CONSUMPTION", "BREAK_REFERENCE_SWING_NOT_CONFIRMED_BY_BREAK", "SWING_CONFIRMATION",
                                     str(payload.get("consumed_object_id", "")), path + "/consumed_object_id",
                                     "The exact Swing must be confirmed no later than the raw StructuralBreak candle close.")
                        break_payload = consumer_payload
                        expected_level_type = "SWING_HIGH" if break_payload.get("break_direction") == "BULLISH" else "SWING_LOW"
                        if swing_payload.get("swing_type") != expected_level_type:
                            self.add("CONSUMPTION", "BREAK_REFERENCE_SWING_POLARITY_MISMATCH", "SWING_CONFIRMATION",
                                     str(payload.get("consumed_object_id", "")), path + "/consumed_object_id",
                                     "Raw break direction must consume the matching SwingHigh or SwingLow polarity.")
                        if (break_payload.get("source_level_id") != break_payload.get("source_swing_id")
                            or break_payload.get("source_level_type") != expected_level_type
                            or swing_payload.get("instrument", {}).get("instrument_id") != break_payload.get("instrument", {}).get("instrument_id")
                            or swing_payload.get("timeframe") != break_payload.get("timeframe")):
                            self.add("CONSUMPTION", "BREAK_REFERENCE_SWING_IDENTITY_OR_SCOPE_MISMATCH", "STRUCTURAL_BREAK",
                                     str(consumer.get("envelope", {}).get("event_id", "")), path + "/consuming_event_id",
                                     "Raw break must consume its exact same-scope Swing with directionally correct polarity.")
                    else:
                        self._event_available_by(swing, event_time_text, path + "/consumed_object_id")
            else:
                consumer_pre_id = consumer_payload.get("pre_transition_snapshot_id")
                pre = self._resolve_snapshot(dataset_id, str(consumer_pre_id or ""),
                    path + "/consuming_event_id/pre_transition_snapshot_id")
                if pre is not None:
                    pre_payload = pre[1]
                    if (payload.get("protection_epoch_id") != pre_payload.get("protection_epoch_id")
                        or payload.get("consumed_object_id") != pre_payload.get("active_protected_level_id")):
                        self.add("CONSUMPTION", "PROTECTED_LEVEL_CONSUMPTION_EPOCH_MISMATCH", "CONSUMPTION_RECORDED",
                                 str(envelope.get("event_id", "")), path,
                                 "ProtectedLevel consumption must match the exact pre-transition active ID and protection epoch.")
                    if payload.get("directional_state_epoch_id") != pre_payload.get("directional_state_epoch_id"):
                        self.add("CONSUMPTION", "PROTECTED_LEVEL_DIRECTIONAL_EPOCH_MISMATCH", "CONSUMPTION_RECORDED",
                                 str(envelope.get("event_id", "")), path,
                                 "ProtectedLevel consumption must match the exact pre-transition directional epoch.")

            if purpose == "PROTECTED_LEVEL_REVERSAL":
                epoch = str(payload.get("protection_epoch_id") or "")
            elif purpose == "CONTINUATION_BOS":
                epoch = str(payload.get("directional_state_epoch_id") or "")
            else:
                # RP-05 assigns no structural-state epoch to raw break-reference
                # consumption. The source/replay lineage is part of the key.
                epoch = ""
            key = (dataset_id, str(payload.get("consumed_object_type")),
                   str(payload.get("consumed_object_id")), purpose, epoch)
            previous_consumption = consumption_keys.get(key)
            if previous_consumption is not None:
                self.add("CONSUMPTION", "DUPLICATE_CONSUMPTION_IN_EPOCH", "CONSUMPTION_RECORDED",
                         str(envelope.get("event_id", "")), path,
                         f"Consumed object already has a consumption record in this purpose/epoch/lineage: {previous_consumption}.")
            else:
                consumption_keys[key] = str(envelope.get("event_id", ""))

        required_consumers = {
            "STRUCTURAL_BREAK": "STRUCTURAL_BREAK_REFERENCE",
            "BOS_ROLE": "CONTINUATION_BOS",
            "MSS_CANDIDATE": "PROTECTED_LEVEL_REVERSAL",
        }
        for consumer in events:
            if not isinstance(consumer, dict) or not isinstance(consumer.get("envelope"), dict) or not isinstance(consumer.get("payload"), dict):
                continue
            if _record_identity("domain_events", consumer) in self.invalid_record_keys:
                continue
            consumer_type = consumer["envelope"].get("event_type")
            expected_purpose = required_consumers.get(str(consumer_type))
            if expected_purpose is None:
                continue
            consumer_id = str(consumer["envelope"].get("event_id", ""))
            consumer_payload = consumer.get("payload", {})
            matching = [
                (record, payload) for record, payload in consumption_by_consumer.get(consumer_id, [])
                if payload.get("purpose") == expected_purpose
            ]
            if not matching:
                self.add("CONSUMPTION", "CONSUMER_MISSING_REQUIRED_CONSUMPTION", consumer_type, consumer_id,
                         "/domain_events",
                         f"{consumer_type} must have exactly one {expected_purpose} ConsumptionRecorded event.", "BLOCKER")
                continue
            if len(matching) != 1:
                self.add("CONSUMPTION", "CONSUMER_CONSUMPTION_MULTIPLICITY_INVALID", consumer_type, consumer_id,
                         "/domain_events",
                         f"{consumer_type} must have exactly one {expected_purpose} ConsumptionRecorded event.")
                continue
            consumption_event, consumption_payload = matching[0]
            if consumer_type == "STRUCTURAL_BREAK":
                expected_object_type = "SWING"
                expected_object_id = consumer_payload.get("source_swing_id")
                expected_directional_epoch = None
                expected_protection_epoch = None
            else:
                pre = self._resolve_snapshot(
                    str(consumer["envelope"].get("dataset_lineage_id", "")),
                    str(consumer_payload.get("pre_transition_snapshot_id", "")),
                    f"/domain_events/{consumer_id}/payload/pre_transition_snapshot_id",
                )
                if pre is None:
                    continue
                pre_payload = pre[1]
                if consumer_type == "BOS_ROLE":
                    expected_object_type = "SWING"
                    expected_object_id = consumer_payload.get("continuation_swing_id")
                    expected_directional_epoch = pre_payload.get("directional_state_epoch_id")
                    expected_protection_epoch = None
                else:
                    expected_object_type = "PROTECTED_LEVEL"
                    expected_object_id = consumer_payload.get("protected_level_id")
                    expected_directional_epoch = pre_payload.get("directional_state_epoch_id")
                    expected_protection_epoch = pre_payload.get("protection_epoch_id")
            if (consumption_payload.get("consumed_object_type") != expected_object_type
                or consumption_payload.get("consumed_object_id") != expected_object_id):
                self.add("CONSUMPTION", "CONSUMER_CONSUMPTION_ID_OR_DIRECTIONAL_EPOCH_MISMATCH", consumer_type,
                         consumer_id, "/domain_events",
                         "Consumption object identity must match the exact object used by its consumer.")
            if (expected_directional_epoch is not None
                and consumption_payload.get("directional_state_epoch_id") != expected_directional_epoch):
                self.add("CONSUMPTION", "CONSUMER_CONSUMPTION_ID_OR_DIRECTIONAL_EPOCH_MISMATCH", consumer_type,
                         consumer_id, "/domain_events",
                         "Consumption directional_state_epoch_id must match the exact pre-transition snapshot.")
            if (expected_protection_epoch is not None
                and consumption_payload.get("protection_epoch_id") != expected_protection_epoch):
                self.add("CONSUMPTION", "CONSUMER_CONSUMPTION_PROTECTION_EPOCH_MISMATCH", consumer_type,
                         consumer_id, "/domain_events",
                         "Protected-level reversal consumption must match the exact pre-transition protection epoch.")

    def _validate_model_evidence_record(self, family: str, record_id: str, qualification: dict[str, Any],
                                         manifest: dict[str, Any], cutoff: str, evaluation_time: str,
                                         direction: str, symbols: set[str], instrument_ids: set[str],
                                         timeframes: set[str], requested_scopes: list[dict[str, Any]] | None,
                                         path: str) -> dict[str, Any] | None:
        record = self.resolve(family, record_id, "", None, path)
        if record is None:
            return None
        lineage = qualification.get("dataset_lineage_id")
        if record.get("dataset_lineage_id") != lineage:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_LINEAGE_MISMATCH", family, record_id, path,
                     "Strategy evidence dataset_lineage_id must equal its exact ModelQualification lineage.")
        instrument_id = record.get("instrument_id")
        if not instrument_id:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_INSTRUMENT_UNVERIFIED", family, record_id, path,
                     "Legacy strategy evidence without canonical instrument_id cannot support QUALIFIED status.", "BLOCKER")
        else:
            instrument_ids.add(str(instrument_id))
        timeframe = record.get("timeframe")
        if timeframe:
            timeframes.add(str(timeframe))
        scopes = manifest.get("coverage_scopes", [])
        scope_matches = [item for item in scopes if item.get("instrument_id") == instrument_id and item.get("timeframe") == record.get("timeframe")]
        if not scope_matches:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_OUTSIDE_MANIFEST_SCOPE", family, record_id, path,
                     "Strategy evidence instrument/timeframe is not covered by the exact Dataset Manifest.")
        requested_scope_matches: list[dict[str, Any]] = []
        if requested_scopes is not None:
            requested_scope_matches = [
                item for item in requested_scopes
                if isinstance(item, dict) and item.get("instrument_id") == instrument_id
                and item.get("timeframe") == record.get("timeframe")
            ]
            if not requested_scope_matches:
                self.add("QUALIFICATION", "MODEL_EVIDENCE_OUTSIDE_REQUESTED_SCOPE", family, record_id, path,
                         "Strategy evidence instrument/timeframe is not included in the exact Validation Context requested scopes.")
            else:
                market_time_fields = {
                    "CISD_EVENT": ("confirmation_time",),
                    "SWEEP_EVENT": ("penetration_time", "reclaim_time"),
                }.get(family, ())
                if market_time_fields:
                    market_times = [_parse_utc(record.get(field)) for field in market_time_fields]
                    if any(item is None for item in market_times):
                        self.add("QUALIFICATION", "MODEL_EVIDENCE_MARKET_TIME_UNVERIFIED", family, record_id, path,
                                 "Evidence market-time fields must be valid to prove requested-scope membership.", "BLOCKER")
                    else:
                        time_scoped_matches = []
                        for scope in requested_scope_matches:
                            scope_start = _parse_utc(scope.get("market_time_start"))
                            scope_end = _parse_utc(scope.get("market_time_end"))
                            if (scope_start is not None and scope_end is not None
                                and all(scope_start <= market_time < scope_end for market_time in market_times)):
                                time_scoped_matches.append(scope)
                        requested_scope_matches = time_scoped_matches
                        if not requested_scope_matches:
                            self.add("QUALIFICATION", "MODEL_EVIDENCE_MARKET_TIME_OUTSIDE_REQUESTED_SCOPE", family, record_id, path,
                                     "Evidence market time must lie within the exact requested scope's half-open interval.")
                if len(requested_scope_matches) > 1:
                    self.add("QUALIFICATION", "MODEL_EVIDENCE_REQUESTED_SCOPE_AMBIGUOUS", family, record_id, path,
                             "Evidence identity lacks a unique requested source/scope match.", "BLOCKER")
        available = _parse_utc(record.get("availability_time"))
        cutoff_dt = _parse_utc(cutoff)
        evaluation_dt = _parse_utc(evaluation_time)
        if available is None or cutoff_dt is None or available > cutoff_dt:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_AFTER_CUTOFF", family, record_id, path,
                     "Strategy evidence availability must be known and no later than the qualification cutoff.")
        if available is None or evaluation_dt is None or available > evaluation_dt:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_AFTER_EVALUATION_TIME", family, record_id, path,
                     "Strategy evidence must be available by the qualification evaluation_time.")
        expected_evidence_direction = (
            "BULLISH_REVERSAL" if direction == "BULLISH" else "BEARISH_REVERSAL"
        ) if family == "SWEEP_EVENT" else direction
        if record.get("direction") != expected_evidence_direction:
            self.add("QUALIFICATION", "MODEL_EVIDENCE_DIRECTION_MISMATCH", family, record_id, path,
                     "Strategy evidence direction differs from the ModelQualification direction.")
        if record.get("parent_setup_id") and record.get("parent_setup_id") != qualification.get("parent_setup_id"):
            self.add("QUALIFICATION", "MODEL_EVIDENCE_PARENT_SETUP_MISMATCH", family, record_id, path,
                     "Strategy evidence parent_setup_id differs from the qualification parent setup.")
        if record.get("symbol"):
            symbols.add(str(record.get("symbol")))
        return record

    def _validate_h1_bias_projection(self, bias: dict[str, Any], dataset_lineage_id: str,
                                     instrument_id: str, direction: str, cutoff: str,
                                     evaluation_time: str, manifest: dict[str, Any],
                                     requested_scopes: list[dict[str, Any]], path: str) -> dict[str, Any] | None:
        if bias.get("timeframe") != "H1" or bias.get("state") != direction or bias.get("method") != "CONFIRMED_MARKET_STRUCTURE":
            self.add("QUALIFICATION", "H1_BIAS_NOT_ELIGIBLE", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "C1/C2 requires an eligible direction-aligned H1 confirmed-market-structure bias snapshot.")
        if bias.get("dataset_lineage_id") != dataset_lineage_id or bias.get("instrument_id") != instrument_id:
            self.add("QUALIFICATION", "H1_BIAS_SCOPE_MISMATCH", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "H1 bias dataset lineage and canonical instrument must match the qualification evidence.")
        manifest_h1_scopes = [
            item for item in manifest.get("coverage_scopes", [])
            if item.get("instrument_id") == instrument_id and item.get("timeframe") == "H1"
        ]
        if not manifest_h1_scopes:
            self.add("QUALIFICATION", "H1_BIAS_OUTSIDE_MANIFEST_SCOPE", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "The exact Dataset Manifest must cover the canonical instrument's H1 structural-bias stream.")
        requested_h1_scopes = [
            item for item in requested_scopes
            if isinstance(item, dict) and item.get("instrument_id") == instrument_id and item.get("timeframe") == "H1"
        ]
        if not requested_h1_scopes:
            self.add("QUALIFICATION", "H1_BIAS_OUTSIDE_REQUESTED_SCOPE", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "C1/C2 H1 bias requires an explicit H1 scope in the Validation Context request.")
        elif len(requested_h1_scopes) > 1:
            self.add("QUALIFICATION", "H1_BIAS_REQUESTED_SCOPE_AMBIGUOUS", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "H1 bias must resolve to one exact requested H1 source scope.", "BLOCKER")
        else:
            scope = requested_h1_scopes[0]
            as_of_scope_time = _parse_utc(bias.get("as_of_time"))
            scope_start = _parse_utc(scope.get("market_time_start"))
            scope_end = _parse_utc(scope.get("market_time_end"))
            if (as_of_scope_time is None or scope_start is None or scope_end is None
                or not (scope_start <= as_of_scope_time < scope_end)):
                self.add("QUALIFICATION", "H1_BIAS_AS_OF_OUTSIDE_REQUESTED_SCOPE", "HTF_BIAS_SNAPSHOT",
                         str(bias.get("snapshot_id", "")), path,
                         "H1 bias as_of_time must lie within the exact requested H1 scope interval.")
        available = _parse_utc(bias.get("availability_time"))
        as_of = _parse_utc(bias.get("as_of_time"))
        cutoff_dt = _parse_utc(cutoff)
        evaluation_dt = _parse_utc(evaluation_time)
        if available is None or as_of is None or cutoff_dt is None or available > cutoff_dt or as_of > cutoff_dt:
            self.add("QUALIFICATION", "H1_BIAS_AFTER_CUTOFF", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "H1 bias availability and as_of_time must be known and no later than qualification cutoff.")
        if available is None or evaluation_dt is None or available > evaluation_dt:
            self.add("QUALIFICATION", "H1_BIAS_AFTER_EVALUATION_TIME", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "H1 bias evidence must be available no later than qualification evaluation_time.")
        if as_of is None or evaluation_dt is None or as_of > evaluation_dt:
            self.add("QUALIFICATION", "H1_BIAS_AS_OF_AFTER_EVALUATION_TIME", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path,
                     "H1 bias as_of_time cannot be later than qualification evaluation_time.")
        snapshot_id = bias.get("structural_transition_snapshot_id")
        if not snapshot_id:
            self.add("QUALIFICATION", "H1_BIAS_TRANSITION_LINK_MISSING", "HTF_BIAS_SNAPSHOT",
                     str(bias.get("snapshot_id", "")), path + "/structural_transition_snapshot_id",
                     "H1 bias snapshot must identify the exact StructuralTransitionSnapshot it projects.", "BLOCKER")
            return None
        resolved = self._resolve_snapshot(dataset_lineage_id, str(snapshot_id), path + "/structural_transition_snapshot_id")
        if resolved is None:
            return None
        event, payload = resolved
        if payload.get("instrument", {}).get("instrument_id") != instrument_id or payload.get("timeframe") != "H1":
            self.add("QUALIFICATION", "H1_BIAS_TRANSITION_SCOPE_MISMATCH", "STRUCTURAL_TRANSITION_SNAPSHOT",
                     str(snapshot_id), path + "/structural_transition_snapshot_id",
                     "Projected structural transition must match the canonical instrument and H1 timeframe.")
        if payload.get("structural_direction") != direction or payload.get("as_of_time") != bias.get("as_of_time"):
            self.add("QUALIFICATION", "H1_BIAS_TRANSITION_STATE_MISMATCH", "STRUCTURAL_TRANSITION_SNAPSHOT",
                     str(snapshot_id), path + "/structural_transition_snapshot_id",
                     "H1 bias state/as_of_time must exactly project the linked structural transition snapshot.")
        transition_cutoff = _parse_utc(payload.get("evaluation_cutoff"))
        if transition_cutoff is None or cutoff_dt is None or transition_cutoff > cutoff_dt:
            self.add("QUALIFICATION", "H1_TRANSITION_AFTER_CUTOFF", "STRUCTURAL_TRANSITION_SNAPSHOT",
                     str(snapshot_id), path + "/structural_transition_snapshot_id",
                     "Projected H1 transition evaluation cutoff cannot be later than the qualification cutoff.")
        self._event_available_by(event, cutoff, path + "/structural_transition_snapshot_id")
        self._event_available_by(event, evaluation_time, path + "/structural_transition_snapshot_id")
        return event

    def validate_qualifications(self) -> None:
        for position, qualification in enumerate(self.bundle.get("model_qualifications", [])):
            if not isinstance(qualification, dict):
                continue
            identity = _record_identity("model_qualifications", qualification)
            if self.index.get(identity) is not qualification:
                continue
            qualification_id = str(qualification.get("qualification_id", ""))
            base = f"/model_qualifications/{position}"
            if "qualification_schema_version" not in qualification:
                self.qualification_results.append({"qualification_id": qualification_id, "resolver_status": "LEGACY_UNVERIFIED"})
                continue
            finding_start = len(self.findings)
            cutoff = str(qualification.get("evaluation_cutoff", ""))
            evaluation_time = str(qualification.get("evaluation_time", ""))
            manifest_ref = qualification.get("dataset_manifest_ref", {})
            manifest = self.resolve("DATASET_MANIFEST", str(manifest_ref.get("manifest_id", "")),
                                    str(manifest_ref.get("manifest_version", "")), str(manifest_ref.get("content_hash", "")),
                                    base + "/dataset_manifest_ref")
            context_ref = qualification.get("validation_context_ref", {})
            context = self.resolve("VALIDATION_CONTEXT", str(context_ref.get("context_id", "")), "",
                                   str(context_ref.get("content_hash", "")), base + "/validation_context_ref")
            policy_ref = qualification.get("qualification_policy_ref", {})
            policy = self._validate_policy_effective(policy_ref, cutoff, base + "/qualification_policy_ref")
            if policy_ref.get("policy_family") != "MODEL_QUALIFICATION":
                self.add("QUALIFICATION", "QUALIFICATION_POLICY_FAMILY_INVALID", "MODEL_QUALIFICATION", qualification_id,
                         base + "/qualification_policy_ref", "ModelQualification requires a MODEL_QUALIFICATION policy.")
            if manifest is not None:
                if qualification.get("dataset_lineage_id") != manifest.get("dataset_lineage_id") or qualification.get("replay_mode") != manifest.get("lineage_mode"):
                    self.add("QUALIFICATION", "QUALIFICATION_MANIFEST_LINEAGE_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                             base, "Qualification dataset lineage/replay mode differs from its exact Dataset Manifest.")
                if cutoff != manifest.get("evaluation_cutoff"):
                    self.add("QUALIFICATION", "QUALIFICATION_MANIFEST_CUTOFF_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                             base + "/evaluation_cutoff", "Qualification cutoff must equal its exact Dataset Manifest cutoff.")
            if context is not None:
                if qualification.get("decision") == "QUALIFIED":
                    context_request = self.resolve(
                        "VALIDATION_CONTEXT_REQUEST", str(context.get("context_request_id", "")), "",
                        None, base + "/validation_context_ref/context_request_id",
                    )
                    source_bundle_refs = (
                        context_request.get("source_event_bundle_refs", [])
                        if context_request is not None else []
                    )
                    if len(source_bundle_refs) != 1:
                        self.add(
                            "QUALIFICATION", "QUALIFICATION_SOURCE_EVENT_BUNDLE_REQUIRED",
                            "MODEL_QUALIFICATION", qualification_id,
                            base + "/validation_context_ref",
                            "A QUALIFIED ModelQualification requires exactly one source-event bundle pinned by its immutable Context Request.",
                            "BLOCKER",
                        )
                    elif (
                        source_bundle_refs[0].get("bundle_id") != self.bundle.get("bundle_id")
                        or source_bundle_refs[0].get("bundle_version") != self.bundle.get("bundle_version")
                    ):
                        self.add(
                            "QUALIFICATION", "QUALIFICATION_SOURCE_EVENT_BUNDLE_IDENTITY_MISMATCH",
                            "MODEL_QUALIFICATION", qualification_id,
                            base + "/validation_context_ref",
                            "The Context Request source-event bundle must identify this exact transport bundle.",
                            "BLOCKER",
                        )
                if context.get("context_hash_recipe_version") != context_ref.get("hash_recipe_version"):
                    self.add("QUALIFICATION", "QUALIFICATION_CONTEXT_RECIPE_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                             base + "/validation_context_ref", "Context reference hash recipe version differs from the resolved Context.")
                resolved_context_result = next(
                    (item for item in self.context_results if item.get("context_id") == context.get("context_id")), None
                )
                if qualification.get("decision") == "QUALIFIED" and (
                    context.get("context_status") != "VALIDATION_CONTEXT_READY"
                    or resolved_context_result is None
                    or resolved_context_result.get("resolver_status") != "VALIDATION_CONTEXT_READY"
                ):
                    self.add("QUALIFICATION", "QUALIFICATION_CONTEXT_NOT_READY", "MODEL_QUALIFICATION", qualification_id,
                             base + "/validation_context_ref", "A QUALIFIED decision requires the independently recomputed Validation Context status to be READY.", "BLOCKER")
                if context.get("dataset_lineage_id") != qualification.get("dataset_lineage_id") or context.get("evaluation_cutoff") != cutoff or context.get("replay_mode") != qualification.get("replay_mode"):
                    self.add("QUALIFICATION", "QUALIFICATION_CONTEXT_SCOPE_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                             base + "/validation_context_ref", "Qualification lineage, replay mode and cutoff must match the exact Validation Context.")
            if qualification.get("decision") != "QUALIFIED":
                self.qualification_results.append({"qualification_id": qualification_id, "model_id": qualification.get("model_id"),
                                                   "resolver_status": "NOT_QUALIFIED", "declared_decision": qualification.get("decision")})
                continue
            if manifest is None or context is None:
                self.add("QUALIFICATION", "QUALIFICATION_PREREQUISITE_UNRESOLVED", "MODEL_QUALIFICATION", qualification_id,
                         base, "QUALIFIED decision has unresolved manifest or Validation Context prerequisite.", "BLOCKER")
                self.qualification_results.append({"qualification_id": qualification_id, "model_id": qualification.get("model_id"), "resolver_status": "BLOCKED"})
                continue
            cutoff_dt = _parse_utc(cutoff)
            eval_dt = _parse_utc(evaluation_time)
            qual_available = _parse_utc(qualification.get("availability_time"))
            if cutoff_dt is None or eval_dt is None or qual_available is None:
                self.add("QUALIFICATION", "QUALIFICATION_TIME_CUTOFF_INVALID", "MODEL_QUALIFICATION", qualification_id,
                         base, "Qualification cutoff, evaluation_time and decision availability_time must be valid timestamps.")
            elif qual_available < eval_dt:
                self.add("QUALIFICATION", "QUALIFICATION_AVAILABILITY_PRECEDES_EVALUATION", "MODEL_QUALIFICATION", qualification_id,
                         base + "/availability_time", "Decision availability_time cannot precede completed evaluation_time. The decision may become available after the evidence cutoff.")
            model_id = qualification.get("model_id")
            direction = qualification.get("direction")
            if model_id == "A" and any(qualification.get(field) is not None for field in (
                "sweep_event_id", "displacement_evidence_id", "fvg_event_id", "htf_bias_snapshot_id", "mss_event_id"
            )):
                self.add("QUALIFICATION", "MODEL_A_HAS_UNEXPECTED_EVIDENCE", "MODEL_QUALIFICATION", qualification_id,
                         base, "Model A is CISD-only and cannot carry B/C1/C2 evidence roles.")
            if model_id == "B" and any(qualification.get(field) is not None for field in (
                "displacement_evidence_id", "fvg_event_id", "htf_bias_snapshot_id", "mss_event_id"
            )):
                self.add("QUALIFICATION", "MODEL_B_HAS_UNEXPECTED_EVIDENCE", "MODEL_QUALIFICATION", qualification_id,
                         base, "Model B requires sweep+CISD and cannot carry C1/C2-only evidence roles.")
            symbols: set[str] = set()
            instrument_ids: set[str] = set()
            timeframes: set[str] = set()
            requested_scopes = context.get("requested_scopes", [])
            cisd = self._validate_model_evidence_record("CISD_EVENT", str(qualification.get("cisd_event_id", "")),
                qualification, manifest, cutoff, evaluation_time, direction, symbols, instrument_ids, timeframes,
                requested_scopes, base + "/cisd_event_id")
            sweep = None
            if model_id in {"B", "C1", "C2"}:
                sweep = self._validate_model_evidence_record("SWEEP_EVENT", str(qualification.get("sweep_event_id", "")),
                    qualification, manifest, cutoff, evaluation_time, direction, symbols, instrument_ids, timeframes,
                    requested_scopes, base + "/sweep_event_id")
                if sweep is not None:
                    expected_sweep_direction = "BULLISH_REVERSAL" if direction == "BULLISH" else "BEARISH_REVERSAL"
                    if sweep.get("direction") != expected_sweep_direction:
                        self.add("QUALIFICATION", "SWEEP_DIRECTION_MAPPING_MISMATCH", "SWEEP_EVENT",
                                 str(sweep.get("sweep_id", "")), base + "/sweep_event_id",
                                 "Sweep reversal direction does not map to the ModelQualification direction.")
            if model_id in {"C1", "C2"}:
                displacement = self._validate_model_evidence_record("DISPLACEMENT_EVIDENCE", str(qualification.get("displacement_evidence_id", "")),
                    qualification, manifest, cutoff, evaluation_time, direction, symbols, instrument_ids, timeframes,
                    requested_scopes, base + "/displacement_evidence_id")
                if displacement is not None and displacement.get("qualified") is not True:
                    self.add("QUALIFICATION", "DISPLACEMENT_NOT_QUALIFIED", "DISPLACEMENT_EVIDENCE",
                             str(displacement.get("evidence_id", "")), base + "/displacement_evidence_id",
                             "C1/C2 requires displacement evidence with qualified=true.")
                fvg = self._validate_model_evidence_record("FVG_EVENT", str(qualification.get("fvg_event_id", "")),
                    qualification, manifest, cutoff, evaluation_time, direction, symbols, instrument_ids, timeframes,
                    requested_scopes, base + "/fvg_event_id")
                if fvg is not None and fvg.get("lifecycle_state") != "ACTIVE":
                    self.add("QUALIFICATION", "FVG_NOT_ACTIVE", "FVG_EVENT", str(fvg.get("fvg_id", "")),
                             base + "/fvg_event_id", "C1/C2 requires an ACTIVE FVG at the qualification cutoff.")
                bias = self.resolve("HTF_BIAS_SNAPSHOT", str(qualification.get("htf_bias_snapshot_id", "")), "", None,
                                    base + "/htf_bias_snapshot_id")
                if bias is not None:
                    if bias.get("instrument_id"):
                        instrument_ids.add(str(bias.get("instrument_id")))
                    if bias.get("timeframe") != "H1":
                        self.add("QUALIFICATION", "C1_C2_HTF_BIAS_NOT_H1", "HTF_BIAS_SNAPSHOT",
                                 str(bias.get("snapshot_id", "")), base + "/htf_bias_snapshot_id",
                                 "C1/C2 requires H1 bias; H4 remains descriptive only.")
                    if cisd is not None and cisd.get("instrument_id"):
                        self._validate_h1_bias_projection(bias, str(qualification.get("dataset_lineage_id", "")),
                            str(cisd.get("instrument_id")), str(direction), cutoff, evaluation_time,
                            manifest, requested_scopes, base + "/htf_bias_snapshot_id")
                    if bias.get("symbol"):
                        symbols.add(str(bias.get("symbol")))
            if len(symbols) > 1:
                self.add("QUALIFICATION", "MODEL_EVIDENCE_SYMBOL_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                         base, "All symbol-bearing evidence records must identify the same descriptive symbol.")
            if len(instrument_ids) > 1:
                self.add("QUALIFICATION", "MODEL_EVIDENCE_INSTRUMENT_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                         base, "All strategy evidence records must identify the same canonical instrument.")
            if len(timeframes) > 1:
                self.add("QUALIFICATION", "MODEL_EVIDENCE_TIMEFRAME_MISMATCH", "MODEL_QUALIFICATION", qualification_id,
                         base, "CISD, Sweep, Displacement and FVG evidence must share one compatible setup timeframe; H1 bias/MSS is a separate structural role.")
            mss_event_id = qualification.get("mss_event_id")
            if model_id == "C2" or (model_id == "C1" and "mss_event_id" in qualification and mss_event_id is not None):
                mss_event = self.by_event_id.get(str(mss_event_id or ""))
                if str(mss_event_id or "") in self.invalid_event_ids:
                    mss_event = None
                if mss_event is None or mss_event.get("envelope", {}).get("event_type") != "MSS_ROLE_ACCEPTED":
                    self.add("QUALIFICATION", "QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", "MODEL_QUALIFICATION", qualification_id,
                             base + "/mss_event_id", "C2 and optional C1 MSS must reference exact MSS_ROLE_ACCEPTED EventEnvelope.event_id.", "BLOCKER")
                elif context is not None:
                    mss_payload = mss_event.get("payload", {})
                    if mss_event.get("envelope", {}).get("dataset_lineage_id") != qualification.get("dataset_lineage_id") or mss_payload.get("direction") != direction:
                        self.add("QUALIFICATION", "QUALIFICATION_MSS_SCOPE_OR_DIRECTION_MISMATCH", "MSS_ROLE_ACCEPTED",
                                 str(mss_event_id), base + "/mss_event_id", "Accepted MSS must match qualification lineage and direction.")
                    bias_id = qualification.get("htf_bias_snapshot_id")
                    bias = self.resolve("HTF_BIAS_SNAPSHOT", str(bias_id or ""), "", None, base + "/htf_bias_snapshot_id")
                    if bias is not None and bias.get("structural_transition_snapshot_id") != mss_payload.get("accepted_transition_snapshot_id"):
                        self.add("QUALIFICATION", "QUALIFICATION_MSS_H1_TRANSITION_MISMATCH", "MSS_ROLE_ACCEPTED",
                                 str(mss_event_id), base + "/mss_event_id",
                                 "H1 bias must project the exact accepted_transition_snapshot_id of the qualifying MSS event.")
                    pre_snapshot = self._resolve_snapshot(str(qualification.get("dataset_lineage_id", "")),
                        str(mss_payload.get("pre_transition_snapshot_id", "")), base + "/mss_event_id/pre_transition_snapshot_id")
                    accepted_snapshot = self._resolve_snapshot(str(qualification.get("dataset_lineage_id", "")),
                        str(mss_payload.get("accepted_transition_snapshot_id", "")), base + "/mss_event_id/accepted_transition_snapshot_id")
                    if pre_snapshot is not None:
                        if pre_snapshot[1].get("timeframe") != "H1":
                            self.add("QUALIFICATION", "QUALIFICATION_MSS_PRE_SNAPSHOT_NOT_H1", "MSS_ROLE_ACCEPTED",
                                     str(mss_event_id), base + "/mss_event_id", "C2 MSS pre-transition snapshot must be H1.")
                        expected_pre = "BEARISH" if direction == "BULLISH" else "BULLISH"
                        if pre_snapshot[1].get("structural_direction") != expected_pre:
                            self.add("QUALIFICATION", "QUALIFICATION_MSS_PRE_DIRECTION_MISMATCH", "MSS_ROLE_ACCEPTED",
                                     str(mss_event_id), base + "/mss_event_id", "C2 MSS pre-snapshot direction must be opposite the qualification direction.")
                    if accepted_snapshot is not None:
                        if accepted_snapshot[1].get("timeframe") != "H1":
                            self.add("QUALIFICATION", "QUALIFICATION_MSS_ACCEPTED_SNAPSHOT_NOT_H1", "MSS_ROLE_ACCEPTED",
                                     str(mss_event_id), base + "/mss_event_id", "C2 MSS accepted transition snapshot must be H1.")
                        if accepted_snapshot[1].get("structural_direction") != direction:
                            self.add("QUALIFICATION", "QUALIFICATION_MSS_ACCEPTED_DIRECTION_MISMATCH", "MSS_ROLE_ACCEPTED",
                                     str(mss_event_id), base + "/mss_event_id", "C2 accepted H1 snapshot direction must match qualification.")
                        if bias is not None and accepted_snapshot[1].get("instrument", {}).get("instrument_id") != bias.get("instrument_id"):
                            self.add("QUALIFICATION", "QUALIFICATION_MSS_ACCEPTED_INSTRUMENT_MISMATCH", "MSS_ROLE_ACCEPTED",
                                     str(mss_event_id), base + "/mss_event_id", "C2 accepted H1 snapshot instrument must match the H1 bias snapshot.")
                    if mss_payload.get("evaluation_cutoff") != cutoff:
                        self.add("QUALIFICATION", "QUALIFICATION_MSS_CUTOFF_MISMATCH", "MSS_ROLE_ACCEPTED",
                                 str(mss_event_id), base + "/mss_event_id", "Accepted MSS evaluation cutoff must equal qualification cutoff.")
                    self._event_available_by(mss_event, cutoff, base + "/mss_event_id")
                    self._event_available_by(mss_event, evaluation_time, base + "/mss_event_id")
            elif model_id == "C2":
                self.add("QUALIFICATION", "C2_MSS_REQUIRED", "MODEL_QUALIFICATION", qualification_id, base + "/mss_event_id",
                         "C2 requires an accepted H1 MSS event.", "BLOCKER")
            new_findings = self.findings[finding_start:]
            resolver_status = "VERIFIED" if not new_findings else (
                "BLOCKED" if any(item["severity"] == "BLOCKER" for item in new_findings) else "FAILED"
            )
            self.qualification_results.append({"qualification_id": qualification_id, "model_id": model_id,
                                               "resolver_status": resolver_status, "declared_decision": "QUALIFIED",
                                               "finding_count": len(new_findings)})

    def run(self) -> dict[str, Any]:
        self.validate_envelope()
        self.validate_records()
        self.validate_hashes()

        if not self.bundle.get("validation_context_requests"):
            self.add("CONTEXT", "CONTEXT_REQUEST_REQUIRED", "validation_context_requests", "",
                     "/validation_context_requests",
                     "A cross-record validation bundle must contain at least one explicit Context Request.", "BLOCKER")
        if not self.bundle.get("validation_contexts"):
            self.add("CONTEXT", "VALIDATION_CONTEXT_REQUIRED", "validation_contexts", "",
                     "/validation_contexts",
                     "A cross-record validation bundle must contain at least one sealed Validation Context.", "BLOCKER")

        # Event identity is independently verified using the frozen Phase 4F recipe.
        events = self.bundle.get("domain_events", [])
        if isinstance(events, list) and events:
            try:
                identity_findings = validate_identity_events(events)
                for finding in identity_findings:
                    failed_event_id = finding.get("event_id", "")
                    self.invalid_event_ids.add(failed_event_id)
                    for event in events:
                        if isinstance(event, dict) and isinstance(event.get("envelope"), dict) and event["envelope"].get("event_id") == failed_event_id:
                            self.invalid_record_keys.add(_record_identity("domain_events", event))
                    self.add("IDENTITY", finding["code"], "domain_events", failed_event_id,
                             finding.get("path", ""), finding.get("message", "Event identity failed."))
            except IdentityError as exc:
                self.add("IDENTITY", "EVENT_IDENTITY_BLOCKED", "domain_events", "", "/domain_events", str(exc), "BLOCKER")

        if isinstance(events, list) and events:
            semantic_report = SemanticValidator(
                {"bundle_id": self.bundle.get("bundle_id", ""), "bundle_version": self.bundle.get("bundle_version", ""), "events": events},
                self.event_schema,
            ).run()
            for finding in semantic_report.get("findings", []):
                self.add("PHASE4E", finding.get("code", "SEMANTIC_FINDING"), "domain_events",
                         finding.get("event_id", ""), finding.get("path", ""),
                         finding.get("message", "Phase 4E prerequisite semantic finding."))

        self.build_indexes()
        self.validate_dataset_manifests()
        self.validate_source_evidence()
        # Resolve all event-plane invariants before finalizing Context status.
        # Context readiness includes the complete source-event bundle closure.
        self.validate_protected_levels()
        self.validate_bos_and_consumption()
        self.validate_contexts()
        self.validate_qualifications()
        self.findings.sort(key=lambda item: (
            item["stage"], item["code"], item["path"], item["record_type"], item["record_id"],
            _canonical(item["related_refs"]), item["message"],
        ))
        errors = sum(1 for item in self.findings if item["severity"] == "ERROR")
        blockers = sum(1 for item in self.findings if item["severity"] == "BLOCKER")
        if errors:
            status = "CROSS_RECORD_VALIDATION_FAILED"
        elif blockers:
            status = "CROSS_RECORD_VALIDATION_BLOCKED"
        else:
            status = "CROSS_RECORD_VALIDATION_PASSED"
        result_core = {
            "bundle_id": self.bundle.get("bundle_id", ""),
            "resolver_id": RESOLVER_ID,
            "resolver_version": RESOLVER_VERSION,
            "overall_status": status,
            "context_results": self.context_results,
            "qualification_results": self.qualification_results,
            "findings": self.findings,
            "summary_counts": {
                "collections": len(COLLECTIONS),
                "records": sum(len(self.bundle.get(name, [])) for name in COLLECTIONS if isinstance(self.bundle.get(name), list)),
                "indexed_records": len(self.index),
                "context_count": len(self.context_results),
                "qualification_count": len(self.qualification_results),
                "exact_duplicates": sum(self.duplicates.values()),
                "legacy_unverified_qualifications": len(self.legacy_qualifications),
                "errors": errors,
                "blockers": blockers,
            },
        }
        digest = hashlib.sha256(_canonical(result_core).encode("utf-8")).hexdigest()
        return {"report_id": f"qf-cisd-cross-record:sha256:{digest}", "report_version": "1.0.0", **result_core}


def load_json(path: Path) -> Any:
    return strict_json_loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="RP-07 Phase 5B-4 read-only cross-record resolver.")
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        bundle = load_json(args.bundle)
        evidence_schema = load_json(EVIDENCE_SCHEMA_PATH)
        event_schema = load_json(EVENT_SCHEMA_PATH)
        jsonschema.Draft202012Validator.check_schema(evidence_schema)
        jsonschema.Draft202012Validator.check_schema(event_schema)
    except (OSError, UnicodeError, ValueError, IdentityError) as exc:
        print(f"CROSS_RECORD_VALIDATION_BLOCKED: {type(exc).__name__}: {exc}")
        return 2
    except Exception as exc:
        print(f"CROSS_RECORD_VALIDATION_BLOCKED: prerequisite load failed: {type(exc).__name__}: {exc}")
        return 2

    try:
        report = CrossRecordResolver(bundle, evidence_schema, event_schema).run()
    except Exception as exc:
        print(f"CROSS_RECORD_VALIDATION_BLOCKED: resolver execution failed: {type(exc).__name__}: {exc}")
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["overall_status"] == "CROSS_RECORD_VALIDATION_PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
