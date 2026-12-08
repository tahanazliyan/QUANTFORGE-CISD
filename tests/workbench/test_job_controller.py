"""WB1-M03 AC-002..AC-009: JobController lifecycle, threading and history.

Standard-library ``unittest`` plus the real Qt threading primitives
(QThread + queued signals). The registered callable is injected through
the fixed test seam the Mission mandates (AC-003 "injected collector
call-count test"); production always uses the immutable
``PRODUCTION_JOBS`` registry. Every run in these tests is an actual
explicit ``start_run`` — nothing auto-runs.

Every test class inherits ``ControllerTestCase``, whose tearDown settles
any active run and deletes the controllers, so no worker thread can
survive into the next test (or into interpreter shutdown).
"""

from __future__ import annotations

import builtins
import inspect
import threading
import time
import unittest
import uuid
from datetime import datetime

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication

from quantforge_workbench.diagnostics import (
    CHECK_IDS,
    CheckResult,
    CheckStatus,
    DiagnosticsSnapshot,
    collect_diagnostics,
)
from quantforge_workbench.domain.job_models import (
    JobDefinition,
    JobExecutorKind,
    JobState,
)
from quantforge_workbench.domain.job_registry import (
    PRODUCTION_JOBS,
    get_job,
    get_production_job,
)
from quantforge_workbench.job_controller import (
    BLOCKED_ACTIVE_SUMMARY,
    BLOCKED_PRECONDITION_SUMMARY,
    FAILED_SUMMARY,
    INDETERMINATE_SUMMARY,
    MAX_HISTORY_RECORDS,
    JobController,
    passed_result_summary,
    validate_diagnostics_snapshot,
)
from quantforge_workbench.job_controller import _DiagnosticsWorker

_QT_APPLICATION: QApplication | None = None


def setUpModule() -> None:
    global _QT_APPLICATION
    _QT_APPLICATION = QApplication.instance() or QApplication([])


def tearDownModule() -> None:
    global _QT_APPLICATION
    _QT_APPLICATION = None


#: A fixed timezone-aware timestamp for synthetic snapshots.
FIXED_MOMENT = datetime(2026, 12, 4, 12, 0, 0).astimezone()
ALL_PASS = (CheckStatus.PASS,) * 5


def make_snapshot(
    statuses: tuple[CheckStatus, ...] = ALL_PASS,
) -> DiagnosticsSnapshot:
    """A structurally valid snapshot over the five canonical checks."""
    checks = tuple(
        CheckResult(check_id, f"Label for {check_id}", status, f"Evidence {check_id}")
        for check_id, status in zip(CHECK_IDS, statuses)
    )
    return DiagnosticsSnapshot(checks, FIXED_MOMENT)


def make_job(callable_, job_id: str = "test.injected_job") -> JobDefinition:
    """A fixed test definition wrapping an injected callable (test seam)."""
    return JobDefinition(
        job_id=job_id,
        version="0.0.1",
        title="Injected test task",
        executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
        callable=callable_,
        output_type_name="DiagnosticsSnapshot",
    )


def settle(controller: JobController, timeout: float = 10.0) -> bool:
    """Pump the GUI-thread event loop until the run settles (cleanup done)."""
    deadline = time.monotonic() + timeout
    while controller.is_active() and time.monotonic() < deadline:
        QCoreApplication.processEvents()
        time.sleep(0.002)
    QCoreApplication.processEvents()
    return not controller.is_active()


def wait_until(predicate, timeout: float = 5.0) -> None:
    """Pump events until ``predicate()`` is true (or time out -> failure)."""
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        QCoreApplication.processEvents()
        time.sleep(0.002)


def pump(times: int = 3) -> None:
    """Drain the GUI-thread event loop a few extra times."""
    for _ in range(times):
        QCoreApplication.processEvents()


class ControllerTestCase(unittest.TestCase):
    """Base class: tracks controllers and guarantees clean teardown."""

    def setUp(self) -> None:
        self.controllers: list[JobController] = []

    def tearDown(self) -> None:
        for controller in self.controllers:
            settle(controller, timeout=5.0)
            controller.deleteLater()
        QCoreApplication.processEvents()

    def track(self, controller: JobController) -> JobController:
        self.controllers.append(controller)
        return controller


