"""WB1-M03 AC-010/AC-011/AC-012 + page-level AC-005/AC-006/AC-013:
Job Center page rendering, the empty state, the lifecycle/state display,
the health-vs-job-state distinction and the window close guard.

Real Qt widgets on the offscreen platform — nothing is mocked. The
controller (and its registered callable) is injected through the fixed
test seam so every displayed value is verifiable; the production page
with the real collector is exercised too. Constructing the page never
starts a job; only an explicit click does.
"""

from __future__ import annotations

import threading
import time
import unittest
from datetime import datetime

from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import (
    QLabel,
    QApplication,
    QCheckBox,
    QListWidget,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QWidget,
)

from quantforge_workbench.diagnostics import (
    CHECK_IDS,
    CheckResult,
    CheckStatus,
    DiagnosticsSnapshot,
)
from quantforge_workbench.domain.job_models import (
    JobDefinition,
    JobExecutorKind,
    JobState,
)
from quantforge_workbench.job_controller import (
    BLOCKED_ACTIVE_SUMMARY,
    FAILED_SUMMARY,
    INDETERMINATE_SUMMARY,
    JobController,
)
from quantforge_workbench.ui.main_window import (
    JOB_CLOSE_GUARD_MESSAGE,
    MINIMUM_WINDOW_SIZE,
    WorkbenchMainWindow,
)
from quantforge_workbench.ui.pages.job_center_page import (
    EMPTY_STATE_TEXT,
    SESSION_NOTICE_TEXT,
    JobCenterPage,
)

_QT_APPLICATION: QApplication | None = None


def setUpModule() -> None:
    global _QT_APPLICATION
    _QT_APPLICATION = QApplication.instance() or QApplication([])


def tearDownModule() -> None:
    global _QT_APPLICATION
    _QT_APPLICATION = None


FIXED_MOMENT = datetime(2026, 12, 4, 12, 0, 0).astimezone()
ALL_PASS = (CheckStatus.PASS,) * 5


def make_snapshot(
    statuses: tuple[CheckStatus, ...] = ALL_PASS,
) -> DiagnosticsSnapshot:
    checks = tuple(
        CheckResult(check_id, f"Label for {check_id}", status, f"Evidence {check_id}")
        for check_id, status in zip(CHECK_IDS, statuses)
    )
    return DiagnosticsSnapshot(checks, FIXED_MOMENT)


def make_job(callable_, job_id: str = "test.page_job") -> JobDefinition:
    return JobDefinition(
        job_id=job_id,
        version="0.0.1",
        title="Injected test task",
        executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
        callable=callable_,
        output_type_name="DiagnosticsSnapshot",
    )


def settle(controller: JobController, timeout: float = 10.0) -> bool:
    deadline = time.monotonic() + timeout
    while controller.is_active() and time.monotonic() < deadline:
        QCoreApplication.processEvents()
        time.sleep(0.002)
    QCoreApplication.processEvents()
    return not controller.is_active()


def pump(times: int = 3) -> None:
    for _ in range(times):
        QCoreApplication.processEvents()


class PageHarness(unittest.TestCase):
    """Base: a shown page with an injected controller, cleaned up safely."""

    def setUp(self) -> None:
        self.controllers: list[JobController] = []
        self.pages: list[JobCenterPage] = []
        self.pages_shown: list[JobCenterPage] = []

    def tearDown(self) -> None:
        # Never leave a worker thread running into the next test.
        for controller in self.controllers:
            deadline = time.monotonic() + 5.0
            while controller.is_active() and time.monotonic() < deadline:
                QCoreApplication.processEvents()
                time.sleep(0.002)
        for page in self.pages_shown:
            page.close()
        for page in self.pages:
            page.deleteLater()
        for controller in self.controllers:
            controller.deleteLater()
        pump(5)

    def build_page(self, controller: JobController | None = None) -> JobCenterPage:
        page = JobCenterPage(controller=controller)
        self.pages.append(page)
        page.show()
        pump()
        self.pages_shown.append(page)
        return page

    def build_controller(self, callable_, job_id: str = "test.page_job"):
        controller = JobController(jobs=(make_job(callable_, job_id),))
        self.controllers.append(controller)
        return controller

    # -- lookup helpers -------------------------------------------------
    @staticmethod
    def widget(parent: QWidget, object_name: str) -> QWidget | None:
        return parent.findChild(QWidget, object_name)

    def text(self, parent: QWidget, object_name: str) -> str:
        widget = self.widget(parent, object_name)
        self.assertIsNotNone(widget, f"missing widget {object_name}")
        return str(widget.text())  # type: ignore[union-attr]

    def run_rows(self, page: JobCenterPage) -> int:
        return sum(
            1
            for widget in page.findChildren(QWidget)
            if widget.objectName().startswith("job_run_row_")
        )

    def click_run(self, page: JobCenterPage) -> None:
        button = self.widget(page, "run_diagnostics_button")
        self.assertIsNotNone(button)
        button.click()  # type: ignore[union-attr]
        pump()


