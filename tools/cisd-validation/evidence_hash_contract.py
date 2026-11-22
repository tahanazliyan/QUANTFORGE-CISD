"""RP-07 Phase 5B-3B immutable evidence content-hash recipes, version 1.0.0."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from dataclasses import dataclass
from typing import Any

try:
    import rfc8785
except ImportError as exc:  # pragma: no cover - environment gate
    raise RuntimeError("RFC8785_DEPENDENCY_MISSING: install requirements-identity.txt") from exc


@dataclass(frozen=True)
class RecipeSpec:
    recipe_field: str
    record_id_field: str
    included_fields: tuple[str, ...]
    required_fields: tuple[str, ...]
    allow_recorded_at: bool = True
    simple_string_sets: tuple[str, ...] = ()


def _spec(
    recipe_field: str,
    record_id_field: str,
    fields: str,
    required: str,
    *,
    allow_recorded_at: bool = True,
    simple_string_sets: tuple[str, ...] = (),
) -> RecipeSpec:
    return RecipeSpec(
        recipe_field=recipe_field,
        record_id_field=record_id_field,
        included_fields=tuple(fields.split()),
        required_fields=tuple(required.split()),
        allow_recorded_at=allow_recorded_at,
        simple_string_sets=simple_string_sets,
    )


HASH_RECIPE_VERSION = "1.0.0"

RECIPES: dict[str, RecipeSpec] = {
    "REGISTRY_ARTIFACT": _spec(
        "registry_hash_recipe_version", "artifact_id",
        "artifact_type artifact_id artifact_version artifact_schema_version scope "
        "effective_from effective_to artifact_body provenance",
        "artifact_type artifact_id artifact_version artifact_schema_version scope "
        "effective_from artifact_body provenance",
    ),
    "DATASET_MANIFEST": _spec(
        "manifest_hash_recipe_version", "manifest_id",
        "manifest_id manifest_version manifest_schema_version dataset_lineage_id lineage_mode "
        "parent_manifest_ref parent_dataset_lineage_id source_feed_id source_adapter_id "
        "source_adapter_version coverage_scopes evaluation_cutoff availability_basis_policy_ref "
        "calendar_artifact_refs instrument_specification_artifact_refs "
        "source_revision_selection_policy_ref source_revision_index_ref coverage_ledger_ref "
        "synchronization_evidence_refs correction_set_refs provenance",
        "manifest_id manifest_version manifest_schema_version dataset_lineage_id lineage_mode "
        "source_feed_id source_adapter_id source_adapter_version coverage_scopes evaluation_cutoff "
        "availability_basis_policy_ref calendar_artifact_refs instrument_specification_artifact_refs "
        "source_revision_selection_policy_ref source_revision_index_ref coverage_ledger_ref "
        "synchronization_evidence_refs correction_set_refs provenance",
    ),
    "SOURCE_REVISION_INDEX": _spec(
        "index_hash_recipe_version", "index_id",
        "index_id index_version index_schema_version dataset_lineage_id source_feed_id entries "
        "revision_entry_count",
        "index_id index_version index_schema_version dataset_lineage_id source_feed_id entries "
        "revision_entry_count",
    ),
    "COVERAGE_LEDGER": _spec(
        "ledger_hash_recipe_version", "ledger_id",
        "ledger_id ledger_version ledger_schema_version coverage_scope "
        "expected_slot_generator_version expected_slots non_trading_intervals accounting_status "
        "source_data_status coverage_counts",
        "ledger_id ledger_version ledger_schema_version coverage_scope "
        "expected_slot_generator_version expected_slots non_trading_intervals accounting_status "
        "source_data_status coverage_counts",
    ),
    "SOURCE_OBSERVATION": _spec(
        "observation_hash_recipe_version", "observation_id",
        "observation_id record_schema_version source_feed_id source_endpoint_id source_adapter_id "
        "source_adapter_version source_capability_profile_ref instrument_id provider_symbol timeframe "
        "bar_key raw_payload_ref raw_payload_hash acquisition_attempt_id correlation_id "
        "acquisition_started_at acquisition_completed_at observed_receipt_time clock_provenance "
        "provider_publication_time response_status transport_status source_error_codes "
        "raw_finality_indicators raw_readiness_indicators provider_revision_id",
        "observation_id record_schema_version source_feed_id source_endpoint_id source_adapter_id "
        "source_adapter_version source_capability_profile_ref instrument_id provider_symbol timeframe "
        "bar_key raw_payload_ref raw_payload_hash acquisition_attempt_id correlation_id "
        "acquisition_started_at acquisition_completed_at clock_provenance response_status "
        "transport_status source_error_codes raw_finality_indicators raw_readiness_indicators",
        simple_string_sets=("source_error_codes",),
    ),
    "SOURCE_CAPABILITY_PROFILE": _spec(
        "profile_hash_recipe_version", "profile_id",
        "profile_id profile_version profile_schema_version source_feed_id source_adapter_id "
        "source_adapter_version applicability_scope supported_timeframes finality_evidence_classes "
        "receipt_clock_capabilities revision_identity_capability synchronization_capabilities "
        "evidence_grammar_version approval_provenance",
        "profile_id profile_version profile_schema_version source_feed_id source_adapter_id "
        "source_adapter_version applicability_scope supported_timeframes finality_evidence_classes "
        "receipt_clock_capabilities revision_identity_capability synchronization_capabilities "
        "evidence_grammar_version approval_provenance",
        simple_string_sets=(
            "supported_timeframes", "finality_evidence_classes",
            "receipt_clock_capabilities", "synchronization_capabilities",
        ),
    ),
    "SOURCE_ADMISSION_ASSESSMENT": _spec(
        "admission_hash_recipe_version", "assessment_id",
        "assessment_id record_schema_version observation_refs source_revision_ref source_feed_id "
        "source_lineage_id instrument_id timeframe bar_key calendar_artifact_ref "
        "instrument_specification_artifact_ref source_admission_policy_ref "
        "source_capability_profile_ref availability_basis availability_assumption_policy_ref availability_time receipt_evidence_ref "
        "market_bar_closure_outcome source_finality_class finality_outcome "
        "synchronization_assessment_ref evaluation_cutoff assessment_time decision reason_codes "
        "validator_version",
        "assessment_id record_schema_version observation_refs source_revision_ref source_feed_id "
        "source_lineage_id instrument_id timeframe bar_key calendar_artifact_ref "
        "instrument_specification_artifact_ref source_admission_policy_ref "
        "source_capability_profile_ref availability_basis market_bar_closure_outcome "
        "source_finality_class finality_outcome synchronization_assessment_ref evaluation_cutoff "
        "assessment_time decision reason_codes validator_version",
        simple_string_sets=("reason_codes",),
    ),
    "SOURCE_SYNCHRONIZATION_ASSESSMENT": _spec(
        "synchronization_hash_recipe_version", "assessment_id",
        "assessment_id record_schema_version source_feed_id source_capability_profile_ref "
        "source_adapter_id source_adapter_version instrument_id provider_symbol timeframe "
        "requested_range acquisition_attempt_refs calendar_artifact_ref source_revision_snapshot_ref "
        "returned_bounds expected_count returned_count missing_ranges readiness_outcome reason_codes "
        "assessment_time validator_version",
        "assessment_id record_schema_version source_feed_id source_capability_profile_ref "
        "source_adapter_id source_adapter_version instrument_id provider_symbol timeframe "
        "requested_range acquisition_attempt_refs calendar_artifact_ref source_revision_snapshot_ref "
        "returned_bounds expected_count returned_count missing_ranges readiness_outcome reason_codes "
        "assessment_time validator_version",
        simple_string_sets=("reason_codes",),
    ),
    "VALIDATION_CONTEXT_REQUEST": _spec(
        "context_request_hash_recipe_version", "context_request_id",
        "context_request_id context_request_schema_version dataset_lineage_id dataset_manifest_ref "
        "replay_manifest_ref replay_mode evaluation_cutoff requested_scopes specialist_id "
        "consumer_profile_id required_invariant_ids required_policy_refs required_contract_refs "
        "source_event_bundle_refs requested_market_time_interval validation_run_id resolver_version",
        "context_request_id context_request_schema_version dataset_lineage_id dataset_manifest_ref "
        "replay_mode evaluation_cutoff requested_scopes specialist_id consumer_profile_id "
        "required_invariant_ids required_policy_refs required_contract_refs source_event_bundle_refs "
        "requested_market_time_interval validation_run_id resolver_version",
        simple_string_sets=("required_invariant_ids",),
    ),
    "VALIDATION_CONTEXT": _spec(
        "context_hash_recipe_version", "context_id",
        "context_id context_schema_version context_request_id resolver_version dataset_manifest_ref "
        "dataset_lineage_id lineage_mode replay_mode replay_manifest_ref evaluation_cutoff "
        "requested_scopes resolved_registry_artifact_refs resolved_policy_refs "
        "source_revision_index_ref coverage_ledger_refs source_admission_evidence_refs "
        "source_synchronization_evidence_refs rp06_evidence_refs specialist_id consumer_profile_id "
        "required_invariant_ids component_resolutions context_status",
        "context_id context_schema_version context_request_id resolver_version dataset_manifest_ref "
        "dataset_lineage_id lineage_mode replay_mode evaluation_cutoff requested_scopes "
        "resolved_registry_artifact_refs resolved_policy_refs source_revision_index_ref "
        "coverage_ledger_refs source_admission_evidence_refs source_synchronization_evidence_refs "
        "rp06_evidence_refs specialist_id consumer_profile_id required_invariant_ids "
        "component_resolutions context_status",
        simple_string_sets=("required_invariant_ids",),
    ),
    "MODEL_QUALIFICATION": _spec(
        "qualification_hash_recipe_version", "qualification_id",
        "qualification_id parent_setup_id model_id model_version direction evaluation_time "
        "availability_time decision reason_codes cisd_event_id sweep_event_id "
        "displacement_evidence_id fvg_event_id htf_bias_snapshot_id mss_event_id configuration_hash "
        "qualification_schema_version evaluation_cutoff qualification_policy_ref dataset_manifest_ref "
        "dataset_lineage_id replay_mode validation_context_ref qualification_validator_version "
        "pending_prerequisite_refs",
        "qualification_id parent_setup_id model_id model_version direction evaluation_time "
        "availability_time decision reason_codes qualification_schema_version evaluation_cutoff "
        "qualification_policy_ref dataset_manifest_ref dataset_lineage_id replay_mode "
        "validation_context_ref qualification_validator_version",
        allow_recorded_at=False,
        simple_string_sets=("reason_codes",),
    ),
}

_HEX_256 = re.compile(r"^[0-9a-f]{64}$")


class EvidenceHashError(ValueError):
    """A fail-closed evidence hash input or recipe error."""


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceHashError(f"HASH_DUPLICATE_JSON_MEMBER:{key}")
        result[key] = value
    return result


def strict_json_loads(source: str) -> Any:
    try:
        value = json.loads(
            source,
            object_pairs_hook=_reject_duplicate_pairs,
            parse_constant=lambda token: (_ for _ in ()).throw(
                EvidenceHashError(f"HASH_NON_FINITE_NUMBER:{token}")
            ),
        )
    except EvidenceHashError:
        raise
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise EvidenceHashError(f"HASH_INVALID_JSON:{exc}") from exc
    validate_json_value(value)
    return value


def validate_json_value(value: Any, path: str = "$") -> None:
    if value is None or isinstance(value, (bool, str)):
        if isinstance(value, str):
            try:
                value.encode("utf-8", errors="strict")
            except UnicodeEncodeError as exc:
                raise EvidenceHashError(f"HASH_INVALID_UNICODE:{path}") from exc
        return
    if isinstance(value, int) and not isinstance(value, bool):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise EvidenceHashError(f"HASH_NON_FINITE_NUMBER:{path}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate_json_value(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise EvidenceHashError(f"HASH_NON_STRING_OBJECT_KEY:{path}")
            validate_json_value(key, f"{path}.<key>")
            validate_json_value(item, f"{path}.{key}")
        return
    raise EvidenceHashError(f"HASH_NON_JSON_VALUE:{path}:{type(value).__name__}")


def _validate_simple_string_sets(record_type: str, record: dict[str, Any], spec: RecipeSpec) -> None:
    for field in spec.simple_string_sets:
        if field not in record:
            continue
        values = record[field]
        if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
            raise EvidenceHashError(f"HASH_SET_SHAPE_INVALID:{record_type}:{field}")
        if len(values) != len(set(values)):
            raise EvidenceHashError(f"HASH_DUPLICATE_SET_MEMBER:{record_type}:{field}")
        if values != sorted(values):
            raise EvidenceHashError(f"HASH_SET_ORDER_INVALID:{record_type}:{field}")


def build_hash_projection(record_type: str, record: dict[str, Any]) -> dict[str, Any]:
    if record_type not in RECIPES:
        raise EvidenceHashError(f"UNSUPPORTED_HASH_RECORD_TYPE:{record_type}")
    if not isinstance(record, dict):
        raise EvidenceHashError("HASH_RECORD_NOT_OBJECT")

    spec = RECIPES[record_type]
    if spec.recipe_field not in record:
        raise EvidenceHashError(f"HASH_RECIPE_FIELD_MISSING:{spec.recipe_field}")
    recipe_version = record[spec.recipe_field]
    if recipe_version != HASH_RECIPE_VERSION:
        raise EvidenceHashError(f"UNSUPPORTED_HASH_RECIPE:{record_type}:{recipe_version}")

    missing = [field for field in spec.required_fields if field not in record]
    if missing:
        raise EvidenceHashError(
            "HASH_REQUIRED_MEMBER_MISSING:" + record_type + ":" + ",".join(missing)
        )

    allowed = set(spec.included_fields) | {spec.recipe_field, "content_hash"}
    if spec.allow_recorded_at:
        allowed.add("recorded_at")
    unknown = sorted(set(record) - allowed)
    if unknown:
        raise EvidenceHashError(
            "HASH_UNKNOWN_MEMBER:" + record_type + ":" + ",".join(unknown)
        )

    record_id = record.get(spec.record_id_field)
    if not isinstance(record_id, str) or not record_id.strip():
        raise EvidenceHashError(f"HASH_RECORD_ID_MISSING:{record_type}:{spec.record_id_field}")

    _validate_simple_string_sets(record_type, record, spec)
    projected_record = {
        field: copy.deepcopy(record[field])
        for field in spec.included_fields
        if field in record
    }
    projection = {
        "hash_recipe_version": recipe_version,
        "record_type": record_type,
        "record": projected_record,
    }
    validate_json_value(projection)
    return projection


def canonical_projection_bytes(projection: dict[str, Any]) -> bytes:
    if not isinstance(projection, dict):
        raise EvidenceHashError("HASH_PROJECTION_NOT_OBJECT")
    validate_json_value(projection)
    try:
        result = rfc8785.dumps(projection)
    except Exception as exc:
        raise EvidenceHashError(
            f"HASH_JCS_CANONICALIZATION_FAILED:{type(exc).__name__}:{exc}"
        ) from exc
    if not isinstance(result, bytes):
        raise EvidenceHashError("HASH_JCS_RETURNED_NON_BYTES")
    return result


def compute_record_content_hash(record_type: str, record: dict[str, Any]) -> str:
    projection = build_hash_projection(record_type, record)
    canonical = canonical_projection_bytes(projection)
    return hashlib.sha256(canonical).hexdigest()


def verify_record_content_hash(record_type: str, record: dict[str, Any]) -> tuple[bool, str, str]:
    stored = record.get("content_hash", "") if isinstance(record, dict) else ""
    if not isinstance(stored, str) or not _HEX_256.fullmatch(stored):
        raise EvidenceHashError(f"CONTENT_HASH_FORMAT_INVALID:{record_type}")
    expected = compute_record_content_hash(record_type, record)
    return stored == expected, stored, expected


def hash_projection_known_answer(projection: dict[str, Any]) -> tuple[bytes, str]:
    canonical = canonical_projection_bytes(projection)
    return canonical, hashlib.sha256(canonical).hexdigest()
