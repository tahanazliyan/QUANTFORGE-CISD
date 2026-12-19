"""Unit tests for the local runtime diagnostics (Mission WB1-M02).

Covers AC-001 (typed immutable snapshot, stable order, timezone-aware
timestamp), AC-002 (Python support boundary), AC-003 (Workbench
distribution and PySide6 pin), AC-004 (Qt compatibility), AC-005
(capability registry invariants), AC-006 (health aggregation), AC-009
(no side effects, in-memory only) and AC-010 (failures and exceptions
never crash and never become PASS).

Corrective revision WB1-M02-CR02 replaces the status-only aggregation
tests with strict defensive-aggregation regression cases (rules A-D:
FAIL precedence, five-check completeness, exact canonical order,
structural validity, safe DEGRADED for empty/None/malformed input) and
adds the ``_five`` helper that builds collections from the canonical
``CHECK_IDS`` — the old same-id duplicate PASS pair is now a DEGRADED
case, never the HEALTHY case.

Standard-library ``unittest`` only; no QApplication is required because
all collection logic lives outside Qt page construction.
"""

from __future__ import annotations

import builtins
import dataclasses
import sys
import threading
import unittest
from datetime import datetime, timedelta
from importlib import metadata as importlib_metadata
from unittest import mock

from quantforge_workbench import APP_ID, APP_VERSION
from quantforge_workbench.domain.capability_registry import (
    CAPABILITIES,
    Capability,
    CapabilityStatus,
)
from quantforge_workbench.diagnostics import (
    CANONICAL_PYSIDE6_REQUIREMENT,
    CHECK_IDS,
    CHECK_SPECS,
    CheckResult,
    CheckStatus,
    DiagnosticsSnapshot,
    HealthStatus,
    aggregate_health,
    check_capability_registry,
    check_python_supported,
    check_pyside6_requirement,
    check_qt_compatibility,
    check_workbench_distribution,
    collect_diagnostics,
    count_by_status,
    current_local_timestamp,
    format_checked_at,
    overall_health,
)
from quantforge_workbench.diagnostics import _run_bounded_check, _spec


def _result(
    status: CheckStatus,
    check_id: str = "runtime.python_supported",
    detail: str = "evidence",
) -> CheckResult:
    return CheckResult(check_id, "Test label", status, detail)


def _records(overrides: dict[int, dict] | None = None) -> tuple[Capability, ...]:
    """Seven records built from the real registry with per-index overrides."""
    overrides = overrides or {}
    base = CAPABILITIES[0]
    records = []
    for index in range(7):
        record = CAPABILITIES[index] if index < len(CAPABILITIES) else base
        changes = overrides.get(index)
        if changes:
            record = dataclasses.replace(record, **changes)
        records.append(record)
    return tuple(records)