class EmptyStateTests(PageHarness):
    """AC-010: truthful empty state; nothing auto-runs."""

    def test_empty_state_text_is_exact_and_visible(self) -> None:
        page = self.build_page(self.build_controller(lambda: make_snapshot()))
        empty = self.widget(page, "job_empty_state")
        self.assertIsNotNone(empty)
        self.assertEqual(empty.text(), EMPTY_STATE_TEXT)
        self.assertEqual(
            EMPTY_STATE_TEXT, "No jobs have been run in this session."
        )
        self.assertTrue(empty.isVisible())
        self.assertEqual(self.run_rows(page), 0)

    def test_session_only_notice_is_visible_and_exact(self) -> None:
        page = self.build_page(self.build_controller(lambda: make_snapshot()))
        notice = self.widget(page, "job_session_notice")
        self.assertIsNotNone(notice)
        self.assertEqual(notice.text(), SESSION_NOTICE_TEXT)
        self.assertEqual(
            SESSION_NOTICE_TEXT,
            "History is held in memory for this application session only; "
            "it is not persisted.",
        )
        self.assertTrue(notice.isVisible())

    def test_no_job_runs_at_page_construction_or_import(self) -> None:
        calls: list = []

        def counting() -> DiagnosticsSnapshot:
            calls.append(1)
            return make_snapshot()

        controller = self.build_controller(counting)
        self.build_page(controller)
        pump(5)
        self.assertEqual(calls, [])  # zero collector invocations
        self.assertEqual(controller.history(), ())
        self.assertFalse(controller.is_active())

    def test_production_task_card_shows_the_registered_job(self) -> None:
        controller = JobController()
        self.controllers.append(controller)
        page = self.build_page(controller)
        self.assertIn("Local Runtime Diagnostics", self.text(page, "job_task_title_0"))
        identity = self.text(page, "job_task_id_0")
        self.assertIn("workbench.runtime_diagnostics", identity)
        self.assertIn("1.0.0", identity)
        executor = self.text(page, "job_task_executor_0")
        self.assertIn("IN_PROCESS_DIAGNOSTICS", executor)
        capabilities = self.text(page, "job_task_capabilities_0")
        self.assertIn("network no", capabilities)
        self.assertIn("subprocess/shell no", capabilities)

    def test_page_has_exactly_one_run_button_and_no_progress_controls(self) -> None:
        page = self.build_page(self.build_controller(lambda: make_snapshot()))
        buttons = page.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].text(), "Run diagnostics")
        self.assertEqual(buttons[0].objectName(), "run_diagnostics_button")
        self.assertEqual(page.findChildren(QProgressBar), [])
        self.assertEqual(page.findChildren(QCheckBox), [])

    def test_no_fabricated_metrics_are_displayed(self) -> None:
        page = self.build_page(self.build_controller(lambda: make_snapshot()))
        full_text = " ".join(
            str(label.text())
            for label in page.findChildren(QLabel)
            if label.text()
        )
        for banned in (
            "queue depth",
            "success rate",
            "throughput",
            "%",
            "jobs run today",
        ):
            self.assertNotIn(banned, full_text.lower())