class RegistryTests(ControllerTestCase):
    """AC-002: the production registry is fixed and exactly one job."""

    def test_production_registry_has_exactly_the_approved_job(self) -> None:
        self.assertEqual(len(PRODUCTION_JOBS), 1)
        job = get_production_job()
        self.assertEqual(job.job_id, "workbench.runtime_diagnostics")
        self.assertEqual(job.version, "1.0.0")
        self.assertEqual(job.title, "Local Runtime Diagnostics")
        self.assertEqual(job.executor_kind, JobExecutorKind.IN_PROCESS_DIAGNOSTICS)
        self.assertEqual(job.output_type_name, "DiagnosticsSnapshot")

    def test_callable_is_the_accepted_m02_collector_itself(self) -> None:
        # The fixed registered callable IS the existing collector function
        # object — never a path, never looked up dynamically.
        self.assertIs(get_production_job().callable, collect_diagnostics)

    def test_production_job_declares_no_extended_capabilities(self) -> None:
        job = get_production_job()
        self.assertFalse(job.network_capability)
        self.assertFalse(job.mt5_broker_capability)
        self.assertFalse(job.filesystem_write_capability)
        self.assertFalse(job.subprocess_shell_capability)

    def test_registry_lookup_and_immutability(self) -> None:
        self.assertIs(
            get_job("workbench.runtime_diagnostics"), get_production_job()
        )
        self.assertIsNone(get_job("nonexistent.job"))
        with self.assertRaises(TypeError):
            PRODUCTION_JOBS[0] = get_production_job()  # type: ignore[index]

    def test_controller_defaults_to_the_production_registry(self) -> None:
        controller = self.track(JobController())
        self.assertEqual(controller.registered_jobs(), PRODUCTION_JOBS)


class ExplicitRunTests(ControllerTestCase):
    """AC-003: an explicit run invokes the collector exactly once."""

    def test_no_run_at_construction(self) -> None:
        controller = self.track(JobController())
        self.assertEqual(controller.history(), ())
        self.assertFalse(controller.is_active())

    def test_injected_collector_runs_exactly_once_and_returns_a_snapshot(self) -> None:
        calls = []

        def counting_callable() -> DiagnosticsSnapshot:
            calls.append(threading.current_thread())
            return make_snapshot()

        controller = self.track(
            JobController(jobs=(make_job(counting_callable),))
        )
        run = controller.start_run()
        self.assertIs(run.state, JobState.PREPARED)
        self.assertTrue(settle(controller))
        self.assertEqual(len(calls), 1)
        history = controller.history()
        self.assertEqual(len(history), 1)
        record = history[0]
        self.assertIs(record.state, JobState.PASSED)
        self.assertIsInstance(record.result, DiagnosticsSnapshot)
        self.assertEqual(record.error_detail, "")
        self.assertIsNotNone(record.duration_seconds)
        self.assertGreaterEqual(record.duration_seconds, 0.0)
        self.assertEqual(record.job_id, "test.injected_job")
        self.assertEqual(record.job_version, "0.0.1")

    def test_real_collector_integration_run(self) -> None:
        # Production definition: the real M02 collector, exactly once.
        controller = self.track(JobController())
        controller.start_run()
        self.assertTrue(settle(controller))
        record = controller.history()[0]
        self.assertIs(record.state, JobState.PASSED)
        self.assertIsInstance(record.result, DiagnosticsSnapshot)
        self.assertEqual(
            tuple(check.check_id for check in record.result.checks), CHECK_IDS
        )

    def test_timestamps_are_aware_and_ordered(self) -> None:
        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        controller.start_run()
        self.assertTrue(settle(controller))
        record = controller.history()[0]
        for moment in (record.created_at, record.started_at, record.finished_at):
            self.assertIsInstance(moment, datetime)
            self.assertIsNotNone(moment.tzinfo)
        self.assertLessEqual(record.created_at, record.started_at)  # type: ignore[arg-type]
        self.assertLessEqual(record.started_at, record.finished_at)  # type: ignore[arg-type]

    def test_duration_uses_a_monotonic_clock(self) -> None:
        def slow_call() -> DiagnosticsSnapshot:
            time.sleep(0.02)
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(slow_call),)))
        controller.start_run()
        self.assertTrue(settle(controller))
        duration = controller.history()[0].duration_seconds
        self.assertGreaterEqual(duration, 0.01)

    def test_new_run_gets_a_new_id_and_never_mutates_a_prior_record(self) -> None:
        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        first = controller.start_run()
        self.assertTrue(settle(controller))
        first_snapshot = controller.history()[0]
        second = controller.start_run()
        self.assertTrue(settle(controller))
        self.assertNotEqual(first.run_id, second.run_id)
        history = controller.history()
        self.assertEqual(len(history), 2)
        # The prior record is untouched: same identity, same terminal state.
        self.assertEqual(history[0], first_snapshot)
        self.assertIs(history[1].state, JobState.PASSED)


