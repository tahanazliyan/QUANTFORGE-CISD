"""Typed, immutable local runtime diagnostics (Mission WB1-M02, section 3).

This module implements the bounded diagnostics contract of WB1-M02: five
deterministic, read-only local runtime checks with stable identifiers,
typed immutable result records, an ordered snapshot carrying a
timezone-aware local timestamp, and the fixed health aggregation
(:func:`aggregate_health`).

Guarantees:

- Collection is synchronous, short and bounded. It performs no network,
  subprocess, shell, file-write, database, registry-write or broker side
  effect. The only inputs are the Python runtime, installed distribution
  metadata (read-only), the Qt runtime version string, the existing
  immutable capability registry, the application constants and the local
  clock.
- No hostnames, usernames, account names, serial numbers, MAC addresses,
  machine IDs, environment variables/secrets or personal paths are
  collected.
- Per-check exceptions become explicit ``UNKNOWN`` results with a safe
  detail (exception type name only — never stack traces, messages or
  host information).
- Capability availability is not an input to health aggregation. The
  expected ``NOT_IMPLEMENTED`` baseline status of the seven capability
  domains is truthful product state, not a runtime failure, and a healthy
  runtime never implies that any product capability, persistence, job,
  repository operation, market data, MT5 or trading is available.

All collection logic lives here, outside Qt page construction, so it is
covered by isolated standard-library unit tests
(``tests/workbench/test_diagnostics.py``).
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from importlib import metadata as importlib_metadata
from typing import Callable, Final, Sequence

from PySide6.QtCore import qVersion

from . import APP_ID, APP_VERSION
from .domain.capability_registry import CAPABILITIES, Capability, CapabilityStatus

__all__ = [
    "CANONICAL_PYSIDE6_REQUIREMENT",
    "CHECK_IDS",
    "CHECK_SPECS",
    "CheckResult",
    "CheckSpec",
    "CheckStatus",
    "DiagnosticsSnapshot",
    "HEALTH_COUNT_ORDER",
    "HealthStatus",
    "PYTHON_MAX_VERSION_EXCLUSIVE",
    "PYTHON_MIN_VERSION",
    "REQUIRED_CHECK_COUNT",
    "aggregate_health",
    "check_capability_registry",
    "check_python_supported",
    "check_pyside6_requirement",
    "check_qt_compatibility",
    "check_workbench_distribution",
    "collect_diagnostics",
    "count_by_status",
    "current_local_timestamp",
    "format_checked_at",
    "overall_health",
]

#: Supported Python range (Mission WB1-M02 section 3.2, check
#: ``runtime.python_supported``): inclusive lower bound and exclusive
#: upper bound as ``(major, minor)`` pairs.
PYTHON_MIN_VERSION: Final[tuple[int, int]] = (3, 11)
PYTHON_MAX_VERSION_EXCLUSIVE: Final[tuple[int, int]] = (3, 15)

#: The canonical pinned PySide6 requirement (Mission WB1-M02 section 3.2,
#: check ``runtime.pyside6_requirement``). Parsed with the narrowly scoped
#: standard-library pattern below; no parser dependency is added.
CANONICAL_PYSIDE6_REQUIREMENT: Final[str] = "PySide6==6.12.0"
_PYSIDE6_PIN_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^PySide6==(\d+\.\d+\.\d+)$", re.IGNORECASE
)

#: The seven capability domains required by the WB1-M02 baseline
#: (Mission WB1-M01 section 2.2); the registry invariant check enforces
#: this exact count.
REQUIRED_CHECK_COUNT: Final[int] = 5
_REQUIRED_CAPABILITY_COUNT: Final[int] = 7


class CheckStatus(Enum):
    """Disposition of one diagnostic check.

    ``UNKNOWN`` is the honest disposition whenever evidence is missing,
    unreadable or indeterminate — it is never silently upgraded to
    ``PASS``.
    """

    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class HealthStatus(Enum):
    """Overall health of the local Workbench runtime (section 3.3).

    The three states are fixed by the contract. ``display`` renders the
    operator-visible text (``NOT READY`` for :attr:`NOT_READY`).
    """

    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    NOT_READY = "NOT_READY"

    @property
    def display(self) -> str:
        return self.value.replace("_", " ")


@dataclass(frozen=True)
class CheckSpec:
    """Stable identifier plus human-readable label of one check."""

    check_id: str
    label: str


#: The required checks in their fixed, stable order (section 3.2 table).
CHECK_SPECS: Final[tuple[CheckSpec, ...]] = (
    CheckSpec("runtime.python_supported", "Python version supported"),
    CheckSpec("runtime.workbench_distribution", "Workbench distribution installed"),
    CheckSpec("runtime.pyside6_requirement", "PySide6 requirement satisfied"),
    CheckSpec("runtime.qt_compatibility", "Qt runtime compatibility"),
    CheckSpec("workbench.capability_registry", "Capability registry integrity"),
)

#: The stable check identifiers in their fixed order.
CHECK_IDS: Final[tuple[str, ...]] = tuple(spec.check_id for spec in CHECK_SPECS)

#: Display order for the derived dashboard counts (section 2.1 item 2).
HEALTH_COUNT_ORDER: Final[tuple[CheckStatus, ...]] = (
    CheckStatus.PASS,
    CheckStatus.UNKNOWN,
    CheckStatus.FAIL,
)


@dataclass(frozen=True)
class CheckResult:
    """One typed, immutable diagnostic result (section 3.3).

    ``detail`` is always evidence-based and safe: it never contains stack
    traces, secrets or unnecessary host information.
    """

    check_id: str
    label: str
    status: CheckStatus
    detail: str


@dataclass(frozen=True)
class DiagnosticsSnapshot:
    """An immutable diagnostics snapshot (section 3.3).

    ``checks`` is the ordered tuple of results for the fixed check set;
    ``checked_at`` is the actual timezone-aware local time of the
    collection run. A snapshot has no history and no mutating API: a
    refresh produces a new snapshot and replaces the in-memory one.
    """

    checks: tuple[CheckResult, ...]
    checked_at: datetime


def _spec(check_id: str) -> CheckSpec:
    for spec in CHECK_SPECS:
        if spec.check_id == check_id:
            return spec
    raise KeyError(check_id)


def _result(spec: CheckSpec, status: CheckStatus, detail: str) -> CheckResult:
    return CheckResult(spec.check_id, spec.label, status, detail)


def _parse_version_tuple(text: object) -> tuple[int, ...] | None:
    """Parse a dotted numeric version, or return None when unreadable."""
    cleaned = str(text).strip()
    if not cleaned:
        return None
    parts: list[int] = []
    for chunk in cleaned.split("."):
        chunk = chunk.strip()
        if not chunk.isdigit():
            return None
        parts.append(int(chunk))
    return tuple(parts) if parts else None


def _format_version(version: Sequence[int]) -> str:
    return ".".join(str(part) for part in version)


def check_python_supported(
    python_version: Sequence[int] | None = None,
) -> CheckResult:
    """Check ``runtime.python_supported``: Python satisfies >=3.11,<3.15.

    Out of range is ``FAIL``; an unreadable version is ``UNKNOWN``. When
    ``python_version`` is None the live :data:`sys.version_info` is used.
    """
    spec = _spec("runtime.python_supported")
    raw = sys.version_info if python_version is None else python_version
    try:
        major = int(raw[0])
        minor = int(raw[1])
    except (TypeError, IndexError, ValueError):
        return _result(
            spec, CheckStatus.UNKNOWN, "Python version could not be read"
        )
    if (major, minor) < PYTHON_MIN_VERSION:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"Python {_format_version((major, minor))} is below the supported "
            f"minimum {'.'.join(map(str, PYTHON_MIN_VERSION))} "
            "(supported range >=3.11,<3.15)",
        )
    if (major, minor) >= PYTHON_MAX_VERSION_EXCLUSIVE:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"Python {_format_version((major, minor))} is above the supported "
            f"exclusive maximum {'.'.join(map(str, PYTHON_MAX_VERSION_EXCLUSIVE))} "
            "(supported range >=3.11,<3.15)",
        )
    try:
        rendered = _format_version(tuple(raw)[:3])
    except (TypeError, IndexError):
        rendered = _format_version((major, minor))
    return _result(
        spec,
        CheckStatus.PASS,
        f"Python {rendered} satisfies the supported range >=3.11,<3.15",
    )


def check_workbench_distribution(
    version_provider: Callable[[str], str] | None = None,
    expected_version: str = APP_VERSION,
) -> CheckResult:
    """Check ``runtime.workbench_distribution``.

    The installed ``quantforge-workbench`` distribution metadata must
    exist and its version must match ``APP_VERSION``. Missing or
    mismatching metadata is ``FAIL``; an unexpected exception propagates
    to the bounded runner and becomes ``UNKNOWN``.
    """
    spec = _spec("runtime.workbench_distribution")
    provider = version_provider if version_provider is not None else importlib_metadata.version
    try:
        installed = str(provider(APP_ID)).strip()
    except importlib_metadata.PackageNotFoundError:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed distribution metadata for '{APP_ID}' was not found",
        )
    if not installed:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed distribution metadata for '{APP_ID}' reports an empty version",
        )
    if installed != expected_version:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed {APP_ID} version {installed} does not match the "
            f"application version {expected_version}",
        )
    return _result(
        spec,
        CheckStatus.PASS,
        f"installed {APP_ID} metadata version {installed} matches "
        f"the application version {expected_version}",
    )


def check_pyside6_requirement(
    requires_provider: Callable[[str], list[str] | None] | None = None,
    installed_version_provider: Callable[[str], str] | None = None,
    canonical_pin: str = CANONICAL_PYSIDE6_REQUIREMENT,
) -> CheckResult:
    """Check ``runtime.pyside6_requirement``.

    The installed Workbench metadata must declare the canonical pinned
    requirement ``PySide6==6.12.0`` (parsed with the narrowly scoped
    standard-library pattern above — no parser dependency) and the
    installed PySide6 distribution must satisfy it. Missing or mismatched
    declarations are ``FAIL``; metadata that cannot be parsed into the
    canonical pinned form is ``UNKNOWN``.
    """
    spec = _spec("runtime.pyside6_requirement")
    requires_lookup = (
        requires_provider if requires_provider is not None else importlib_metadata.requires
    )
    installed_lookup = (
        installed_version_provider
        if installed_version_provider is not None
        else importlib_metadata.version
    )
    try:
        requirements = requires_lookup(APP_ID)
    except importlib_metadata.PackageNotFoundError:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed distribution metadata for '{APP_ID}' was not found",
        )
    if requirements is None:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed distribution metadata for '{APP_ID}' declares no requirements",
        )
    declared: str | None = None
    for requirement in requirements:
        name = str(requirement).strip()
        if name[:7].lower() == "pyside6":
            declared = name
            break
    if declared is None:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"declared requirements of {APP_ID} do not include PySide6",
        )
    declared_match = _PYSIDE6_PIN_PATTERN.match(declared)
    if declared_match is None:
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            f"declared PySide6 requirement '{declared}' is not in the "
            "canonical pinned form 'PySide6==X.Y.Z'; the pin cannot be verified",
        )
    declared_version = declared_match.group(1)
    canonical_match = _PYSIDE6_PIN_PATTERN.match(canonical_pin.strip())
    if canonical_match is None:
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            "the canonical PySide6 pin itself could not be parsed",
        )
    canonical_version = canonical_match.group(1)
    if declared_version != canonical_version:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"declared pin '{declared}' does not match the canonical pin "
            f"'{CANONICAL_PYSIDE6_REQUIREMENT}'",
        )
    try:
        installed_raw = str(installed_lookup("PySide6")).strip()
    except importlib_metadata.PackageNotFoundError:
        return _result(
            spec,
            CheckStatus.FAIL,
            "installed PySide6 distribution metadata was not found",
        )
    installed_version = _parse_version_tuple(installed_raw)
    if installed_version is None:
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            f"installed PySide6 version '{installed_raw}' could not be parsed",
        )
    if installed_version != _parse_version_tuple(canonical_version):
        return _result(
            spec,
            CheckStatus.FAIL,
            f"installed PySide6 {_format_version(installed_version)} does not "
            f"satisfy the canonical pin '{CANONICAL_PYSIDE6_REQUIREMENT}'",
        )
    return _result(
        spec,
        CheckStatus.PASS,
        f"declared requirement '{CANONICAL_PYSIDE6_REQUIREMENT}' is satisfied "
        f"by the installed PySide6 {_format_version(installed_version)}",
    )


def check_qt_compatibility(
    qt_version: str | None = None,
    pyside6_version_provider: Callable[[str], str] | None = None,
) -> CheckResult:
    """Check ``runtime.qt_compatibility``.

    The Qt runtime version must be present and major/minor-compatible
    with the installed PySide6 distribution. A missing or incompatible
    version is ``FAIL``; anything indeterminate (unparseable Qt or
    PySide6 version strings) is ``UNKNOWN``.
    """
    spec = _spec("runtime.qt_compatibility")
    provider = (
        pyside6_version_provider
        if pyside6_version_provider is not None
        else importlib_metadata.version
    )
    runtime_raw = qVersion() if qt_version is None else qt_version
    runtime_clean = str(runtime_raw).strip()
    if not runtime_clean:
        return _result(spec, CheckStatus.FAIL, "Qt runtime version is not available")
    runtime_version = _parse_version_tuple(runtime_clean)
    if runtime_version is None or len(runtime_version) < 2:
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            f"Qt runtime version '{runtime_clean}' could not be parsed",
        )
    try:
        installed_raw = str(provider("PySide6")).strip()
    except importlib_metadata.PackageNotFoundError:
        return _result(
            spec,
            CheckStatus.FAIL,
            "installed PySide6 distribution metadata was not found",
        )
    installed_version = _parse_version_tuple(installed_raw)
    if installed_version is None or len(installed_version) < 2:
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            f"installed PySide6 version '{installed_raw}' could not be parsed",
        )
    if runtime_version[:2] == installed_version[:2]:
        return _result(
            spec,
            CheckStatus.PASS,
            f"Qt runtime {runtime_clean} is major/minor-compatible with "
            f"PySide6 {installed_raw}",
        )
    return _result(
        spec,
        CheckStatus.FAIL,
        f"Qt runtime {runtime_clean} is not major/minor-compatible with "
        f"PySide6 {installed_raw}",
    )


def check_capability_registry(
    capabilities: Sequence[Capability] | None = None,
) -> CheckResult:
    """Check ``workbench.capability_registry``.

    Verifies the structural invariants of the immutable capability
    registry: exactly seven records, non-empty unique IDs, non-empty
    titles and valid statuses. At the WB1-M02 baseline all seven
    statuses must remain ``NOT_IMPLEMENTED`` — that expected product
    state is the PASS condition, not a failure. Broken structure or an
    unexpected status is ``FAIL``; an unexpected exception becomes
    ``UNKNOWN`` via the bounded runner.
    """
    spec = _spec("workbench.capability_registry")
    records = tuple(CAPABILITIES if capabilities is None else capabilities)
    if len(records) != _REQUIRED_CAPABILITY_COUNT:
        return _result(
            spec,
            CheckStatus.FAIL,
            f"expected exactly {_REQUIRED_CAPABILITY_COUNT} capability "
            f"records, found {len(records)}",
        )
    seen_ids: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, Capability):
            return _result(
                spec,
                CheckStatus.FAIL,
                f"capability record {index} is not a Capability instance",
            )
        capability_id = record.capability_id
        if not isinstance(capability_id, str) or not capability_id.strip():
            return _result(
                spec,
                CheckStatus.FAIL,
                f"capability record {index} has a missing or empty capability_id",
            )
        if capability_id in seen_ids:
            return _result(
                spec,
                CheckStatus.FAIL,
                f"duplicate capability_id '{capability_id}' at record {index}",
            )
        seen_ids.add(capability_id)
        if not isinstance(record.title, str) or not record.title.strip():
            return _result(
                spec,
                CheckStatus.FAIL,
                f"capability '{capability_id}' has a missing or empty title",
            )
        status = record.status
        if not isinstance(status, CapabilityStatus):
            return _result(
                spec,
                CheckStatus.FAIL,
                f"capability '{capability_id}' has an invalid status",
            )
        if status is not CapabilityStatus.NOT_IMPLEMENTED:
            return _result(
                spec,
                CheckStatus.FAIL,
                f"capability '{capability_id}' reports unexpected status "
                f"{status.name} at the WB1-M02 baseline",
            )
    return _result(
        spec,
        CheckStatus.PASS,
        f"{_REQUIRED_CAPABILITY_COUNT} capability records verified; all "
        "statuses are the expected NOT_IMPLEMENTED baseline (product "
        "capability availability is reported separately and is not an "
        "input to runtime health)",
    )


#: The bounded runner for each check identifier.
_CHECK_RUNNERS: Final[dict[str, Callable[[], CheckResult]]] = {
    "runtime.python_supported": check_python_supported,
    "runtime.workbench_distribution": check_workbench_distribution,
    "runtime.pyside6_requirement": check_pyside6_requirement,
    "runtime.qt_compatibility": check_qt_compatibility,
    "workbench.capability_registry": check_capability_registry,
}


def _run_bounded_check(runner: Callable[[], CheckResult], spec: CheckSpec) -> CheckResult:
    """Run one check; convert any exception into an explicit UNKNOWN.

    The safe detail carries the exception type name only — never stack
    traces, messages, secrets or host information (section 3.4).
    """
    try:
        result = runner()
    except Exception as exc:  # noqa: BLE001 — contract: never crash collection
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            f"check could not complete ({type(exc).__name__})",
        )
    if (
        not isinstance(result, CheckResult)
        or result.check_id != spec.check_id
        or not isinstance(result.status, CheckStatus)
        or not isinstance(result.detail, str)
    ):
        return _result(
            spec,
            CheckStatus.UNKNOWN,
            "check returned an unexpected result shape",
        )
    return result


def current_local_timestamp() -> datetime:
    """The actual local time as a timezone-aware datetime (one read)."""
    return datetime.now().astimezone()


def format_checked_at(moment: datetime) -> str:
    """Operator-visible rendering of a snapshot timestamp."""
    return moment.isoformat(sep=" ", timespec="seconds")


def aggregate_health(checks: Sequence[CheckResult] | None) -> HealthStatus:
    """Strict defensive aggregation of section 3.3 (corrective CR02 rules A-D).

    Rule A (FAIL precedence): if ANY valid :class:`CheckResult` in the
    collection has ``status is CheckStatus.FAIL``, the result is
    ``NOT_READY`` — this takes precedence even when other checks are
    missing, duplicated, malformed or ``UNKNOWN``.

    Rule B (completeness and structural integrity): ``HEALTHY`` is
    prohibited unless ALL of the following hold: exactly five results
    exist; every item is a valid ``CheckResult``; every ``check_id`` is a
    nonempty string; every required identifier appears exactly once; no
    unexpected identifier exists; the ordered identifier tuple exactly
    matches :data:`CHECK_IDS`; every status is a valid
    :class:`CheckStatus`; every label and detail is a nonempty string.
    Any structural failure yields ``DEGRADED``. An empty or missing
    (``None``) collection never yields ``HEALTHY`` and never raises.

    Rule C (UNKNOWN): structure valid but any result ``UNKNOWN`` ->
    ``DEGRADED``.

    Rule D (HEALTHY): only when all five exact required checks are
    present exactly once, in canonical order, with valid nonempty fields,
    and every status is ``PASS``. No shortcut based on list length alone
    is allowed.

    Capability availability never influences health aggregation: the
    expected ``NOT_IMPLEMENTED`` capability statuses remain valid,
    healthy runtime evidence. The function is synchronous, deterministic
    and side-effect free.
    """
    if checks is None:
        return HealthStatus.DEGRADED
    try:
        results = tuple(checks)
    except TypeError:
        return HealthStatus.DEGRADED

    # Rule A — FAIL precedence over every structural condition.
    for result in results:
        if isinstance(result, CheckResult) and result.status is CheckStatus.FAIL:
            return HealthStatus.NOT_READY

    # Rule B — completeness and structural integrity.
    if len(results) != len(CHECK_IDS):
        return HealthStatus.DEGRADED
    ordered_ids: list[str] = []
    for result in results:
        if not isinstance(result, CheckResult):
            return HealthStatus.DEGRADED
        check_id = result.check_id
        if not isinstance(check_id, str) or not check_id:
            return HealthStatus.DEGRADED
        if not isinstance(result.status, CheckStatus):
            return HealthStatus.DEGRADED
        if not isinstance(result.label, str) or not result.label:
            return HealthStatus.DEGRADED
        if not isinstance(result.detail, str) or not result.detail:
            return HealthStatus.DEGRADED
        ordered_ids.append(check_id)
    # CHECK_IDS is unique, so exact tuple equality implies: every required
    # identifier exactly once, no unexpected identifier, canonical order.
    if tuple(ordered_ids) != CHECK_IDS:
        return HealthStatus.DEGRADED

    # Rule C — UNKNOWN without FAIL.
    if any(result.status is CheckStatus.UNKNOWN for result in results):
        return HealthStatus.DEGRADED

    # Rule D — HEALTHY only for the fully valid, all-PASS collection.
    if all(result.status is CheckStatus.PASS for result in results):
        return HealthStatus.HEALTHY
    # Defensive: a structurally valid collection without FAIL/UNKNOWN and
    # not all-PASS cannot occur with the current three-member enum; it
    # must never produce HEALTHY.
    return HealthStatus.DEGRADED


def overall_health(snapshot: DiagnosticsSnapshot) -> HealthStatus:
    """Overall health of one snapshot (convenience for the UI pages)."""
    return aggregate_health(snapshot.checks)


def count_by_status(checks: Sequence[CheckResult]) -> dict[CheckStatus, int]:
    """Derived counts of checks by status; never hardcoded, always 0-filled."""
    counts: dict[CheckStatus, int] = {status: 0 for status in CheckStatus}
    for result in checks:
        if isinstance(result, CheckResult) and isinstance(result.status, CheckStatus):
            counts[result.status] += 1
    return counts


def collect_diagnostics() -> DiagnosticsSnapshot:
    """Run the five bounded checks once and return an immutable snapshot.

    Read-only and synchronous: no network, subprocess, shell, file-write,
    database, registry-write or broker side effect; no threads, jobs or
    scheduler (section 3.4). Refresh replaces the in-memory snapshot
    only; this function keeps no history.
    """
    checked_at = current_local_timestamp()
    checks = tuple(
        _run_bounded_check(_CHECK_RUNNERS[spec.check_id], spec)
        for spec in CHECK_SPECS
    )
    return DiagnosticsSnapshot(checks=checks, checked_at=checked_at)