class RunDisplayTests(PageHarness):
    """AC-011: run identity, lifecycle, timestamps, duration, result, error."""

    def test_passed_run_renders_every_required_field(self) -> None:
        controller = self.build_controller(lambda: make_snapshot())
        page = self.build_page(controller)
        self.click_run(page)
        self.assertTrue(settle(controller))
        pump()
        self.assertFalse(self.widget(page, "job_empty_state").isVisible())  # type: ignore[union-attr]
        self.assertEqual(self.text(page, "job_run_state_0"), "PASSED")
        job_label = self.text(page, "job_run_job_0")
        self.assertIn("test.page_job", job_label)
        self.assertIn("v0.0.1", job_label)
        run_label = self.text(page, "job_run_id_0")
        self.assertTrue(run_label.startswith("Run: "))
        self.assertGreater(len(run_label), len("Run: "))
        times = self.text(page, "job_run_times_0")
        for part in ("Created:", "Started:", "Finished:"):
            self.assertIn(part, times)
        self.assertNotIn("—", times)  # all three moments present
        duration = self.text(page, "job_run_duration_0")
        self.assertTrue(duration.startswith("Duration: "))
        self.assertNotEqual(duration, "Duration: —")
        summary = self.text(page, "job_run_summary_0")
        self.assertIn("Runtime Health: HEALTHY", summary)
        self.assertIn("PASS: 5", summary)
        self.assertEqual(self.run_rows(page), 1)

    def test_rows_are_newest_first_and_replaced_not_accumulated(self) -> None:
        controller = self.build_controller(lambda: make_snapshot())
        page = self.build_page(controller)
        seen_ids = []
        for _ in range(3):
            run = controller.start_run()
            self.assertTrue(settle(controller))
            pump()
            seen_ids.append(str(run.run_id))
            self.assertEqual(self.run_rows(page), len(seen_ids))
        # Row 0 shows the newest run; the oldest is last.
        self.assertIn(seen_ids[-1], self.text(page, "job_run_id_0"))
        self.assertIn(seen_ids[0], self.text(page, "job_run_id_2"))

    def test_failed_run_shows_safe_class_name_only(self) -> None:
        def raiser() -> DiagnosticsSnapshot:
            raise RuntimeError("secret-message-must-not-render")

        controller = self.build_controller(raiser)
        page = self.build_page(controller)
        self.click_run(page)
        self.assertTrue(settle(controller))
        pump()
        self.assertEqual(self.text(page, "job_run_state_0"), "FAILED")
        self.assertEqual(
            self.text(page, "job_run_summary_0"), FAILED_SUMMARY
        )
        self.assertEqual(
            self.text(page, "job_run_error_0"), "Error: RuntimeError"
        )
        rendered = " ".join(
            str(label.text())
            for label in page.findChildren(QLabel)
            if label.text()
        )
        self.assertNotIn("secret-message-must-not-render", rendered)
        self.assertNotIn("Traceback", rendered)

    def test_blocked_second_start_is_displayed(self) -> None:
        gate = threading.Event()

        def blocking() -> DiagnosticsSnapshot:
            gate.wait(5.0)
            return make_snapshot()

        controller = self.build_controller(blocking)
        page = self.build_page(controller)
        self.click_run(page)  # run 1 starts
        # Wait until the worker confirmed (PREPARED -> RUNNING) so the
        # second click is rejected against a demonstrably active run.
        deadline = time.monotonic() + 5.0
        while (
            controller.history()[0].state is JobState.PREPARED
            and time.monotonic() < deadline
        ):
            pump(1)
            time.sleep(0.002)
        self.assertIs(controller.history()[0].state, JobState.RUNNING)
        self.click_run(page)  # rejected while active
        pump()
        self.assertEqual(self.run_rows(page), 2)
        self.assertEqual(self.text(page, "job_run_state_0"), "BLOCKED")
        self.assertEqual(
            self.text(page, "job_run_summary_0"), BLOCKED_ACTIVE_SUMMARY
        )
        self.assertEqual(self.text(page, "job_run_state_1"), "RUNNING")
        gate.set()
        self.assertTrue(settle(controller))
        pump()
        self.assertEqual(self.text(page, "job_run_state_1"), "PASSED")
        self.assertEqual(self.text(page, "job_run_state_0"), "BLOCKED")

    def test_indeterminate_run_is_displayed_truthfully(self) -> None:
        controller = self.build_controller(lambda: None)  # invalid payload
        page = self.build_page(controller)
        self.click_run(page)
        self.assertTrue(settle(controller))
        pump()
        self.assertEqual(self.text(page, "job_run_state_0"), "INDETERMINATE")
        self.assertEqual(
            self.text(page, "job_run_summary_0"), INDETERMINATE_SUMMARY
        )

    def test_job_state_and_runtime_health_are_distinct_widgets(self) -> None:
        # AC-005 at the UI level: a NOT READY runtime is still PASSED.
        not_ready = make_snapshot(
            (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL,
             CheckStatus.PASS, CheckStatus.PASS)
        )
        controller = self.build_controller(lambda: not_ready)
        page = self.build_page(controller)
        self.click_run(page)
        self.assertTrue(settle(controller))
        pump()
        state = self.widget(page, "job_run_state_0")
        summary = self.widget(page, "job_run_summary_0")
        self.assertEqual(state.text(), "PASSED")
        self.assertIn("Runtime Health: NOT READY", summary.text())  # type: ignore[union-attr]
        self.assertIn("FAIL: 1", summary.text())  # type: ignore[union-attr]
        self.assertNotEqual(state.text(), summary.text())