class HealthVersusJobStateTests(ControllerTestCase):
    """AC-005: Job PASSED is distinct from Runtime Health."""

    def test_every_runtime_health_outcome_is_still_a_passed_job(self) -> None:
        cases = (
            (ALL_PASS, "HEALTHY", "PASS: 5"),
            (
                (CheckStatus.PASS, CheckStatus.UNKNOWN, CheckStatus.PASS,
                 CheckStatus.PASS, CheckStatus.PASS),
                "DEGRADED",
                "UNKNOWN: 1",
            ),
            (
                (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL,
                 CheckStatus.PASS, CheckStatus.PASS),
                "NOT READY",
                "FAIL: 1",
            ),
        )
        for statuses, health_display, count_text in cases:
            with self.subTest(health=health_display):
                snapshot = make_snapshot(statuses)
                controller = self.track(
                    JobController(jobs=(make_job(lambda s=snapshot: s),))
                )
                controller.start_run()
                self.assertTrue(settle(controller))
                record = controller.history()[0]
                self.assertIs(record.state, JobState.PASSED)
                self.assertIn(f"Runtime Health: {health_display}", record.summary)
                self.assertIn(count_text, record.summary)
                # The health value is the diagnostics result, unchanged.
                self.assertIn(
                    health_display,
                    passed_result_summary(record.result),  # type: ignore[arg-type]
                )


class ThreadOwnershipTests(ControllerTestCase):
    """AC-006: the worker runs off the GUI thread; updates land on it."""

    def test_worker_executes_outside_the_gui_thread(self) -> None:
        seen: dict = {}

        def probe() -> DiagnosticsSnapshot:
            seen["thread"] = threading.current_thread()
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(probe),)))
        controller.start_run()
        self.assertTrue(settle(controller))
        self.assertIn("thread", seen)
        self.assertIsNot(seen["thread"], threading.main_thread())

    def test_history_updates_are_delivered_on_the_gui_thread(self) -> None:
        threads: list = []
        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        controller.history_changed.connect(
            lambda: threads.append(threading.current_thread())
        )
        controller.start_run()
        self.assertTrue(settle(controller))
        self.assertTrue(threads)
        for thread in threads:
            self.assertIs(thread, threading.main_thread())

    def test_worker_receives_no_ui_object(self) -> None:
        # The worker constructor takes only the fixed definition, the run
        # identity and an optional parent; a structural check pins that
        # contract (no widget, page, window or history reference).
        parameters = list(inspect.signature(_DiagnosticsWorker.__init__).parameters)
        self.assertEqual(parameters, ["self", "definition", "run_id", "parent"])