class SnapshotModelTests(unittest.TestCase):
    """AC-001: typed immutable snapshot, stable order, aware timestamp."""

    def test_check_ids_match_the_contract_table_order(self) -> None:
        self.assertEqual(
            CHECK_IDS,
            (
                "runtime.python_supported",
                "runtime.workbench_distribution",
                "runtime.pyside6_requirement",
                "runtime.qt_compatibility",
                "workbench.capability_registry",
            ),
        )
        self.assertEqual(len(CHECK_IDS), len(set(CHECK_IDS)))
        self.assertEqual(
            tuple(spec.check_id for spec in CHECK_SPECS), CHECK_IDS
        )

    def test_snapshot_preserves_stable_check_order(self) -> None:
        snapshot = collect_diagnostics()
        self.assertEqual(
            tuple(result.check_id for result in snapshot.checks), CHECK_IDS
        )

    def test_snapshot_is_immutable(self) -> None:
        snapshot = collect_diagnostics()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            snapshot.checked_at = snapshot.checked_at  # type: ignore[misc]
        with self.assertRaises(dataclasses.FrozenInstanceError):
            snapshot.checks = ()  # type: ignore[misc]
        self.assertNotIsInstance(snapshot.checks, list)
        self.assertIsInstance(snapshot.checks, tuple)

    def test_check_result_is_immutable_and_typed(self) -> None:
        result = _result(CheckStatus.PASS)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.status = CheckStatus.FAIL  # type: ignore[misc]
        self.assertIsInstance(result.status, CheckStatus)
        self.assertEqual(
            {field.name for field in dataclasses.fields(CheckResult)},
            {"check_id", "label", "status", "detail"},
        )

    def test_snapshot_carries_exactly_checks_and_timestamp(self) -> None:
        self.assertEqual(
            {field.name for field in dataclasses.fields(DiagnosticsSnapshot)},
            {"checks", "checked_at"},
        )

    def test_checked_at_is_timezone_aware_local_time(self) -> None:
        snapshot = collect_diagnostics()
        moment = snapshot.checked_at
        self.assertIsInstance(moment, datetime)
        self.assertIsNotNone(moment.tzinfo)
        self.assertIsNotNone(moment.utcoffset())
        rendered = format_checked_at(moment)
        self.assertRegex(rendered, r"[+-]\d{2}:\d{2}$")  # UTC offset present
        # format_checked_at renders at second precision; the round trip
        # must preserve the instant and the UTC offset.
        self.assertEqual(
            datetime.fromisoformat(rendered), moment.replace(microsecond=0)
        )

    def test_current_local_timestamp_is_aware(self) -> None:
        moment = current_local_timestamp()
        self.assertIsNotNone(moment.tzinfo)
        self.assertIsNotNone(moment.utcoffset())

    def test_every_collected_check_has_label_and_evidence_detail(self) -> None:
        snapshot = collect_diagnostics()
        for result in snapshot.checks:
            self.assertTrue(result.label.strip())
            self.assertTrue(result.detail.strip())
            self.assertNotIn("Traceback", result.detail)


class PythonVersionCheckTests(unittest.TestCase):
    """AC-002: the >=3.11,<3.15 boundary, both ends, exclusive maximum."""

    def test_lower_bound_inclusive(self) -> None:
        self.assertIs(check_python_supported((3, 11, 0)).status, CheckStatus.PASS)
        self.assertIs(check_python_supported((3, 11)).status, CheckStatus.PASS)

    def test_valid_intermediate_versions(self) -> None:
        for version in ((3, 12, 4), (3, 13, 1), (3, 14, 7)):
            with self.subTest(version=version):
                result = check_python_supported(version)
                self.assertIs(result.status, CheckStatus.PASS)
                self.assertIn("satisfies the supported range", result.detail)

    def test_below_lower_bound_fails(self) -> None:
        for version in ((3, 10, 9), (3, 9, 1), (2, 7, 18)):
            with self.subTest(version=version):
                result = check_python_supported(version)
                self.assertIs(result.status, CheckStatus.FAIL)
                self.assertIn("below the supported minimum", result.detail)

    def test_upper_bound_is_exclusive(self) -> None:
        for version in ((3, 15, 0), (3, 16, 2), (4, 0, 0)):
            with self.subTest(version=version):
                result = check_python_supported(version)
                self.assertIs(result.status, CheckStatus.FAIL)
                self.assertIn("above the supported exclusive maximum", result.detail)

    def test_unreadable_version_is_unknown(self) -> None:
        for broken in ((), ("a", "b"), object()):
            with self.subTest(broken=repr(broken)):
                result = check_python_supported(broken)
                self.assertIs(result.status, CheckStatus.UNKNOWN)
                self.assertIn("could not be read", result.detail)

    def test_live_interpreter_is_supported(self) -> None:
        result = check_python_supported()
        self.assertIs(result.status, CheckStatus.PASS)
        self.assertIn(
            ".".join(str(part) for part in sys.version_info[:3]), result.detail
        )


