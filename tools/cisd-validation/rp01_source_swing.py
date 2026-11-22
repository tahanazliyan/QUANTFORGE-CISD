"""RP-01 source-candle admission preflight and deterministic 3/3 Swing geometry.

This module is source-neutral. It never invents provider finality, receipt time,
calendar slots, historical tick sizes, or source-selection policy semantics.
Resolved evidence is supplied explicitly by the caller; unresolved inputs fail closed.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping, Sequence

VALIDATOR_VERSION = "0.1.0"
DECIMAL_PATTERN = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True, order=True)
class Finding:
    code: str
    path: str
    severity: str
    message: str


@dataclass(frozen=True)
class SwingCandidate:
    swing_type: str
    pivot_candle_revision_id: str
    source_window_candle_revision_ids: tuple[str, ...]
    pivot_window_index: int
    pivot_price: str
    pivot_time: str
    confirmation_candle_revision_id: str
    confirmation_time: str
    availability_time: str
    instrument_id: str
    timeframe: str
    source_feed_id: str
    source_lineage_id: str
    dataset_lineage_id: str
    calendar_id: str
    calendar_version: str
    left_confirmation_count: int = 3
    right_confirmation_count: int = 3


@dataclass(frozen=True)
class SwingEvaluation:
    status: str
    candidates: tuple[SwingCandidate, ...]
    findings: tuple[Finding, ...]
    validator_version: str = VALIDATOR_VERSION


def _finding(code: str, path: str, message: str, severity: str = "BLOCKER") -> Finding:
    return Finding(code=code, path=path, severity=severity, message=message)


def _utc(value: Any, path: str, findings: list[Finding]) -> datetime | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        findings.append(_finding("SOURCE_TIMESTAMP_NOT_CANONICAL_UTC", path,
                                 "Timestamp must be an ISO-8601 UTC string ending in Z."))
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        findings.append(_finding("SOURCE_TIMESTAMP_INVALID", path, "Timestamp is not valid ISO-8601."))
        return None
    if parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        findings.append(_finding("SOURCE_TIMESTAMP_NOT_UTC", path, "Timestamp offset must be UTC."))
        return None
    return parsed


def _decimal(value: Any, path: str, findings: list[Finding]) -> Decimal | None:
    if not isinstance(value, str) or not DECIMAL_PATTERN.fullmatch(value):
        findings.append(_finding("SOURCE_PRICE_NOT_CANONICAL_DECIMAL", path,
                                 "Price must be a canonical decimal string; floats are prohibited."))
        return None
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        findings.append(_finding("SOURCE_PRICE_INVALID", path, "Price cannot be parsed as Decimal."))
        return None
    if not parsed.is_finite():
        findings.append(_finding("SOURCE_PRICE_NON_FINITE", path, "Price must be finite."))
        return None
    return parsed


def _exact_ref(value: Any, expected: Mapping[str, Any]) -> bool:
    return isinstance(value, Mapping) and all(value.get(k) == v for k, v in expected.items())


def _validate_candle(candle: Mapping[str, Any], context: Mapping[str, Any],
                     index: int, findings: list[Finding]) -> dict[str, Any] | None:
    prefix = f"candles[{index}]"
    required = (
        "candle_revision_id", "source_observation_id", "source_feed_id",
        "instrument", "timeframe", "bar_open_time", "bar_close_time",
        "ohlc", "instrument_specification_snapshot", "calendar_reference",
        "content_hash", "source_revision_identity", "availability_basis", "availability_time",
    )
    missing = [name for name in required if name not in candle]
    if missing:
        findings.append(_finding("SOURCE_CANDLE_FIELD_MISSING", prefix,
                                 "Missing fields: " + ",".join(missing)))
        return None

    for name, expected in (
        ("source_feed_id", context.get("source_feed_id")),
        ("timeframe", context.get("timeframe")),
    ):
        if expected is None:
            findings.append(_finding("SOURCE_CONTEXT_FIELD_UNRESOLVED", f"context.{name}",
                                     f"Resolved {name} is required."))
        elif candle.get(name) != expected:
            findings.append(_finding("SOURCE_CANDLE_SCOPE_MISMATCH", f"{prefix}.{name}",
                                     f"Candle {name} differs from the exact validation scope."))

    instrument = candle.get("instrument")
    if not isinstance(instrument, Mapping) or instrument.get("instrument_id") != context.get("instrument_id"):
        findings.append(_finding("SOURCE_INSTRUMENT_MAPPING_UNRESOLVED", f"{prefix}.instrument",
                                 "Canonical instrument identity does not match the resolved scope."))

    revision_id = candle.get("candle_revision_id")
    calendar_resolutions = context.get("calendar_resolutions", {})
    calendar_resolution = calendar_resolutions.get(revision_id) if isinstance(calendar_resolutions, Mapping) else None
    if not isinstance(calendar_resolution, Mapping) or calendar_resolution.get("resolved") is not True:
        findings.append(_finding("SOURCE_CALENDAR_UNRESOLVED", f"{prefix}.calendar_reference",
                                 "Exact immutable calendar artifact for this historical candle is not resolved."))
        calendar_resolution = {}
    calendar_ref = calendar_resolution.get("calendar_reference")
    if not isinstance(calendar_ref, Mapping) or not calendar_ref.get("calendar_id") or not calendar_ref.get("calendar_version"):
        findings.append(_finding("SOURCE_CALENDAR_UNRESOLVED", f"{prefix}.calendar_reference",
                                 "Resolved calendar key must include exact calendar_id and calendar_version."))
        calendar_ref = {}
    if not _exact_ref(candle.get("calendar_reference"), calendar_ref):
        findings.append(_finding("SOURCE_CALENDAR_REFERENCE_MISMATCH", f"{prefix}.calendar_reference",
                                 "Candle calendar reference does not match its exact resolved historical artifact."))

    specification_resolutions = context.get("instrument_specifications", {})
    specification = specification_resolutions.get(revision_id) if isinstance(specification_resolutions, Mapping) else None
    if not isinstance(specification, Mapping) or specification.get("resolved") is not True:
        findings.append(_finding("SOURCE_INSTRUMENT_SPECIFICATION_UNRESOLVED",
                                 f"{prefix}.instrument_specification_snapshot",
                                 "Exact historical instrument specification for this candle is not resolved."))
        specification = {}
    spec = candle.get("instrument_specification_snapshot")
    expected_spec = {key: specification.get(key) for key in ("specification_version", "tick_size")}
    if not _exact_ref(spec, expected_spec) or not all(expected_spec.values()):
        findings.append(_finding("SOURCE_INSTRUMENT_SPECIFICATION_MISMATCH",
                                 f"{prefix}.instrument_specification_snapshot",
                                 "Embedded historical specification does not match its exact resolved artifact."))

    tick_size = _decimal(specification.get("tick_size"), f"context.instrument_specifications.{revision_id}.tick_size", findings)
    ohlc_raw = candle.get("ohlc")
    if not isinstance(ohlc_raw, Mapping):
        findings.append(_finding("SOURCE_OHLC_INVALID", f"{prefix}.ohlc", "OHLC must be an object."))
        return None
    prices = {key: _decimal(ohlc_raw.get(key), f"{prefix}.ohlc.{key}", findings)
              for key in ("open", "high", "low", "close")}
    if any(value is None for value in prices.values()):
        return None
    opn, high, low, close = (prices[k] for k in ("open", "high", "low", "close"))
    if high < max(opn, close) or low > min(opn, close) or high < low:
        findings.append(_finding("SOURCE_OHLC_ENVELOPE_INVALID", f"{prefix}.ohlc",
                                 "OHLC violates High >= max(Open,Close), Low <= min(Open,Close), High >= Low."))
    if tick_size is not None:
        if tick_size <= 0:
            findings.append(_finding("SOURCE_TICK_SIZE_INVALID", "context.tick_size",
                                     "Historical tick size must be positive."))
        else:
            for key, price in prices.items():
                if price is not None and price % tick_size != 0:
                    findings.append(_finding("SOURCE_PRICE_TICK_MISALIGNED", f"{prefix}.ohlc.{key}",
                                             "Price is not exactly aligned to the resolved historical tick size."))

    opened = _utc(candle.get("bar_open_time"), f"{prefix}.bar_open_time", findings)
    closed = _utc(candle.get("bar_close_time"), f"{prefix}.bar_close_time", findings)
    expected_open = calendar_resolution.get("expected_bar_open_time")
    expected_close = calendar_resolution.get("expected_bar_close_time")
    if expected_open is None or expected_close is None:
        findings.append(_finding("SOURCE_CALENDAR_SLOT_UNRESOLVED", prefix,
                                 "Exact expected open/close boundaries must come from the resolved calendar."))
    else:
        if candle.get("bar_open_time") != expected_open or candle.get("bar_close_time") != expected_close:
            findings.append(_finding("SOURCE_CALENDAR_SLOT_MISMATCH", prefix,
                                     "Candle open/close does not equal the resolved calendar slot."))

    if opened is not None and closed is not None and not opened < closed:
        findings.append(_finding("SOURCE_BAR_INTERVAL_INVALID", prefix,
                                 "Bar open time must precede bar close time."))

    if not isinstance(candle.get("content_hash"), str) or not SHA256_PATTERN.fullmatch(candle["content_hash"]):
        findings.append(_finding("SOURCE_CANDLE_CONTENT_HASH_INVALID", f"{prefix}.content_hash",
                                 "Candle content hash must be lowercase SHA-256."))

    revision = candle.get("source_revision_identity")
    profile = context.get("source_capability_profile")
    if not isinstance(revision, Mapping) or revision.get("identity_type") not in ("PROVIDER_ISSUED", "LOCAL_MONOTONIC") or not revision.get("identity_value"):
        findings.append(_finding("SOURCE_REVISION_IDENTITY_UNRESOLVED", f"{prefix}.source_revision_identity",
                                 "A valid provider-issued or local monotonic revision identity is required."))
    elif isinstance(profile, Mapping):
        if profile.get("source_feed_id") != context.get("source_feed_id") or context.get("timeframe") not in profile.get("supported_timeframes", []):
            findings.append(_finding("SOURCE_CAPABILITY_PROFILE_SCOPE_MISMATCH", "context.source_capability_profile",
                                     "Capability profile does not cover the exact source feed and timeframe."))
        capability = profile.get("revision_identity_capability", {})
        if revision.get("identity_type") == "PROVIDER_ISSUED" and not capability.get("provider_revision_id_available", False):
            findings.append(_finding("SOURCE_REVISION_IDENTITY_CAPABILITY_MISMATCH",
                                     f"{prefix}.source_revision_identity",
                                     "Provider-issued identity is not declared by the exact capability profile."))
        if revision.get("identity_type") == "LOCAL_MONOTONIC":
            if not capability.get("local_allocator_id") or revision.get("allocator_version") != capability.get("allocator_version"):
                findings.append(_finding("SOURCE_LOCAL_REVISION_ALLOCATOR_UNRESOLVED",
                                         f"{prefix}.source_revision_identity",
                                         "Local monotonic identity does not match the approved allocator profile."))

    admission = context.get("admission_decisions", {})
    if not isinstance(admission, Mapping) or admission.get(candle.get("candle_revision_id")) != "ADMITTED":
        findings.append(_finding("SOURCE_ADMISSION_NOT_ESTABLISHED", f"{prefix}.candle_revision_id",
                                 "Every Swing input must reference an exact ADMITTED source-admission assessment."))

    basis = candle.get("availability_basis")
    if basis == "UNKNOWN":
        findings.append(_finding("UNKNOWN_AVAILABILITY_USED", f"{prefix}.availability_basis",
                                 "UNKNOWN availability cannot qualify a point-in-time Swing."))
    elif basis == "SIMULATED_BAR_CLOSE" and context.get("availability_assumption_policy_resolved") is not True:
        findings.append(_finding("SIMULATED_AVAILABILITY_POLICY_MISSING", f"{prefix}.availability_basis",
                                 "SIMULATED_BAR_CLOSE requires an exact resolved AVAILABILITY_ASSUMPTION policy."))
    elif basis not in ("OBSERVED_RECEIPT", "SIMULATED_BAR_CLOSE"):
        findings.append(_finding("SOURCE_AVAILABILITY_BASIS_INVALID", f"{prefix}.availability_basis",
                                 "Availability basis is not supported for Swing confirmation."))
    available = _utc(candle.get("availability_time"), f"{prefix}.availability_time", findings)
    cutoff = _utc(context.get("evaluation_cutoff"), "context.evaluation_cutoff", findings)
    if available is not None and cutoff is not None and available > cutoff:
        findings.append(_finding("SOURCE_EVIDENCE_AFTER_CUTOFF", f"{prefix}.availability_time",
                                 "Source revision became available after the evaluation cutoff."))

    return {"open": opened, "close": closed, "prices": prices, "availability": available}


def evaluate_source_admission(candle: Mapping[str, Any], observation: Mapping[str, Any] | None,
                              context: Mapping[str, Any]) -> tuple[str, tuple[Finding, ...]]:
    """Fail-closed source-admission evidence preflight; does not invent policy semantics."""
    findings: list[Finding] = []
    if observation is None:
        findings.append(_finding("SOURCE_OBSERVATION_UNRESOLVED", "observation",
                                 "Exact raw acquisition observation is required."))
    else:
        if observation.get("observation_id") != candle.get("source_observation_id"):
            findings.append(_finding("SOURCE_OBSERVATION_ID_MISMATCH", "observation.observation_id",
                                     "Candle does not reference this exact raw observation."))
        for field in ("source_feed_id", "instrument_id", "timeframe"):
            observed = observation.get(field)
            candle_value = candle.get(field) if field != "instrument_id" else candle.get("instrument", {}).get("instrument_id")
            if observed != candle_value:
                findings.append(_finding("SOURCE_OBSERVATION_SCOPE_MISMATCH", f"observation.{field}",
                                         "Observation and normalized candle scope differ."))
        if not isinstance(observation.get("raw_payload_hash"), str) or not SHA256_PATTERN.fullmatch(observation["raw_payload_hash"]):
            findings.append(_finding("SOURCE_RAW_HASH_MISMATCH", "observation.raw_payload_hash",
                                     "Raw payload hash is missing or malformed."))

    required_resolutions = (
        ("source_capability_profile_resolved", "SOURCE_CAPABILITY_PROFILE_UNRESOLVED"),
        ("source_admission_policy_resolved", "SOURCE_ADMISSION_POLICY_UNRESOLVED"),
        ("calendar_resolved", "SOURCE_CALENDAR_UNRESOLVED"),
        ("instrument_specification_resolved", "SOURCE_INSTRUMENT_SPECIFICATION_UNRESOLVED"),
    )
    for field, code in required_resolutions:
        if context.get(field) is not True:
            findings.append(_finding(code, f"context.{field}",
                                     "Exact immutable evidence/policy artifact must resolve before admission."))

    if context.get("market_bar_closure_outcome") != "CLOSED":
        findings.append(_finding("MARKET_BAR_NOT_CLOSED" if context.get("market_bar_closure_outcome") == "NOT_CLOSED"
                                 else "MARKET_BAR_CLOSURE_UNRESOLVED", "context.market_bar_closure_outcome",
                                 "Market-bar closure must be established by the exact calendar and adapter evidence."))
    finality_class = context.get("source_finality_class")
    if finality_class not in ("PROVIDER_EXPLICIT_FINALITY", "APPROVED_ADAPTER_RULE"):
        findings.append(_finding("SOURCE_FINALITY_UNPROVEN" if finality_class == "UNPROVEN"
                                 else "SOURCE_FINALITY_CONFLICTED" if finality_class == "CONFLICTED"
                                 else "SOURCE_FINALITY_UNPROVEN",
                                 "context.source_finality_class",
                                 "Only an explicitly supported finality class may be admitted."))
    profile = context.get("source_capability_profile")
    if not isinstance(profile, Mapping) or finality_class not in profile.get("finality_evidence_classes", []):
        findings.append(_finding("SOURCE_FINALITY_PROFILE_MISMATCH", "context.source_capability_profile",
                                 "Exact capability profile does not authorize this finality evidence class."))
    if context.get("finality_outcome") != "FINALITY_ESTABLISHED":
        findings.append(_finding("SOURCE_FINALITY_UNPROVEN", "context.finality_outcome",
                                 "Finality outcome is not established by the resolved source policy/profile."))

    basis = context.get("availability_basis")
    cutoff = _utc(context.get("evaluation_cutoff"), "context.evaluation_cutoff", findings)
    availability = context.get("availability_time")
    if basis == "OBSERVED_RECEIPT":
        if not observation or not observation.get("observed_receipt_time") or not observation.get("clock_provenance"):
            findings.append(_finding("SOURCE_RECEIPT_PROVENANCE_MISSING", "observation",
                                     "OBSERVED_RECEIPT requires actual receipt time and clock provenance."))
    elif basis == "SIMULATED_BAR_CLOSE":
        if context.get("availability_assumption_policy_resolved") is not True:
            findings.append(_finding("SIMULATED_AVAILABILITY_POLICY_MISSING",
                                     "context.availability_assumption_policy_ref",
                                     "SIMULATED_BAR_CLOSE requires an exact resolved AVAILABILITY_ASSUMPTION policy."))
        if availability != candle.get("bar_close_time"):
            findings.append(_finding("SIMULATED_AVAILABILITY_TIME_MISMATCH", "context.availability_time",
                                     "SIMULATED_BAR_CLOSE availability must equal the exact calendar-derived bar close."))
    elif basis == "UNKNOWN":
        findings.append(_finding("UNKNOWN_AVAILABILITY_USED", "context.availability_basis",
                                 "UNKNOWN availability cannot qualify a point-in-time Swing evaluation."))
    else:
        findings.append(_finding("SOURCE_AVAILABILITY_BASIS_INVALID", "context.availability_basis",
                                 "Availability basis is not a supported contract value."))

    availability_dt = _utc(availability, "context.availability_time", findings) if availability is not None else None
    bar_close_dt = _utc(candle.get("bar_close_time"), "candle.bar_close_time", findings)
    if availability_dt is not None and bar_close_dt is not None and availability_dt < bar_close_dt:
        findings.append(_finding("SOURCE_AVAILABILITY_PRECEDES_BAR_CLOSE", "context.availability_time",
                                 "Source availability cannot precede the market-bar close."))
    if basis == "OBSERVED_RECEIPT" and observation and observation.get("observed_receipt_time"):
        receipt_dt = _utc(observation.get("observed_receipt_time"), "observation.observed_receipt_time", findings)
        if availability_dt is not None and receipt_dt is not None and availability_dt < receipt_dt:
            findings.append(_finding("SOURCE_AVAILABILITY_PRECEDES_RECEIPT", "context.availability_time",
                                     "Source availability cannot precede the actual observed receipt."))
    if basis == "UNKNOWN" and availability is not None:
        findings.append(_finding("UNKNOWN_AVAILABILITY_TIME_PRESENT", "context.availability_time",
                                 "UNKNOWN basis must not carry an availability timestamp."))
    if cutoff is not None and availability_dt is not None and availability_dt > cutoff:
        findings.append(_finding("SOURCE_EVIDENCE_AFTER_CUTOFF", "context.availability_time",
                                 "Source evidence became available after the evaluation cutoff."))

    if context.get("synchronization_requirement") not in ("REQUIRED", "NOT_REQUIRED"):
        findings.append(_finding("SOURCE_SYNCHRONIZATION_REQUIREMENT_UNRESOLVED",
                                 "context.synchronization_requirement",
                                 "Policy must explicitly state whether synchronization evidence is required."))
    elif context["synchronization_requirement"] == "REQUIRED" and context.get("synchronization_readiness") != "READY_FOR_SCOPE":
        findings.append(_finding("SOURCE_SYNCHRONIZATION_NOT_READY", "context.synchronization_readiness",
                                 "Required source scope is not READY_FOR_SCOPE."))

    # Keep the policy gate diagnostically independent from other evidence gates.
    # A missing interpreter decision must remain visible even when another input is invalid.
    if context.get("source_admission_policy_decision") != "ALLOW":
        findings.append(_finding("SOURCE_ADMISSION_POLICY_DECISION_UNRESOLVED",
                                 "context.source_admission_policy_decision",
                                 "Exact SOURCE_ADMISSION policy interpreter must return ALLOW."))
    if findings:
        return "BLOCKED" if any(f.severity == "BLOCKER" for f in findings) else "REJECTED", tuple(sorted(set(findings)))
    return "ADMISSION_PREFLIGHT_PASSED", ()


def evaluate_swing_window(candles: Sequence[Mapping[str, Any]], context: Mapping[str, Any]) -> SwingEvaluation:
    """Recompute strict 3-left / pivot / 3-right SwingHigh and SwingLow independently."""
    findings: list[Finding] = []
    if len(candles) != 7:
        findings.append(_finding("SWING_WINDOW_CARDINALITY_INVALID", "candles",
                                 "Exactly seven actual source candle revisions are required."))
        return SwingEvaluation("BLOCKED", (), tuple(findings))

    validated: list[dict[str, Any]] = []
    for index, candle in enumerate(candles):
        result = _validate_candle(candle, context, index, findings)
        if result is not None:
            validated.append(result)

    ids = [c.get("candle_revision_id") for c in candles]
    if len(set(ids)) != 7:
        findings.append(_finding("SWING_WINDOW_REVISION_DUPLICATE", "candles",
                                 "Seven source candle revision IDs must be unique."))

    for field in ("source_feed_id", "timeframe"):
        values = {c.get(field) for c in candles}
        if len(values) != 1:
            findings.append(_finding("SWING_WINDOW_SCOPE_MIXED", f"candles.{field}",
                                     "All seven candles must share one exact scope."))
    for field in ("source_lineage_id", "dataset_lineage_id"):
        values = {c.get(field) for c in candles}
        expected = context.get(field)
        if None in values or len(values) != 1 or (expected is not None and values != {expected}):
            findings.append(_finding("SWING_WINDOW_LINEAGE_MIXED", f"candles.{field}",
                                     "All seven candles must share the exact declared lineage."))

    if len(validated) == 7:
        opens = [v["open"] for v in validated]
        closes = [v["close"] for v in validated]
        # _validate_candle records timestamp findings but deliberately returns the
        # partially parsed record for aggregate diagnostics. Never compare unresolved
        # datetime values: malformed timestamps must fail closed, not raise TypeError.
        boundaries_resolved = all(isinstance(value, datetime) for value in (*opens, *closes))
        if not boundaries_resolved:
            findings.append(_finding("SWING_WINDOW_TIME_BOUNDARY_UNRESOLVED", "candles",
                                     "All seven bar-open and bar-close timestamps must parse before ordering checks."))
        else:
            if any(opens[i] >= opens[i + 1] for i in range(6)):
                findings.append(_finding("SWING_WINDOW_ORDER_INVALID", "candles",
                                         "Seven bars must be in strictly increasing market-time order."))
            if any(closes[i] > opens[i + 1] for i in range(6)):
                findings.append(_finding("SWING_WINDOW_TIME_OVERLAP", "candles",
                                         "Adjacent source bar intervals must not overlap."))
        calendar_map = context.get("calendar_resolutions")
        if not isinstance(calendar_map, Mapping):
            calendar_map = {}
        expected_opens = []
        expected_closes = []
        for candle in candles:
            resolution = calendar_map.get(candle.get("candle_revision_id"))
            if not isinstance(resolution, Mapping):
                resolution = {}
            expected_opens.append(resolution.get("expected_bar_open_time"))
            expected_closes.append(resolution.get("expected_bar_close_time"))
        if any(value is None for value in expected_opens) or [c.get("bar_open_time") for c in candles] != expected_opens:
            findings.append(_finding("SWING_WINDOW_CALENDAR_CONTINUITY_UNPROVEN", "candles",
                                     "Exact per-candle expected open sequence from pinned calendar artifacts is required."))
        if any(value is None for value in expected_closes) or [c.get("bar_close_time") for c in candles] != expected_closes:
            findings.append(_finding("SWING_WINDOW_CALENDAR_CLOSE_SEQUENCE_MISMATCH", "candles",
                                     "Exact per-candle expected close sequence from pinned calendar artifacts is required."))

    if findings:
        return SwingEvaluation("BLOCKED", (), tuple(sorted(set(findings))))

    pivot = candles[3]
    highs = [_decimal(c["ohlc"]["high"], f"candles[{i}].ohlc.high", []) for i, c in enumerate(candles)]
    lows = [_decimal(c["ohlc"]["low"], f"candles[{i}].ohlc.low", []) for i, c in enumerate(candles)]
    candidates: list[SwingCandidate] = []
    calendar_map = context.get("calendar_resolutions")
    if not isinstance(calendar_map, Mapping) or pivot["candle_revision_id"] not in calendar_map:
        findings.append(_finding("SOURCE_CALENDAR_UNRESOLVED", "context.calendar_resolutions",
                                 "Pivot calendar artifact is not resolved."))
        return SwingEvaluation("BLOCKED", (), tuple(sorted(set(findings))))
    common = {
        "pivot_candle_revision_id": pivot["candle_revision_id"],
        "source_window_candle_revision_ids": tuple(ids),
        "pivot_window_index": 3,
        "pivot_time": pivot["bar_close_time"],
        "confirmation_candle_revision_id": candles[6]["candle_revision_id"],
        "confirmation_time": candles[6]["bar_close_time"],
        "instrument_id": context["instrument_id"],
        "timeframe": context["timeframe"],
        "source_feed_id": context["source_feed_id"],
        "source_lineage_id": candles[3]["source_lineage_id"],
        "dataset_lineage_id": candles[3]["dataset_lineage_id"],
        "calendar_id": calendar_map[pivot["candle_revision_id"]]["calendar_reference"]["calendar_id"],
        "calendar_version": calendar_map[pivot["candle_revision_id"]]["calendar_reference"]["calendar_version"],
    }
    availability_values = [_utc(c.get("availability_time"), f"candles[{i}].availability_time", findings)
                           for i, c in enumerate(candles)]
    confirmation_dt = _utc(candles[6]["bar_close_time"], "candles[6].bar_close_time", findings)
    evaluation_completed = _utc(context.get("evaluation_completed_at"), "context.evaluation_completed_at", findings)
    if any(x is None for x in availability_values) or confirmation_dt is None or evaluation_completed is None:
        findings.append(_finding("SWING_AVAILABILITY_UNRESOLVED", "context",
                                 "All seven source availability times and evaluation completion are required."))
        return SwingEvaluation("BLOCKED", (), tuple(sorted(set(findings))))
    latest = max([*availability_values, confirmation_dt, evaluation_completed])
    cutoff = _utc(context.get("evaluation_cutoff"), "context.evaluation_cutoff", findings)
    if cutoff is None or latest > cutoff:
        findings.append(_finding("SOURCE_EVIDENCE_AFTER_CUTOFF", "context",
                                 "Swing availability is later than the requested evaluation cutoff."))
        return SwingEvaluation("BLOCKED", (), tuple(sorted(set(findings))))
    availability_time = latest.isoformat(timespec="microseconds").replace("+00:00", "Z")
    if highs[3] is not None and all(highs[3] > highs[i] for i in range(7) if i != 3):
        candidates.append(SwingCandidate(swing_type="SWING_HIGH", pivot_price=str(pivot["ohlc"]["high"]),
                                         availability_time=availability_time, **common))
    if lows[3] is not None and all(lows[3] < lows[i] for i in range(7) if i != 3):
        candidates.append(SwingCandidate(swing_type="SWING_LOW", pivot_price=str(pivot["ohlc"]["low"]),
                                         availability_time=availability_time, **common))
    return SwingEvaluation("PASSED" if candidates else "NO_SWING", tuple(candidates), ())


def evaluation_to_dict(result: SwingEvaluation) -> dict[str, Any]:
    return {
        "status": result.status,
        "validator_version": result.validator_version,
        "candidates": [asdict(candidate) for candidate in result.candidates],
        "findings": [asdict(finding) for finding in result.findings],
    }


def stable_fixture_digest(value: Mapping[str, Any]) -> str:
    """Small deterministic fixture digest helper; not an event identity recipe."""
    import json
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