class WorkerLifecycleCleanupTests(ControllerTestCase):
    """R1 regression: worker QObject destruction via the Qt-recommended
    ``thread.finished -> worker.deleteLater`` pattern (review finding
    QF-ARENA-REVIEW-WB1-M03-R1).

    Evidence standard from the finding: actual QObject destruction is
    verified through the Qt ``destroyed`` signal AND ``shiboken6.isValid``
    (real C++ object lifetime) — never merely by checking that the
    controller's Python reference became ``None``. The pre-R1 pattern
    (late ``worker.deleteLater()`` from the GUI thread after the worker
    thread had died) empirically leaked the worker: its deferred deletion
    was never processed, so ``isValid`` stayed True and ``destroyed``
    never fired — both assertions below would fail on that pattern.
    """

    def test_worker_destroyed_after_thread_finished_not_during_run(self) -> None:
        from shiboken6 import isValid

        gate = threading.Event()

        def blocking() -> DiagnosticsSnapshot:
            gate.wait(5.0)
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(blocking),)))
        controller.start_run()
        # Wait until the worker confirmed (PREPARED -> RUNNING), so the
        # "still running" assertions below are about a live worker.
        wait_until(lambda: controller.history()[0].state is JobState.RUNNING)
        worker = controller._worker
        thread = controller._thread
        self.assertIsNotNone(worker)
        self.assertIsNotNone(thread)
        destroyed: list = []
        worker.destroyed.connect(lambda *_: destroyed.append(1))

        # While the task is still running: the worker must be ALIVE and
        # the controller must retain both strong references.
        self.assertTrue(controller.is_active())
        self.assertIs(controller._worker, worker)
        self.assertIs(controller._thread, thread)
        self.assertTrue(isValid(worker))
        self.assertEqual(destroyed, [])

        gate.set()
        self.assertTrue(settle(controller))
        pump(3)

        # After the real thread-finished cleanup: destroyed through the
        # Qt signal exactly once, the C++ object is gone, the controller
        # released its references and became inactive, and the run is
        # truthfully terminal (PASSED).
        self.assertEqual(len(destroyed), 1)
        self.assertFalse(isValid(worker))
        self.assertIsNone(controller._worker)
        self.assertIsNone(controller._thread)
        self.assertFalse(controller.is_active())
        self.assertIs(controller.history()[0].state, JobState.PASSED)

    def test_repeated_runs_leave_no_obsolete_worker_qobjects(self) -> None:
        from shiboken6 import isValid

        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        workers: list = []
        for _ in range(5):
            controller.start_run()
            worker = controller._worker
            self.assertIsNotNone(worker)
            self.assertTrue(settle(controller))
            pump(3)
            # Every previously captured worker must already be destroyed
            # by the time this assertion runs — obsolete worker QObjects
            # never accumulate across runs.
            for previous in workers:
                self.assertFalse(isValid(previous))
            workers.append(worker)
        for worker in workers:
            self.assertFalse(isValid(worker))
        self.assertIsNone(controller._worker)
        self.assertIsNone(controller._thread)
        self.assertFalse(controller.is_active())
        self.assertEqual(len(controller.history()), 5)


class SingleActiveRunTests(ControllerTestCase):
    """AC-007: at most one active run; a second start is BLOCKED, never queued."""

    def test_second_concurrent_start_is_blocked_and_never_invokes(self) -> None:
        gate = threading.Event()
        calls = []

        def blocking_callable() -> DiagnosticsSnapshot:
            calls.append(1)
            gate.wait(5.0)
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(blocking_callable),)))
        first = controller.start_run()
        self.assertTrue(controller.is_active())
        # Wait until the worker really invoked the callable, so the
        # second start is rejected against a demonstrably running worker.
        wait_until(lambda: len(calls) == 1)
        self.assertEqual(len(calls), 1)
        second = controller.start_run()
        self.assertIs(second.state, JobState.BLOCKED)
        self.assertEqual(second.summary, BLOCKED_ACTIVE_SUMMARY)
        self.assertEqual(len(calls), 1)  # the blocked start invoked nothing
        # Exactly one worker thread exists for the one active run.
        self.assertIsNotNone(controller._thread)
        gate.set()
        self.assertTrue(settle(controller))
        history = controller.history()
        self.assertEqual(len(history), 2)
        self.assertIs(history[0].state, JobState.PASSED)
        self.assertIs(history[0].run_id, first.run_id)
        self.assertIs(history[1].state, JobState.BLOCKED)

    def test_start_after_settlement_runs_again(self) -> None:
        calls = []

        def counting() -> DiagnosticsSnapshot:
            calls.append(1)
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(counting),)))
        controller.start_run()
        self.assertTrue(settle(controller))
        controller.start_run()
        self.assertTrue(settle(controller))
        self.assertEqual(len(calls), 2)

    def test_blocked_precondition_record_without_jobs(self) -> None:
        controller = self.track(JobController(jobs=()))
        record = controller.start_run()
        self.assertIs(record.state, JobState.BLOCKED)
        self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
        self.assertIsNone(controller._thread)
        self.assertFalse(controller.is_active())

    def test_unknown_job_id_is_blocked_not_dynamically_loaded(self) -> None:
        controller = self.track(JobController())
        record = controller.start_run(job_id="nonexistent.job")
        self.assertIs(record.state, JobState.BLOCKED)
        self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
        self.assertIsNone(controller._thread)