class WindowIntegrationTests(PageHarness):
    """AC-012 + AC-013: routing, close guard and thread-safe lifetime."""

    def test_job_center_is_second_navigation_entry_and_routes(self) -> None:
        window = WorkbenchMainWindow()
        self.addCleanup(window.deleteLater)
        sidebar = window.findChild(QListWidget, "navigation_list")
        stack = window.findChild(QStackedWidget, "page_stack")
        self.assertEqual(sidebar.count(), 10)
        self.assertEqual(sidebar.item(1).text(), "Job Center")
        self.assertEqual(stack.count(), 10)
        sidebar.setCurrentRow(1)
        pump(2)
        self.assertEqual(stack.currentIndex(), 1)
        page = stack.currentWidget()
        self.assertIsInstance(page, JobCenterPage)
        self.assertEqual(page.property("nav_id"), "job_center")

    def test_close_is_rejected_while_a_run_is_active_and_allowed_after(self) -> None:
        gate = threading.Event()

        def blocking() -> DiagnosticsSnapshot:
            gate.wait(5.0)
            return make_snapshot()

        controller = JobController(jobs=(make_job(blocking),))
        self.controllers.append(controller)
        window = WorkbenchMainWindow(job_controller=controller)
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        window.show()
        pump(2)
        page = window.page_stack.widget(1)
        button = page.findChild(QPushButton, "run_diagnostics_button")
        button.click()
        pump()
        self.assertTrue(controller.is_active())
        # Close while the worker is active: rejected with a clear message.
        window.close()
        pump()
        self.assertTrue(window.isVisible())
        status = window.statusBar().currentMessage()
        self.assertEqual(status, JOB_CLOSE_GUARD_MESSAGE)
        # A second start while active is BLOCKED, never queued.
        blocked = controller.start_run()
        self.assertIs(blocked.state, JobState.BLOCKED)
        gate.set()
        self.assertTrue(settle(controller))
        # Cleanup confirmed: closing is now accepted.
        window.close()
        pump()
        self.assertFalse(window.isVisible())

    def test_close_is_accepted_when_no_run_is_active(self) -> None:
        window = WorkbenchMainWindow()
        self.addCleanup(window.deleteLater)
        window.show()
        pump()
        self.assertFalse(window.job_controller.is_active())
        window.close()
        pump()
        self.assertFalse(window.isVisible())

    def test_worker_cleanup_lets_the_next_run_start(self) -> None:
        controller = self.build_controller(lambda: make_snapshot())
        page = self.build_page(controller)
        self.click_run(page)
        self.assertTrue(settle(controller))
        self.assertIsNone(controller._thread)
        self.assertIsNone(controller._worker)
        # The page stayed responsive: a second explicit run works.
        self.click_run(page)
        self.assertTrue(settle(controller))
        self.assertEqual(len(controller.history()), 2)

    def test_page_is_readable_at_minimum_size(self) -> None:
        window = WorkbenchMainWindow()
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        window.resize(MINIMUM_WINDOW_SIZE)
        window.show()
        pump(2)
        sidebar = window.findChild(QListWidget, "navigation_list")
        sidebar.setCurrentRow(1)
        pump(2)
        page = window.page_stack.widget(1)
        scroll = page.findChild(QScrollArea)
        self.assertIsNotNone(scroll)
        self.assertEqual(
            scroll.horizontalScrollBarPolicy(),
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
        )
        content = scroll.widget()
        self.assertLessEqual(content.width(), scroll.viewport().width() + 1)
        # The empty state and the notice remain readable (laid out).
        empty = page.findChild(QWidget, "job_empty_state")
        notice = page.findChild(QWidget, "job_session_notice")
        self.assertIsNotNone(empty)
        self.assertIsNotNone(notice)
        self.assertGreater(empty.height(), 0)
        self.assertGreater(notice.height(), 0)


if __name__ == "__main__":
    unittest.main()
