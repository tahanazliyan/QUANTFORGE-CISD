"""Job Center page — the first truthful Workbench control-plane page.

Mission WB1-M03 section 2.2: the page displays the single registered
task (Local Runtime Diagnostics, ``workbench.runtime_diagnostics``
v1.0.0), a keyboard-accessible **Run diagnostics** action, a truthful
empty state before the first run ("No jobs have been run in this
session."), the session-only history of ACTUAL run records and the
mandatory distinction between the Job lifecycle state and the Runtime
Health result of a successful run.

Nothing is fabricated: no queue depth, success rates, throughput,
durations, job counts, progress percentages or pre-populated run
history are displayed, and there is no progress bar for the short
diagnostic task. The Job Center is a control-plane page — it is not an
eighth capability domain and never mutates the seven-record capability
registry; the Dashboard's seven cards are unchanged.

History is held in memory for this application session only and is not
persisted (section 5); that limitation is visible on the page itself.
The controller is injectable so every displayed value is verifiable
with standard-library unit tests; constructing the page never starts a
job — only an explicit click does.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ...diagnostics import format_checked_at
from ...domain.job_models import JobDefinition, JobRun
from ...job_controller import JobController

#: Page-scoped styling only (mission palette: dark neutral + muted blue
#: accent). No list-item or navigation rules exist here — navigation
#: geometry is owned exclusively by ``main_window`` (CR01/CR02
#: invariant). Job lifecycle states are painted from the same explicit
#: colour contract as the M02 health/check states.
_PAGE_STYLE_SHEET = """
QScrollArea#job_center_scroll {
    border: none;
    background: transparent;
}
QScrollArea#job_center_scroll > QWidget,
QScrollArea#job_center_scroll > QWidget > QWidget {
    background: transparent;
}
QPushButton[role="job_action"] {
    background-color: #2e3d4d;
    color: #e8eaed;
    border: 1px solid #6f9ec9;
    border-radius: 4px;
    padding: 6px 14px;
}
QPushButton[role="job_action"]:hover {
    background-color: #3a4d61;
}
QPushButton[role="job_action"]:disabled {
    color: #98a0aa;
    border-color: #3a3f47;
}
QLabel[job_state="PASSED"] { color: #8fbf8f; font-weight: 600; }
QLabel[job_state="PREPARED"] { color: #6f9ec9; font-weight: 600; }
QLabel[job_state="RUNNING"] { color: #6f9ec9; font-weight: 600; }
QLabel[job_state="FAILED"] { color: #c96f6f; font-weight: 600; }
QLabel[job_state="BLOCKED"] { color: #c9973f; font-weight: 600; }
QLabel[job_state="INDETERMINATE"] { color: #c96f6f; font-weight: 600; }
QLabel[run_role="id"] { color: #8f98a3; }
QLabel[run_role="meta"] { color: #aab2bd; }
QLabel[run_role="detail"] { color: #aab2bd; }
QLabel[run_role="error"] { color: #c96f6f; }
QLabel#job_empty_state { color: #aab2bd; }
QLabel#job_session_notice { color: #98a0aa; }
"""

#: Truthful empty state (section 2.2 — exact mandated text).
EMPTY_STATE_TEXT = "No jobs have been run in this session."

#: The session-only limitation, visible in the UI (sections 2.2 and 5).
SESSION_NOTICE_TEXT = (
    "History is held in memory for this application session only; it "
    "is not persisted."
)


def _format_moment(moment) -> str:
    """Operator-visible timestamp rendering; None becomes an em dash."""
    if moment is None:
        return "—"
    return format_checked_at(moment)


def _format_duration(duration_seconds: float | None) -> str:
    if duration_seconds is None:
        return "Duration: —"
    return f"Duration: {duration_seconds:.3f} s"


class JobCenterPage(QWidget):
    """The Job Center: one registered task, explicit runs, real history."""

    def __init__(
        self,
        parent: QWidget | None = None,
        controller: JobController | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("job_center_page")
        self.setProperty("nav_id", "job_center")
        self.setStyleSheet(_PAGE_STYLE_SHEET)

        #: Injectable controller (test seam). Construction NEVER starts
        #: a job — only an explicit click does (section 4).
        self._controller = controller if controller is not None else JobController(self)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # A scrollable content area keeps the page readable at the
        # 1024x640 minimum (section 2.3 pattern from M02); horizontal
        # scrolling is off.
        scroll = QScrollArea(self)
        scroll.setObjectName("job_center_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget()
        content.setObjectName("job_center_scroll_content")
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel("Job Center")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        intro = QLabel(
            "The Job Center is a Workbench control-plane page for real, "
            "bounded, in-process tasks. It is not a capability domain: "
            "the seven capability statuses are unchanged, and nothing on "
            "this page is live external data."
        )
        intro.setObjectName("status_note")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        for index, definition in enumerate(self._controller.registered_jobs()):
            layout.addWidget(self._build_task_card(definition, index))

        self._empty_state = QLabel(EMPTY_STATE_TEXT)
        self._empty_state.setObjectName("job_empty_state")
        self._empty_state.setWordWrap(True)
        layout.addWidget(self._empty_state)

        notice = QLabel(SESSION_NOTICE_TEXT)
        notice.setObjectName("job_session_notice")
        notice.setWordWrap(True)
        layout.addWidget(notice)

        self._history_container = QWidget()
        self._history_container.setObjectName("job_history_list")
        self._history_layout = QVBoxLayout(self._history_container)
        self._history_layout.setContentsMargins(0, 0, 0, 0)
        self._history_layout.setSpacing(10)
        layout.addWidget(self._history_container)

        layout.addStretch(1)

        self._controller.history_changed.connect(self._render_history)
        self._render_history()

    # ------------------------------------------------------------------
    # Task card
    # ------------------------------------------------------------------

    def _build_task_card(self, definition: JobDefinition, index: int) -> QFrame:
        card = QFrame(self)
        card.setObjectName(f"job_task_card_{index}")
        card.setProperty("card", "true")
        column = QVBoxLayout(card)
        column.setContentsMargins(16, 14, 16, 14)
        column.setSpacing(6)

        title = QLabel(definition.title)
        title.setObjectName(f"job_task_title_{index}")
        column.addWidget(title)

        identity = QLabel(
            f"Job ID: {definition.job_id}  ·  Version: {definition.version}"
        )
        identity.setObjectName(f"job_task_id_{index}")
        identity.setProperty("run_role", "meta")
        identity.setWordWrap(True)
        column.addWidget(identity)

        executor = QLabel(
            f"Executor: {definition.executor_kind.value} "
            "(in-process, bounded, single worker thread)  ·  Output: "
            f"{definition.output_type_name}  ·  Parameters: none"
        )
        executor.setObjectName(f"job_task_executor_{index}")
        executor.setProperty("run_role", "detail")
        executor.setWordWrap(True)
        column.addWidget(executor)

        capabilities = QLabel(
            "Capabilities: network no · MT5/broker no · filesystem-write "
            "no · subprocess/shell no"
            if not (
                definition.network_capability
                or definition.mt5_broker_capability
                or definition.filesystem_write_capability
                or definition.subprocess_shell_capability
            )
            else "Capabilities: this definition declares extended "
            "capabilities — inspect the registry before running."
        )
        capabilities.setObjectName(f"job_task_capabilities_{index}")
        capabilities.setProperty("run_role", "detail")
        capabilities.setWordWrap(True)
        column.addWidget(capabilities)

        button = QPushButton("Run diagnostics")
        button.setObjectName(
            "run_diagnostics_button" if index == 0
            else f"run_diagnostics_button_{index}"
        )
        button.setProperty("role", "job_action")
        button.setToolTip(
            "Explicitly run the registered in-process diagnostics task "
            "once. At most one run is active; a second start while a run "
            "is active is rejected as BLOCKED. Nothing is persisted."
        )
        button.clicked.connect(self._make_run_handler(definition.job_id))
        button_row = QHBoxLayout()
        button_row.setContentsMargins(0, 4, 0, 0)
        button_row.addWidget(button, 0)
        button_row.addStretch(1)
        column.addLayout(button_row)
        return card

    def _make_run_handler(self, job_id: str):
        def handler(_checked: bool = False) -> None:
            # GUI thread only; the controller enforces single-active-run.
            self._controller.start_run(job_id=job_id)

        return handler

    # ------------------------------------------------------------------
    # History rendering (derived from immutable records only)
    # ------------------------------------------------------------------

    @staticmethod
    def _set_state_style(label: QLabel, property_name: str, state: str) -> None:
        label.setProperty(property_name, state)
        label.style().unpolish(label)
        label.style().polish(label)

    def _clear_rows(self) -> None:
        while self._history_layout.count():
            item = self._history_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    def _render_history(self) -> None:
        """Rebuild every row from the controller's records — newest first.

        Rows are replaced, never accumulated, and every visible value
        comes from an actual immutable run record (sections 2.2 and 3).
        """
        self._clear_rows()
        history = self._controller.history()
        self._empty_state.setVisible(not history)
        for index, run in enumerate(reversed(history)):
            self._history_layout.addWidget(self._build_run_row(run, index))

    def _build_run_row(self, run: JobRun, index: int) -> QFrame:
        row = QFrame()
        row.setObjectName(f"job_run_row_{index}")
        row.setProperty("card", "true")
        column = QVBoxLayout(row)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(4)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(10)
        state = QLabel(run.state.value)
        state.setObjectName(f"job_run_state_{index}")
        state.setProperty("role", "status")
        self._set_state_style(state, "job_state", run.state.value)
        header.addWidget(state)
        job = QLabel(f"{run.job_id} v{run.job_version}")
        job.setObjectName(f"job_run_job_{index}")
        job.setProperty("run_role", "meta")
        job.setWordWrap(True)
        header.addWidget(job, 1)
        run_id = QLabel(f"Run: {run.run_id}")
        run_id.setObjectName(f"job_run_id_{index}")
        run_id.setProperty("run_role", "id")
        header.addWidget(run_id)
        column.addLayout(header)

        times = QLabel(
            f"Created: {_format_moment(run.created_at)}  ·  "
            f"Started: {_format_moment(run.started_at)}  ·  "
            f"Finished: {_format_moment(run.finished_at)}"
        )
        times.setObjectName(f"job_run_times_{index}")
        times.setProperty("run_role", "meta")
        times.setWordWrap(True)
        column.addWidget(times)

        duration = QLabel(_format_duration(run.duration_seconds))
        duration.setObjectName(f"job_run_duration_{index}")
        duration.setProperty("run_role", "meta")
        column.addWidget(duration)

        summary = QLabel(run.summary)
        summary.setObjectName(f"job_run_summary_{index}")
        summary.setProperty("run_role", "detail")
        summary.setWordWrap(True)
        column.addWidget(summary)

        if run.error_detail:
            # Safe error detail: the exception CLASS NAME only — never a
            # message, traceback, hostname, username or path (3.2).
            error = QLabel(f"Error: {run.error_detail}")
            error.setObjectName(f"job_run_error_{index}")
            error.setProperty("run_role", "error")
            error.setWordWrap(True)
            column.addWidget(error)
        return row