class NegativeEvidenceTests(ControllerTestCase):
    """AC-008: exceptions and malformed results can never become PASSED."""

    def test_execution_exception_is_failed_with_class_name_only(self) -> None:
        def raiser() -> DiagnosticsSnapshot:
            raise RuntimeError("host-secret-message-must-not-leak")

        controller = self.track(JobController(jobs=(make_job(raiser),)))
        controller.start_run()
        self.assertTrue(settle(controller))
        record = controller.history()[0]
        self.assertIs(record.state, JobState.FAILED)
        self.assertEqual(record.error_detail, "RuntimeError")
        self.assertEqual(record.summary, FAILED_SUMMARY)
        self.assertIsNone(record.result)
        # No message, traceback, hostname or personal data in the record.
        rendered = repr(record)
        self.assertNotIn("host-secret-message-must-not-leak", rendered)
        self.assertNotIn("Traceback", rendered)

    def test_malformed_or_missing_results_are_indeterminate(self) -> None:
        four_checks = tuple(
            CheckResult(check_id, "L", CheckStatus.PASS, "E")
            for check_id in CHECK_IDS[:4]
        )
        wrong_order = tuple(
            CheckResult(check_id, "L", CheckStatus.PASS, "E")
            for check_id in reversed(CHECK_IDS)
        )
        empty_detail = tuple(
            CheckResult(
                check_id,
                "L",
                CheckStatus.PASS,
                "" if check_id == CHECK_IDS[2] else "E",
            )
            for check_id in CHECK_IDS
        )
        naive_moment = DiagnosticsSnapshot(
            tuple(
                CheckResult(check_id, "L", CheckStatus.PASS, "E")
                for check_id in CHECK_IDS
            ),
            datetime(2026, 12, 4, 12, 0, 0),
        )
        malformed_payloads = {
            "int payload": 42,
            "None payload": None,
            "dict payload": {"checks": ()},
            "string payload": "PASSED",
            "snapshot with four checks": DiagnosticsSnapshot(
                four_checks, FIXED_MOMENT
            ),
            "snapshot with wrong order": DiagnosticsSnapshot(
                wrong_order, FIXED_MOMENT
            ),
            "snapshot with empty detail": DiagnosticsSnapshot(
                empty_detail, FIXED_MOMENT
            ),
            "snapshot with naive timestamp": naive_moment,
        }
        for label, payload in malformed_payloads.items():
            with self.subTest(case=label):
                controller = self.track(
                    JobController(jobs=(make_job(lambda p=payload: p),))
                )
                controller.start_run()
                self.assertTrue(settle(controller))
                record = controller.history()[0]
                self.assertIs(record.state, JobState.INDETERMINATE)
                self.assertEqual(record.summary, INDETERMINATE_SUMMARY)
                self.assertIsNone(record.result)

    def test_duplicate_completion_cannot_rewrite_a_terminal_state(self) -> None:
        snapshot = make_snapshot()
        controller = self.track(
            JobController(jobs=(make_job(lambda: snapshot),))
        )
        controller.start_run()
        self.assertTrue(settle(controller))
        record = controller.history()[0]
        self.assertIs(record.state, JobState.PASSED)
        before = len(controller.history())
        # A duplicate/stale completion signal must change nothing.
        controller._on_worker_succeeded(str(record.run_id), snapshot)
        controller._on_worker_succeeded(str(record.run_id), 42)
        controller._on_worker_failed(str(record.run_id), "RuntimeError")
        self.assertEqual(len(controller.history()), before)
        self.assertIs(controller.history()[0].state, JobState.PASSED)

    def test_malformed_signal_identities_are_ignored_without_crash(self) -> None:
        controller = self.track(JobController())
        controller._on_worker_started("not-a-uuid")
        controller._on_worker_started("")
        controller._on_worker_succeeded(str(uuid.uuid4()), make_snapshot())
        controller._on_worker_failed(str(uuid.uuid4()), "RuntimeError")
        self.assertEqual(controller.history(), ())

    def test_unexpected_termination_is_indeterminate_never_success(self) -> None:
        # White-box but safe: no real thread is involved — the handler is
        # exercised on a manually prepared active PREPARED record, the
        # exact state a worker that died before its signals would leave.
        controller = self.track(JobController())
        definition = get_production_job()
        run = controller._create_record(
            definition, JobState.PREPARED, "prepared"
        )
        controller._active_run_id = run.run_id
        controller._on_thread_finished()
        record = controller.history()[0]
        self.assertIs(record.state, JobState.INDETERMINATE)
        self.assertFalse(controller.is_active())

    def test_cleanup_releases_thread_and_worker_references(self) -> None:
        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        controller.start_run()
        self.assertIsNotNone(controller._thread)
        self.assertTrue(settle(controller))
        self.assertIsNone(controller._thread)
        self.assertIsNone(controller._worker)
        self.assertFalse(controller.is_active())


