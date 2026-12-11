"""Dashboard page — runtime health summary and capability status.

Mission WB1-M02 section 2.1 upgrades the WB1-M01 first slice: the
Dashboard now shows a truthful **Workbench Runtime Health** summary
derived only from the bounded diagnostics snapshot (overall state,
derived PASS/UNKNOWN/FAIL counts, the actual local last-check
timestamp), a working ``Refresh status`` action that reruns the
diagnostics and replaces the in-memory snapshot, and a clear note that
runtime health is not product capability readiness.

Preserved from M01: the Workbench identity and version, the Stage 1
status card, the seven capability cards sourced from the immutable
registry (all visibly ``NOT IMPLEMENTED``) and the development-build
notice. A healthy runtime never implies that product capabilities,
persistence, repository operations, jobs, MT5 or trading are
implemented; the expected ``NOT IMPLEMENTED`` baseline stays visibly
separate from runtime health.

The diagnostics collector is injectable (``collector`` parameter,
default :func:`~quantforge_workbench.diagnostics.collect_diagnostics`)
so the displayed values are verifiable with standard-library unit tests
against a fake snapshot. Collection stays synchronous, bounded and
read-only; no threads, jobs, persistence or progress indicators exist
on this page.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ... import APP_NAME, APP_VERSION, STAGE_LABEL, STAGE_STATUS
from ...diagnostics import (
    DiagnosticsSnapshot,
    HEALTH_COUNT_ORDER,
    collect_diagnostics,
    count_by_status,
    format_checked_at,
    overall_health,
)
from ...domain.capability_registry import CAPABILITIES, Capability

#: Page-scoped styling only (mission palette: dark neutral + muted blue
#: accent). No list-item rules exist here — navigation geometry is owned
#: exclusively by ``main_window`` (CR01/CR02 invariant).
_PAGE_STYLE_SHEET = """
QScrollArea#dashboard_scroll {
    border: none;
    background: transparent;
}
QScrollArea#dashboard_scroll > QWidget,
QScrollArea#dashboard_scroll > QWidget > QWidget {
    background: transparent;
}
QPushButton#dashboard_refresh_button {
    background-color: #2e3d4d;
    color: #e8eaed;
    border: 1px solid #6f9ec9;
    border-radius: 4px;
    padding: 6px 14px;
}
QPushButton#dashboard_refresh_button:hover {
    background-color: #3a4d61;
}
QPushButton#dashboard_refresh_button:disabled {
    color: #98a0aa;
    border-color: #3a3f47;
}
QLabel[health_state="HEALTHY"] { color: #8fbf8f; font-weight: 600; }
QLabel[health_state="DEGRADED"] { color: #c9973f; font-weight: 600; }
QLabel[health_state="NOT READY"] { color: #c96f6f; font-weight: 600; }
QLabel[health_state="UNAVAILABLE"] { color: #c96f6f; font-weight: 600; }
QLabel#runtime_health_disclaimer { color: #98a0aa; }
QLabel#runtime_health_error { color: #c96f6f; }
"""


class DashboardPage(QWidget):
    """Identity, runtime health, stage status, capability cards, notice."""

    def __init__(
        self,
        parent: QWidget | None = None,
        collector=collect_diagnostics,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("dashboard_page")
        self.setProperty("nav_id", "dashboard")
        self.setStyleSheet(_PAGE_STYLE_SHEET)

        #: Injectable, read-only diagnostics collector (WB1-M02 section 3).
        self._collector = collector
        self._snapshot: DiagnosticsSnapshot | None = None
        self._collector_error: str | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # A scrollable content area keeps both pages readable at the
        # 1024x640 minimum (WB1-M02 section 2.3); horizontal scrolling is
        # off and all text wraps.
        scroll = QScrollArea(self)
        scroll.setObjectName("dashboard_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget()
        content.setObjectName("dashboard_scroll_content")
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel("Dashboard")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        identity = QLabel(f"{APP_NAME}  |  version {APP_VERSION}  |  {STAGE_LABEL}: {STAGE_STATUS}")
        identity.setObjectName("dashboard_identity")
        identity.setWordWrap(True)
        layout.addWidget(identity)

        layout.addWidget(self._build_health_card())

        disclaimer = QLabel(
            "Runtime health describes this local Workbench runtime only. It "
            "is not product capability readiness, trading readiness, broker "
            "connectivity or release approval."
        )
        disclaimer.setObjectName("runtime_health_disclaimer")
        disclaimer.setWordWrap(True)
        layout.addWidget(disclaimer)

        layout.addWidget(self._build_stage_card())
        layout.addWidget(self._build_capability_grid())
        layout.addWidget(self._build_notice())
        layout.addStretch(1)

        # Initial state: one real, bounded collection at construction.
        self.refresh()

    # ------------------------------------------------------------------
    # Refresh (WB1-M02 sections 2.1 and 3.4)
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        """Rerun the bounded diagnostics and replace the in-memory snapshot.

        Synchronous and side-effect free apart from this replacement: no
        history, no persistence, no background work. An exception from the
        collector becomes an explicit UNAVAILABLE state — never a PASS and
        never a crash.
        """
        try:
            self._snapshot = self._collector()
            self._collector_error = None
        except Exception as exc:  # noqa: BLE001 — contract: never crash the page
            self._snapshot = None
            self._collector_error = (
                f"diagnostics could not run ({type(exc).__name__})"
            )
        self._render()

    # ------------------------------------------------------------------
    # Widget construction
    # ------------------------------------------------------------------

    def _build_health_card(self) -> QFrame:
        """Workbench Runtime Health summary card (contract section 2.1)."""
        card = QFrame(self)
        card.setObjectName("runtime_health_card")
        card.setProperty("card", "true")
        column = QVBoxLayout(card)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(6)

        title = QLabel("Workbench Runtime Health")
        title.setObjectName("runtime_health_title")
        column.addWidget(title)

        self._health_overall = QLabel("")
        self._health_overall.setObjectName("runtime_health_overall")
        self._health_overall.setProperty("role", "status")
        self._health_overall.setWordWrap(True)
        column.addWidget(self._health_overall)

        self._health_counts = QLabel("")
        self._health_counts.setObjectName("runtime_health_counts")
        self._health_counts.setWordWrap(True)
        column.addWidget(self._health_counts)

        self._health_checked_at = QLabel("")
        self._health_checked_at.setObjectName("runtime_health_checked_at")
        self._health_checked_at.setWordWrap(True)
        column.addWidget(self._health_checked_at)

        self._health_error = QLabel("")
        self._health_error.setObjectName("runtime_health_error")
        self._health_error.setWordWrap(True)
        self._health_error.setVisible(False)
        column.addWidget(self._health_error)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 2, 0, 0)
        refresh = QPushButton("Refresh status")
        refresh.setObjectName("dashboard_refresh_button")
        refresh.setToolTip(
            "Rerun the bounded local diagnostics and update this summary. "
            "Nothing is written and nothing runs in the background."
        )
        refresh.clicked.connect(self.refresh)
        actions.addWidget(refresh)
        actions.addStretch(1)
        column.addLayout(actions)
        return card

    def _build_stage_card(self) -> QFrame:
        """Stage 1 card: label plus its truthful status (unchanged from M01)."""
        card = QFrame(self)
        card.setObjectName("stage_card")
        card.setProperty("card", "true")
        row = QVBoxLayout(card)
        row.setContentsMargins(16, 12, 16, 12)
        row.setSpacing(4)

        title = QLabel(STAGE_LABEL)
        title.setObjectName("stage_card_title")
        status = QLabel(STAGE_STATUS)
        status.setObjectName("stage_status_label")
        status.setProperty("role", "status")

        row.addWidget(title)
        row.addWidget(status)
        return card

    def _build_capability_grid(self) -> QWidget:
        """One status card per capability domain, sourced from the registry."""
        container = QWidget(self)
        grid = QGridLayout(container)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)
        columns = 2
        for index, capability in enumerate(CAPABILITIES):
            row, column = divmod(index, columns)
            grid.addWidget(self._build_capability_card(capability), row, column)
        for column in range(columns):
            grid.setColumnStretch(column, 1)
        return container

    @staticmethod
    def _build_capability_card(capability: Capability) -> QFrame:
        card = QFrame()
        card.setObjectName(f"capability_card_{capability.capability_id}")
        card.setProperty("card", "true")
        row = QVBoxLayout(card)
        row.setContentsMargins(14, 10, 14, 10)
        row.setSpacing(4)

        title = QLabel(capability.title)
        title.setObjectName("capability_card_title")
        title.setWordWrap(True)

        status = QLabel(capability.status.display)
        status.setObjectName(f"capability_status_{capability.capability_id}")
        status.setProperty("role", "status")

        row.addWidget(title)
        row.addWidget(status)
        return card

    @staticmethod
    def _build_notice() -> QLabel:
        notice = QLabel(
            "Local development build. Capability statuses change only when "
            "implementation evidence exists; nothing on this page is live "
            "data, and no capability is connected to any service."
        )
        notice.setObjectName("dev_build_notice")
        notice.setWordWrap(True)
        return notice

    # ------------------------------------------------------------------
    # Rendering (derived values only — nothing is hardcoded)
    # ------------------------------------------------------------------

    def _set_health_state(self, label: QLabel, state: str) -> None:
        label.setProperty("health_state", state)
        label.style().unpolish(label)
        label.style().polish(label)

    def _render(self) -> None:
        """Reflect the current in-memory snapshot (or its absence)."""
        if self._snapshot is None:
            self._set_health_state(self._health_overall, "UNAVAILABLE")
            self._health_overall.setText("Overall state: UNAVAILABLE")
            self._health_counts.setText("no checks completed")
            self._health_checked_at.setText("Last local check: unavailable")
            self._health_error.setText(
                self._collector_error or "diagnostics could not run"
            )
            self._health_error.setVisible(True)
            return

        self._health_error.setVisible(False)
        health = overall_health(self._snapshot)
        self._set_health_state(self._health_overall, health.display)
        self._health_overall.setText(f"Overall state: {health.display}")

        counts = count_by_status(self._snapshot.checks)
        self._health_counts.setText(
            ", ".join(f"{status.name}: {counts[status]}" for status in HEALTH_COUNT_ORDER)
        )
        self._health_checked_at.setText(
            f"Last local check: {format_checked_at(self._snapshot.checked_at)}"
        )