class DistributionCheckTests(unittest.TestCase):
    """AC-003: installed Workbench metadata exists and matches APP_VERSION."""

    def test_matching_version_passes(self) -> None:
        result = check_workbench_distribution(
            version_provider=lambda name: APP_VERSION
        )
        self.assertIs(result.status, CheckStatus.PASS)
        self.assertIn(APP_VERSION, result.detail)

    def test_provider_is_asked_for_the_distribution_id(self) -> None:
        seen: list[str] = []

        def provider(name: str) -> str:
            seen.append(name)
            return APP_VERSION

        check_workbench_distribution(version_provider=provider)
        self.assertEqual(seen, [APP_ID])
        self.assertEqual(APP_ID, "quantforge-workbench")

    def test_mismatched_version_fails(self) -> None:
        result = check_workbench_distribution(
            version_provider=lambda name: "9.9.9"
        )
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("does not match", result.detail)

    def test_empty_version_fails(self) -> None:
        result = check_workbench_distribution(version_provider=lambda name: "  ")
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("empty version", result.detail)

    def test_missing_metadata_fails(self) -> None:
        def provider(name: str) -> str:
            raise importlib_metadata.PackageNotFoundError(name)

        result = check_workbench_distribution(version_provider=provider)
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("was not found", result.detail)

    def test_unexpected_exception_propagates_to_bounded_runner_as_unknown(self) -> None:
        def provider(name: str) -> str:
            raise RuntimeError("secret-context-must-not-leak")

        with self.assertRaises(RuntimeError):
            check_workbench_distribution(version_provider=provider)
        bounded = _run_bounded_check(
            lambda: check_workbench_distribution(version_provider=provider),
            _spec("runtime.workbench_distribution"),
        )
        self.assertIs(bounded.status, CheckStatus.UNKNOWN)
        self.assertIn("RuntimeError", bounded.detail)
        self.assertNotIn("secret-context-must-not-leak", bounded.detail)
        self.assertNotIn("Traceback", bounded.detail)