class HistoryCapTests(ControllerTestCase):
    """AC-009: capped at 50 terminal records; memory-only; never evicts active."""

    def _run_n(self, controller: JobController, count: int) -> list:
        run_ids = []
        for _ in range(count):
            run = controller.start_run()
            self.assertTrue(settle(controller))
            run_ids.append(run.run_id)
        return run_ids

    def test_history_is_capped_at_fifty_and_evicts_oldest_terminal(self) -> None:
        controller = self.track(
            JobController(jobs=(make_job(lambda: make_snapshot()),))
        )
        run_ids = self._run_n(controller, MAX_HISTORY_RECORDS + 5)
        history = controller.history()
        self.assertEqual(len(history), MAX_HISTORY_RECORDS)
        # All 50 survivors are terminal (the cap only evicts terminals).
        for record in history:
            self.assertIn(
                record.state,
                (JobState.PASSED, JobState.FAILED, JobState.BLOCKED,
                 JobState.INDETERMINATE),
            )
        history_ids = {record.run_id for record in history}
        # The five oldest runs were evicted; the newest fifty are kept.
        self.assertFalse(set(run_ids[:5]) & history_ids)
        self.assertTrue(set(run_ids[5:]) <= history_ids)

    def test_an_active_record_is_never_evicted(self) -> None:
        gate = threading.Event()
        state = {"n": 0}

        def mixed() -> DiagnosticsSnapshot:
            # The first 50 calls answer instantly; call 51 (the active
            # run that crosses the cap) blocks until the test releases it.
            state["n"] += 1
            if state["n"] > MAX_HISTORY_RECORDS:
                gate.wait(5.0)
            return make_snapshot()

        controller = self.track(JobController(jobs=(make_job(mixed),)))
        self._run_n(controller, MAX_HISTORY_RECORDS)
        self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)
        # Starting the active run appends record #51: the eviction must
        # remove the oldest TERMINAL record, never the active one.
        active = controller.start_run()
        self.assertTrue(controller.is_active())
        history = controller.history()
        self.assertEqual(len(history), MAX_HISTORY_RECORDS)
        self.assertIn(active.run_id, {record.run_id for record in history})
        gate.set()
        self.assertTrue(settle(controller))
        self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)

    def test_restart_begins_empty_and_nothing_is_persisted(self) -> None:
        opens: list = []
        real_open = builtins.open

        def guarded_open(*args, **kwargs):
            opens.append(args)
            return real_open(*args, **kwargs)

        builtins.open = guarded_open  # type: ignore[assignment]
        try:
            controller = self.track(
                JobController(jobs=(make_job(lambda: make_snapshot()),))
            )
            self._run_n(controller, 3)
        finally:
            builtins.open = real_open  # type: ignore[assignment]
        self.assertEqual(len(controller.history()), 3)
        self.assertEqual(opens, [])  # zero file opens during real runs
        # A "restart" (a fresh controller) begins empty — history lives
        # only for the process lifetime; nothing is stored anywhere.
        fresh = self.track(JobController())
        self.assertEqual(fresh.history(), ())


class SnapshotValidationTests(ControllerTestCase):
    """The structural validator behind PASSED/INDETERMINATE (section 2.3)."""

    def test_validator_accepts_only_valid_canonical_snapshots(self) -> None:
        self.assertTrue(validate_diagnostics_snapshot(make_snapshot()))
        self.assertFalse(validate_diagnostics_snapshot(None))
        self.assertFalse(validate_diagnostics_snapshot(object()))
        # A structurally valid snapshot whose health is NOT READY still
        # validates: the job is PASSED while the health result stands.
        self.assertTrue(
            validate_diagnostics_snapshot(make_snapshot((CheckStatus.FAIL,) * 5))
        )


if __name__ == "__main__":
    unittest.main()
