"""RP-07 Phase 4F canonical event identity recipe 1.0.0."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

try:
    import rfc8785
except ImportError as exc:  # pragma: no cover - environment gate
    raise RuntimeError("RFC8785_DEPENDENCY_MISSING: install requirements-identity.txt") from exc

IDENTITY_RECIPE_VERSION = "1.0.0"
EVENT_TYPES = frozenset({
    "SOURCE_CANDLE_REVISION", "SOURCE_CORRECTION", "SWING_CONFIRMATION",
    "STRUCTURAL_BREAK", "STRUCTURAL_TRANSITION_SNAPSHOT", "BOS_ROLE",
    "MSS_CANDIDATE", "MSS_ROLE_ACCEPTED", "CONSUMPTION_RECORDED",
    "LIFECYCLE_TRANSITION", "FRESHNESS_ASSESSMENT",
    "CONSUMER_ELIGIBILITY_DECISION", "DEPENDENCY_EDGE_RECORDED",
    "INVALIDATION_RECORDED", "REEVALUATION_RECORDED", "REPLAY_MANIFEST",
})
REQUIRED_ENVELOPE_FIELDS = (
    "identity_recipe_version", "event_type", "semantic_contract_id",
    "semantic_contract_version", "availability_basis",
)
OPTIONAL_PROJECTION_FIELDS = (
    "policy_refs", "source_lineage_id", "dataset_lineage_id",
    "replay_manifest_id", "availability_time", "availability_assumption_ref",
)
EXCLUDED_ENVELOPE_FIELDS = frozenset({
    "event_id", "schema_version", "producer_id", "producer_version",
    "recorded_at", "causation_event_ids", "correlation_id",
})
ALLOWED_ENVELOPE_FIELDS = frozenset(
    REQUIRED_ENVELOPE_FIELDS + OPTIONAL_PROJECTION_FIELDS
) | EXCLUDED_ENVELOPE_FIELDS


class IdentityError(ValueError):
    """A fail-closed identity input or recipe error."""


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise IdentityError(f"DUPLICATE_JSON_MEMBER:{key}")
        result[key] = value
    return result


def strict_json_loads(text: str) -> Any:
    try:
        value = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_pairs,
            parse_constant=lambda token: (_ for _ in ()).throw(
                IdentityError(f"NON_FINITE_NUMBER:{token}")
            ),
        )
    except IdentityError:
        raise
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise IdentityError(f"INVALID_JSON:{exc}") from exc
    validate_ijson_value(value)
    return value


def validate_ijson_value(value: Any, path: str = "$") -> None:
    if value is None or isinstance(value, (bool, str)):
        if isinstance(value, str):
            try:
                value.encode("utf-8", errors="strict")
            except UnicodeEncodeError as exc:
                raise IdentityError(f"INVALID_UNICODE:{path}") from exc
        return
    if isinstance(value, int) and not isinstance(value, bool):
        # JCS number serialization is based on IEEE-754 binary64. The
        # canonicalizer itself rejects integers outside its supported domain.
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise IdentityError(f"NON_FINITE_NUMBER:{path}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate_ijson_value(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise IdentityError(f"NON_STRING_OBJECT_KEY:{path}")
            validate_ijson_value(key, f"{path}.<key>")
            validate_ijson_value(item, f"{path}.{key}")
        return
    raise IdentityError(f"NON_JSON_VALUE:{path}:{type(value).__name__}")


def build_identity_projection(event: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(event, dict):
        raise IdentityError("EVENT_NOT_OBJECT")
    envelope = event.get("envelope")
    payload = event.get("payload")
    if not isinstance(envelope, dict):
        raise IdentityError("ENVELOPE_NOT_OBJECT")
    if not isinstance(payload, dict):
        raise IdentityError("PAYLOAD_NOT_OBJECT")

    missing = [field for field in REQUIRED_ENVELOPE_FIELDS if field not in envelope]
    if missing:
        raise IdentityError("REQUIRED_ENVELOPE_FIELD_MISSING:" + ",".join(missing))
    unknown = sorted(set(envelope) - ALLOWED_ENVELOPE_FIELDS)
    if unknown:
        raise IdentityError("UNRECOGNIZED_ENVELOPE_MEMBER:" + ",".join(unknown))

    recipe = envelope["identity_recipe_version"]
    if recipe != IDENTITY_RECIPE_VERSION:
        raise IdentityError(f"UNSUPPORTED_IDENTITY_RECIPE:{recipe}")

    event_type = envelope["event_type"]
    if event_type not in EVENT_TYPES:
        raise IdentityError(f"UNKNOWN_EVENT_TYPE:{event_type}")
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", event_type):
        raise IdentityError(f"INVALID_EVENT_TYPE_TOKEN:{event_type}")

    projection: dict[str, Any] = {
        "identity_recipe_version": recipe,
        "event_type": event_type,
        "semantic_contract_id": envelope["semantic_contract_id"],
        "semantic_contract_version": envelope["semantic_contract_version"],
        "availability_basis": envelope["availability_basis"],
        "payload": payload,
    }
    for field in OPTIONAL_PROJECTION_FIELDS:
        if field in envelope:
            projection[field] = envelope[field]

    validate_ijson_value(projection)
    return projection


def canonical_projection_bytes(event: dict[str, Any]) -> bytes:
    projection = build_identity_projection(event)
    try:
        result = rfc8785.dumps(projection)
    except Exception as exc:
        raise IdentityError(f"JCS_CANONICALIZATION_FAILED:{type(exc).__name__}:{exc}") from exc
    if not isinstance(result, bytes):
        raise IdentityError("JCS_LIBRARY_RETURNED_NON_BYTES")
    return result


def expected_event_id(event: dict[str, Any]) -> str:
    canonical = canonical_projection_bytes(event)
    digest = hashlib.sha256(canonical).hexdigest()
    event_type = event["envelope"]["event_type"]
    family = event_type.lower().replace("_", "-")
    return f"qf-cisd:{family}:sha256:{digest}"


def verify_event_identity(event: dict[str, Any]) -> tuple[bool, str, str]:
    envelope = event.get("envelope", {}) if isinstance(event, dict) else {}
    stored = envelope.get("event_id", "")
    expected = expected_event_id(event)
    return stored == expected, stored, expected


def validate_identity_events(events: list[dict[str, Any]]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    seen: dict[str, tuple[str, dict[str, Any]]] = {}
    for index, event in enumerate(events):
        event_id = ""
        try:
            envelope = event.get("envelope", {})
            event_id = envelope.get("event_id", "")
            expected = expected_event_id(event)
            if event_id != expected:
                findings.append({
                    "severity": "ERROR",
                    "code": "EVENT_ID_MISMATCH",
                    "event_id": str(event_id),
                    "path": f"/events/{index}/envelope/event_id",
                    "message": f"Stored event_id does not match recipe 1.0.0; expected {expected}.",
                })
            canonical = canonical_projection_bytes(event)
            prior = seen.get(str(event_id))
            if prior and prior[0] != canonical.hex():
                findings.append({
                    "severity": "ERROR",
                    "code": "IDENTITY_CONFLICT",
                    "event_id": str(event_id),
                    "path": f"/events/{index}/envelope/event_id",
                    "message": "The same stored event_id is associated with a different identity projection.",
                })
            else:
                seen[str(event_id)] = (canonical.hex(), event)
        except IdentityError as exc:
            findings.append({
                "severity": "ERROR",
                "code": str(exc).split(":", 1)[0],
                "event_id": str(event_id),
                "path": f"/events/{index}",
                "message": str(exc),
            })
    findings.sort(key=lambda item: (
        item["event_id"], item["code"], item["path"], item["message"]
    ))
    return findings