class PySide6RequirementCheckTests(unittest.TestCase):
    """AC-003: declared canonical pin present and installed PySide6 satisfies it."""

    GOOD_REQUIRES = ["numpy", "PySide6==6.12.0"]

    def test_declared_canonical_pin_and_installed_match_pass(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: list(self.GOOD_REQUIRES),
            installed_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.PASS)
        self.assertIn(CANONICAL_PYSIDE6_REQUIREMENT, result.detail)

    def test_missing_pyside6_requirement_fails(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: ["numpy>=1.26"],
            installed_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("do not include PySide6", result.detail)

    def test_missing_requirements_metadata_fails(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: None,
            installed_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.FAIL)

    def test_missing_distribution_metadata_fails(self) -> None:
        def provider(name: str) -> list[str] | None:
            raise importlib_metadata.PackageNotFoundError(name)

        result = check_pyside6_requirement(requires_provider=provider)
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("was not found", result.detail)

    def test_non_canonical_pin_fails(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: ["PySide6==6.11.0"],
            installed_version_provider=lambda name: "6.11.0",
        )
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("does not match the canonical pin", result.detail)

    def test_unpinned_form_is_unknown(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: ["PySide6>=6.0"],
            installed_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.UNKNOWN)
        self.assertIn("canonical pinned form", result.detail)

    def test_malformed_pin_is_unknown(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: ["PySide6==abc"],
            installed_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.UNKNOWN)

    def test_missing_installed_pyside6_fails(self) -> None:
        def provider(name: str) -> str:
            raise importlib_metadata.PackageNotFoundError(name)

        result = check_pyside6_requirement(
            requires_provider=lambda name: list(self.GOOD_REQUIRES),
            installed_version_provider=provider,
        )
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("PySide6 distribution metadata was not found", result.detail)

    def test_unparseable_installed_version_is_unknown(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: list(self.GOOD_REQUIRES),
            installed_version_provider=lambda name: "six.ten",
        )
        self.assertIs(result.status, CheckStatus.UNKNOWN)
        self.assertIn("could not be parsed", result.detail)

    def test_installed_version_not_satisfying_pin_fails(self) -> None:
        result = check_pyside6_requirement(
            requires_provider=lambda name: list(self.GOOD_REQUIRES),
            installed_version_provider=lambda name: "6.13.0",
        )
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("does not satisfy the canonical pin", result.detail)

    def test_exception_from_requires_provider_is_unknown_when_bounded(self) -> None:
        def provider(name: str) -> list[str] | None:
            raise OSError("disk-on-fire")

        bounded = _run_bounded_check(
            lambda: check_pyside6_requirement(requires_provider=provider),
            _spec("runtime.pyside6_requirement"),
        )
        self.assertIs(bounded.status, CheckStatus.UNKNOWN)
        self.assertIn("OSError", bounded.detail)
        self.assertNotIn("disk-on-fire", bounded.detail)


class QtCompatibilityCheckTests(unittest.TestCase):
    """AC-004: Qt runtime major/minor-compatible with installed PySide6."""

    def test_matching_major_minor_passes(self) -> None:
        result = check_qt_compatibility(
            qt_version="6.12.0",
            pyside6_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.PASS)
        self.assertIn("major/minor-compatible", result.detail)

    def test_same_major_minor_different_patch_passes(self) -> None:
        result = check_qt_compatibility(
            qt_version="6.12.2",
            pyside6_version_provider=lambda name: "6.12.0",
        )
        self.assertIs(result.status, CheckStatus.PASS)

    def test_mismatching_major_minor_fails(self) -> None:
        for runtime in ("6.13.0", "6.11.9", "7.0.1"):
            with self.subTest(runtime=runtime):
                result = check_qt_compatibility(
                    qt_version=runtime,
                    pyside6_version_provider=lambda name: "6.12.0",
                )
                self.assertIs(result.status, CheckStatus.FAIL)
                self.assertIn("not major/minor-compatible", result.detail)

    def test_absent_qt_version_fails(self) -> None:
        for runtime in ("", "   "):
            with self.subTest(runtime=repr(runtime)):
                result = check_qt_compatibility(
                    qt_version=runtime,
                    pyside6_version_provider=lambda name: "6.12.0",
                )
                self.assertIs(result.status, CheckStatus.FAIL)
                self.assertIn("not available", result.detail)

    def test_malformed_qt_version_is_unknown(self) -> None:
        for runtime in ("abc", "6", "x.y.z"):
            with self.subTest(runtime=runtime):
                result = check_qt_compatibility(
                    qt_version=runtime,
                    pyside6_version_provider=lambda name: "6.12.0",
                )
                self.assertIs(result.status, CheckStatus.UNKNOWN)

    def test_missing_installed_pyside6_fails(self) -> None:
        def provider(name: str) -> str:
            raise importlib_metadata.PackageNotFoundError(name)

        result = check_qt_compatibility(qt_version="6.12.0", pyside6_version_provider=provider)
        self.assertIs(result.status, CheckStatus.FAIL)

    def test_unparseable_installed_pyside6_is_unknown(self) -> None:
        result = check_qt_compatibility(
            qt_version="6.12.0",
            pyside6_version_provider=lambda name: "broken",
        )
        self.assertIs(result.status, CheckStatus.UNKNOWN)

    def test_live_qt_runtime_is_compatible(self) -> None:
        result = check_qt_compatibility()
        self.assertIs(result.status, CheckStatus.PASS)


class CapabilityRegistryCheckTests(unittest.TestCase):
    """AC-005: registry invariants; expected NOT_IMPLEMENTED is not a failure."""

    def test_real_registry_passes(self) -> None:
        result = check_capability_registry()
        self.assertIs(result.status, CheckStatus.PASS)
        self.assertIn("NOT_IMPLEMENTED baseline", result.detail)
        self.assertIn("not an input to runtime health", result.detail)

    def test_explicit_real_registry_argument_passes(self) -> None:
        result = check_capability_registry(CAPABILITIES)
        self.assertIs(result.status, CheckStatus.PASS)

    def test_empty_registry_fails(self) -> None:
        result = check_capability_registry(())
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("expected exactly 7", result.detail)

    def test_wrong_record_count_fails(self) -> None:
        for records in (CAPABILITIES[:-1], CAPABILITIES + (CAPABILITIES[0],)):
            with self.subTest(count=len(records)):
                result = check_capability_registry(records)
                self.assertIs(result.status, CheckStatus.FAIL)

    def test_duplicate_ids_fail(self) -> None:
        records = _records({6: {"capability_id": CAPABILITIES[5].capability_id}})
        result = check_capability_registry(records)
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("duplicate capability_id", result.detail)

    def test_empty_id_fails(self) -> None:
        result = check_capability_registry(_records({2: {"capability_id": "  "}}))
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("missing or empty capability_id", result.detail)

    def test_empty_title_fails(self) -> None:
        result = check_capability_registry(_records({3: {"title": ""}}))
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("missing or empty title", result.detail)

    def test_malformed_record_fails(self) -> None:
        records = list(_records())
        records[4] = object()  # type: ignore[list-item]
        result = check_capability_registry(tuple(records))
        self.assertIs(result.status, CheckStatus.FAIL)
        self.assertIn("not a Capability instance", result.detail)

    def test_invalid_or_unexpected_status_fails(self) -> None:
        for status in (None, "NOT_IMPLEMENTED", 7):
            with self.subTest(status=repr(status)):
                result = check_capability_registry(_records({1: {"status": status}}))
                self.assertIs(result.status, CheckStatus.FAIL)
                self.assertIn("invalid status", result.detail)

    def test_bounded_runner_converts_exception_to_unknown(self) -> None:
        def explode() -> CheckResult:
            raise ValueError("registry-vandalism")

        bounded = _run_bounded_check(explode, _spec("workbench.capability_registry"))
        self.assertIs(bounded.status, CheckStatus.UNKNOWN)
        self.assertIn("ValueError", bounded.detail)
        self.assertNotIn("registry-vandalism", bounded.detail)

    def test_bounded_runner_rejects_malformed_check_output(self) -> None:
        for bad in (None, _result(CheckStatus.PASS, check_id="other.check")):
            with self.subTest(bad=repr(bad)):
                bounded = _run_bounded_check(lambda: bad, _spec("runtime.python_supported"))
                self.assertIs(bounded.status, CheckStatus.UNKNOWN)
                self.assertIn("unexpected result shape", bounded.detail)


class AggregationTests(unittest.TestCase):
    """AC-006 + WB1-M02-CR02: strict defensive aggregation (rules A-D).

    The CR02 defect: package 001 aggregated on statuses alone, so two
    PASS records sharing one check_id (three required checks absent)
    produced a false HEALTHY, and malformed/missing collections could
    crash. Every collection below is built from the canonical CHECK_IDS
    (the single source of truth) via the ``_five`` helper — the old
    same-id duplicate PASS pair is now a DEGRADED test case, never the
    HEALTHY case.
    """

    @staticmethod
    def _five(
        statuses: tuple[CheckStatus, ...],
        ids: tuple[str, ...] | None = None,
    ) -> tuple[CheckResult, ...]:
        """A collection over explicit ids (default: canonical order)."""
        chosen = tuple(CHECK_IDS) if ids is None else tuple(ids)
        return tuple(
            CheckResult(check_id, f"Label {check_id}", status, f"Evidence {check_id}")
            for check_id, status in zip(chosen, statuses)
        )

    def test_all_five_required_checks_pass_is_healthy(self) -> None:
        self.assertIs(
            aggregate_health(self._five((CheckStatus.PASS,) * 5)),
            HealthStatus.HEALTHY,
        )

    def test_one_required_check_missing_is_degraded(self) -> None:
        checks = self._five((CheckStatus.PASS,) * 5)
        self.assertIs(aggregate_health(checks[:4]), HealthStatus.DEGRADED)
        self.assertIs(aggregate_health(checks[1:]), HealthStatus.DEGRADED)

    def test_duplicate_ids_are_degraded(self) -> None:
        # The exact CR02 defect case: two PASS records, one id, three absent.
        duplicate_pair = (
            CheckResult(CHECK_IDS[0], "Label", CheckStatus.PASS, "Evidence"),
            CheckResult(CHECK_IDS[0], "Label", CheckStatus.PASS, "Evidence"),
        )
        self.assertIs(aggregate_health(duplicate_pair), HealthStatus.DEGRADED)
        # Five results with one id duplicated (another required id absent).
        dup_five = self._five(
            (CheckStatus.PASS,) * 5,
            ids=(CHECK_IDS[0], CHECK_IDS[0], CHECK_IDS[2], CHECK_IDS[3], CHECK_IDS[4]),
        )
        self.assertIs(aggregate_health(dup_five), HealthStatus.DEGRADED)

    def test_unknown_additional_check_id_is_degraded(self) -> None:
        swapped = self._five(
            (CheckStatus.PASS,) * 5,
            ids=(
                CHECK_IDS[0],
                CHECK_IDS[1],
                "runtime.bogus_check",
                CHECK_IDS[3],
                CHECK_IDS[4],
            ),
        )
        self.assertIs(aggregate_health(swapped), HealthStatus.DEGRADED)
        extra = self._five((CheckStatus.PASS,) * 5) + (
            CheckResult("workbench.extra_check", "Label", CheckStatus.PASS, "Evidence"),
        )
        self.assertIs(aggregate_health(extra), HealthStatus.DEGRADED)

    def test_wrong_order_is_degraded(self) -> None:
        self.assertIs(
            aggregate_health(
                self._five((CheckStatus.PASS,) * 5, ids=tuple(reversed(CHECK_IDS)))
            ),
            HealthStatus.DEGRADED,
        )

    def test_empty_collection_is_degraded(self) -> None:
        for checks in ((), []):
            with self.subTest(checks=checks):
                self.assertIs(aggregate_health(checks), HealthStatus.DEGRADED)

    def test_none_collection_is_degraded_without_exception(self) -> None:
        self.assertIs(aggregate_health(None), HealthStatus.DEGRADED)
        # Non-iterable input must degrade safely, never crash, never HEALTHY.
        self.assertIs(aggregate_health(42), HealthStatus.DEGRADED)

    def test_malformed_records_are_degraded_without_exception(self) -> None:
        valid = list(self._five((CheckStatus.PASS,) * 5))
        for index in range(5):
            for bad in (object(), None, "PASS", 42):
                broken = list(valid)
                broken[index] = bad
                with self.subTest(index=index, bad=type(bad).__name__):
                    self.assertIs(
                        aggregate_health(tuple(broken)), HealthStatus.DEGRADED
                    )

    def test_invalid_status_is_degraded_without_exception(self) -> None:
        for bad_status in (None, "PASS", 7, CheckStatus):
            checks = tuple(
                CheckResult(check_id, "Label", bad_status, "Evidence")
                for check_id in CHECK_IDS
            )
            with self.subTest(bad_status=repr(bad_status)):
                self.assertIs(aggregate_health(checks), HealthStatus.DEGRADED)

    def test_empty_id_label_or_detail_is_degraded(self) -> None:
        for field in ("check_id", "label", "detail"):
            checks = [
                CheckResult(check_id, "Label", CheckStatus.PASS, "Evidence")
                for check_id in CHECK_IDS
            ]
            checks[2] = dataclasses.replace(checks[2], **{field: ""})
            with self.subTest(field=field):
                self.assertIs(
                    aggregate_health(tuple(checks)), HealthStatus.DEGRADED
                )

    def test_one_unknown_among_five_complete_results_is_degraded(self) -> None:
        statuses = (
            CheckStatus.PASS,
            CheckStatus.UNKNOWN,
            CheckStatus.PASS,
            CheckStatus.PASS,
            CheckStatus.PASS,
        )
        self.assertIs(aggregate_health(self._five(statuses)), HealthStatus.DEGRADED)

    def test_one_fail_among_complete_five_is_not_ready(self) -> None:
        statuses = (
            CheckStatus.PASS,
            CheckStatus.PASS,
            CheckStatus.FAIL,
            CheckStatus.PASS,
            CheckStatus.PASS,
        )
        self.assertIs(aggregate_health(self._five(statuses)), HealthStatus.NOT_READY)

    def test_fail_precedence_over_structural_defects(self) -> None:
        fail = CheckStatus.FAIL
        # FAIL among four results (one required check missing).
        four = self._five(
            (CheckStatus.PASS, fail, CheckStatus.PASS, CheckStatus.PASS)
        )
        self.assertIs(aggregate_health(four), HealthStatus.NOT_READY)
        # FAIL among five results with a duplicated id.
        dup = self._five(
            (CheckStatus.PASS, fail, CheckStatus.PASS, CheckStatus.PASS, CheckStatus.PASS),
            ids=(CHECK_IDS[0], CHECK_IDS[1], CHECK_IDS[1], CHECK_IDS[3], CHECK_IDS[4]),
        )
        self.assertIs(aggregate_health(dup), HealthStatus.NOT_READY)
        # FAIL inside an otherwise malformed record (empty label).
        malformed_fail = (
            CheckResult(CHECK_IDS[0], "", fail, "Evidence"),
        ) + self._five((CheckStatus.PASS,) * 4, ids=tuple(CHECK_IDS[1:]))
        self.assertIs(aggregate_health(malformed_fail), HealthStatus.NOT_READY)
        # FAIL with wrong canonical order.
        wrong_order = self._five(
            (fail, CheckStatus.PASS, CheckStatus.PASS, CheckStatus.PASS, CheckStatus.PASS),
            ids=tuple(reversed(CHECK_IDS)),
        )
        self.assertIs(aggregate_health(wrong_order), HealthStatus.NOT_READY)

    def test_extra_pass_record_is_degraded(self) -> None:
        checks = self._five((CheckStatus.PASS,) * 5) + (
            CheckResult(CHECK_IDS[0], "Label2", CheckStatus.PASS, "Evidence2"),
        )
        self.assertIs(aggregate_health(checks), HealthStatus.DEGRADED)

    def test_overall_health_matches_strict_aggregation(self) -> None:
        healthy = DiagnosticsSnapshot(
            self._five((CheckStatus.PASS,) * 5), current_local_timestamp()
        )
        self.assertIs(overall_health(healthy), HealthStatus.HEALTHY)
        defective = DiagnosticsSnapshot(
            (
                CheckResult(CHECK_IDS[0], "Label", CheckStatus.PASS, "Evidence"),
                CheckResult(CHECK_IDS[0], "Label", CheckStatus.PASS, "Evidence"),
            ),
            current_local_timestamp(),
        )
        self.assertIs(overall_health(defective), HealthStatus.DEGRADED)
        empty = DiagnosticsSnapshot((), current_local_timestamp())
        self.assertIs(overall_health(empty), HealthStatus.DEGRADED)

    def test_table_driven_aggregation_matrix(self) -> None:
        five = self._five
        cases = [
            (five((CheckStatus.PASS,) * 5), HealthStatus.HEALTHY),
            (
                five(
                    (
                        CheckStatus.PASS,
                        CheckStatus.UNKNOWN,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                    )
                ),
                HealthStatus.DEGRADED,
            ),
            (
                five(
                    (
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                        CheckStatus.UNKNOWN,
                    )
                ),
                HealthStatus.DEGRADED,
            ),
            (
                five((CheckStatus.FAIL,) + (CheckStatus.PASS,) * 4),
                HealthStatus.NOT_READY,
            ),
            (
                five(
                    (
                        CheckStatus.UNKNOWN,
                        CheckStatus.FAIL,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                        CheckStatus.PASS,
                    )
                ),
                HealthStatus.NOT_READY,
            ),
            (five((CheckStatus.UNKNOWN,) * 5), HealthStatus.DEGRADED),
            ((), HealthStatus.DEGRADED),
            (
                five((CheckStatus.PASS,) * 5, ids=tuple(reversed(CHECK_IDS))),
                HealthStatus.DEGRADED,
            ),
        ]
        for checks, expected in cases:
            with self.subTest(expected=expected.display, count=len(checks)):
                self.assertIs(aggregate_health(checks), expected)

    def test_display_renders_not_ready_with_space(self) -> None:
        self.assertEqual(HealthStatus.NOT_READY.display, "NOT READY")
        self.assertEqual(HealthStatus.HEALTHY.display, "HEALTHY")
        self.assertEqual(HealthStatus.DEGRADED.display, "DEGRADED")
        self.assertEqual(
            {status.value for status in CheckStatus}, {"PASS", "FAIL", "UNKNOWN"}
        )

    def test_counts_are_derived_and_zero_filled(self) -> None:
        checks = (
            _result(CheckStatus.PASS),
            _result(CheckStatus.PASS),
            _result(CheckStatus.UNKNOWN),
            _result(CheckStatus.FAIL),
        )
        counts = count_by_status(checks)
        self.assertEqual(counts[CheckStatus.PASS], 2)
        self.assertEqual(counts[CheckStatus.UNKNOWN], 1)
        self.assertEqual(counts[CheckStatus.FAIL], 1)
        empty = count_by_status(())
        self.assertEqual(
            empty,
            {CheckStatus.PASS: 0, CheckStatus.UNKNOWN: 0, CheckStatus.FAIL: 0},
        )

    def test_healthy_snapshot_requires_every_check_to_pass(self) -> None:
        snapshot = collect_diagnostics()
        health = overall_health(snapshot)
        self.assertIs(health, aggregate_health(snapshot.checks))
        if health is HealthStatus.HEALTHY:
            self.assertTrue(
                all(result.status is CheckStatus.PASS for result in snapshot.checks)
            )
            self.assertEqual(len(snapshot.checks), len(CHECK_IDS))


class CollectorSideEffectTests(unittest.TestCase):
    """AC-009: synchronous, bounded, in-memory only; no threads or writes."""

    def test_repeated_collection_produces_distinct_fresh_snapshots(self) -> None:
        first = collect_diagnostics()
        second = collect_diagnostics()
        self.assertIsNot(first, second)
        self.assertEqual(
            tuple(result.check_id for result in first.checks),
            tuple(result.check_id for result in second.checks),
        )
        self.assertGreaterEqual(second.checked_at, first.checked_at)
        self.assertEqual(
            {field.name for field in dataclasses.fields(DiagnosticsSnapshot)},
            {"checks", "checked_at"},
        )

    def test_collection_creates_no_threads(self) -> None:
        before = threading.active_count()
        for _ in range(3):
            collect_diagnostics()
        self.assertEqual(threading.active_count(), before)

    def test_collection_writes_no_files(self) -> None:
        real_open = builtins.open
        attempted_writes: list[str] = []

        def guarded_open(file, mode="r", *args, **kwargs):  # noqa: ANN001
            if any(flag in mode for flag in ("w", "a", "x", "+")):
                attempted_writes.append(str(file))
                # Record and refuse: the collection itself must never write.
                raise AssertionError(f"diagnostics attempted a file write: {file!r}")
            return real_open(file, mode, *args, **kwargs)

        with mock.patch("builtins.open", side_effect=guarded_open):
            snapshot = collect_diagnostics()
        self.assertEqual(attempted_writes, [])
        self.assertEqual(len(snapshot.checks), len(CHECK_IDS))

    def test_timestamp_advances_with_real_clock(self) -> None:
        before = current_local_timestamp() - timedelta(seconds=1)
        snapshot = collect_diagnostics()
        self.assertGreaterEqual(snapshot.checked_at, before)


class BoundedCollectionTests(unittest.TestCase):
    """AC-010: exceptions become UNKNOWN; nothing crashes; nothing fakes PASS."""

    def test_distribution_metadata_exception_is_unknown_not_fail_or_pass(self) -> None:
        with mock.patch.object(
            importlib_metadata,
            "version",
            side_effect=RuntimeError("boom-host-detail"),
        ):
            snapshot = collect_diagnostics()
        by_id = {result.check_id: result for result in snapshot.checks}
        distribution = by_id["runtime.workbench_distribution"]
        self.assertIs(distribution.status, CheckStatus.UNKNOWN)
        self.assertIn("RuntimeError", distribution.detail)
        self.assertNotIn("boom-host-detail", distribution.detail)
        self.assertEqual(len(snapshot.checks), len(CHECK_IDS))
        self.assertIsNot(overall_health(snapshot), HealthStatus.HEALTHY)

    def test_requires_metadata_exception_is_unknown(self) -> None:
        with mock.patch.object(
            importlib_metadata,
            "requires",
            side_effect=RuntimeError("boom"),
        ):
            snapshot = collect_diagnostics()
        by_id = {result.check_id: result for result in snapshot.checks}
        self.assertIs(by_id["runtime.pyside6_requirement"].status, CheckStatus.UNKNOWN)

    def test_snapshot_survives_failing_metadata(self) -> None:
        with mock.patch.object(
            importlib_metadata, "version", side_effect=RuntimeError("boom")
        ):
            snapshot = collect_diagnostics()
        self.assertEqual(
            tuple(result.check_id for result in snapshot.checks), CHECK_IDS
        )
        for result in snapshot.checks:
            self.assertIsInstance(result.status, CheckStatus)
            self.assertTrue(result.detail.strip())


if __name__ == "__main__":
    unittest.main()
