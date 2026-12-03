"""System Status page — runtime facts plus bounded local diagnostics.

Mission WB1-M02 section 2.2 extends the WB1-M01 read-only facts panel
with a structured **Runtime Diagnostics** section: every check with its
stable identifier, human-readable label, explicit ``PASS``/``FAIL``/
``UNKNOWN`` state, evidence-based detail, the overall state
(``HEALTHY``/``DEGRADED``/``NOT READY``), the actual local
``checked_at`` timestamp and a working ``Refresh status`` action.

Missing or unknown evidence never appears as ``PASS``; an exception in
one diagnostic never crashes the page (the collector converts it to an
explicit ``UNKNOWN``, and a collector-level failure becomes an explicit
UNAVAILABLE state). The diagnostics collector is injectable so the
displayed values are verifiable with standard-library unit tests.

The preserved M01 facts remain exactly as before: Workbench version,
Python version, PySide6 version, Qt runtime version, operating system
name and architecture — nothing else. No serial numbers, account names,
machine identifiers or environment secrets are collected, no network
check is performed and the machine is not modified.
"""

from __future__ import annotations

import platform
from importlib import metadata as importlib_metadata

from PySide6.QtCore import Qt, qVersion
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

from ... import APP_VERSION
from ...diagnostics import (
    DiagnosticsSnapshot,
    collect_diagnostics,
    format_checked_at,
    overall_health,
)

#: The fact rows shown on the page, in display order (unchanged from M01).
SYSTEM_STATUS_FACT_NAMES: tuple[str, ...] = (
    "Workbench version",
    "Python version",
    "PySide6 version",
    "Qt runtime version",
    "Operating system",
    "Architecture",
)

#: Page-scoped styling only (mission palette: dark neutral + muted blue
#: accent). No list-item rules exist here — navigation geometry is owned
#: exclusively by ``main_window`` (CR01/CR02 invariant).
_PAGE_STYLE_SHEET = """
QScrollArea#system_status_scroll {
    border: none;
    background: transparent;
}
QScrollArea#system_status_scroll > QWidget,
QScrollArea#system_status_scroll > QWidget > QWidget {
    background: transparent;
}
QPushButton#system_status_refresh_button {
    background-color: #2e3d4d;
    color: #e8eaed;
    border: 1px solid #6f9ec9;
    border-radius: 4px;
    padding: 6px 14px;
}
QPushButton#system_status_refresh_button:hover {
    background-color: #3a4d61;
}
QPushButton#system_status_refresh_button:disabled {
    color: #98a0aa;
    border-color: #3a3f47;
}
QLabel[health_state="HEALTHY"] { color: #8fbf8f; font-weight: 600; }
QLabel[health_state="DEGRADED"] { color: #c9973f; font-weight: 600; }
QLabel[health_state="NOT READY"] { color: #c96f6f; font-weight: 600; }
QLabel[health_state="UNAVAILABLE"] { color: #c96f6f; font-weight: 600; }
QLabel[check_state="PASS"] { color: #8fbf8f; font-weight: 600; }
QLabel[check_state="FAIL"] { color: #c96f6f; font-weight: 600; }
QLabel[check_state="UNKNOWN"] { color: #c9973f; font-weight: 600; }
QLabel[diag_role="id"] { color: #8f98a3; }
QLabel[diag_role="detail"] { color: #aab2bd; }
QLabel#diagnostics_error { color: #c96f6f; }
"""


def _pyside6_version() -> str:
    """Installed PySide6 distribution version, or an honest fallback."""
    try:
        return importlib_metadata.version("PySide6")
    except importlib_metadata.PackageNotFoundError:
        return "unavailable (package metadata not found)"


def collect_runtime_facts() -> tuple[tuple[str, str], ...]:
    """Read-only local runtime facts for the System Status page.

    The values come exclusively from :mod:`platform`, the installed-package
    metadata and the Qt runtime itself. Nothing here reads machine
    identifiers, user/account data or the network.
    """
    return (
        ("Workbench version", APP_VERSION),
        ("Python version", platform.python_version()),
        ("PySide6 version", _pyside6_version()),
        ("Qt runtime version", qVersion()),
        ("Operating system", platform.system()),
        ("Architecture", platform.machine()),
    )


class SystemStatusPage(QWidget):
    """Read-only runtime facts and bounded diagnostics; no identifiers."""

    def __init__(
        self,
        parent: QWidget | None = None,
        collector=collect_diagnostics,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("system_status_page")
        self.setProperty("nav_id", "system_status")
        self.setStyleSheet(_PAGE_STYLE_SHEET)

        #: Injectable, read-only diagnostics collector (WB1-M02 section 3).
        self._collector = collector
        self._snapshot: DiagnosticsSnapshot | None = None
        self._collector_error: str | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # A scrollable content area keeps the page readable at the 1024x640
        # minimum (WB1-M02 section 2.3); horizontal scrolling is off.
        scroll = QScrollArea(self)
        scroll.setObjectName("system_status_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget()
        content.setObjectName("system_status_scroll_content")
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel("System Status")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        layout.addWidget(self._build_facts_panel())
        layout.addWidget(self._build_diagnostics_card())
        layout.addWidget(self._build_note())
        layout.addStretch(1)

        # Initial state: one real, bounded collection at construction.
        self.refresh()

    # ------------------------------------------------------------------
    # Refresh (WB1-M02 sections 2.2 and 3.4)
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        """Rerun the bounded diagnostics and replace the in-memory snapshot.

        Synchronous and side-effect free apart from this replacement: no
        history, no persistence, no background work.
        """
        try:
            self._snapshot = self._collector()
            self._collector_error = None
        except Exception as exc:  # noqa: BLE001 — contract: never crash the page
            self._snapshot = None
            self._collector_error = (
                f"diagnostics could not run ({type(exc).__name__})"
            )
        self._render_diagnostics()

    # ------------------------------------------------------------------
    # Widget construction
    # ------------------------------------------------------------------

    @staticmethod
    def _build_facts_panel() -> QFrame:
        panel = QFrame()
        panel.setObjectName("status_panel")
        panel.setProperty("card", "true")
        grid = QGridLayout(panel)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setSpacing(8)
        for row, (name, value) in enumerate(collect_runtime_facts()):
            name_label = QLabel(name)
            name_label.setObjectName("status_fact_name")
            value_label = QLabel(value)
            value_label.setObjectName(f"status_value_{row}")
            grid.addWidget(name_label, row, 0)
            grid.addWidget(value_label, row, 1)
        grid.setColumnStretch(1, 1)
        return panel

    def _build_diagnostics_card(self) -> QFrame:
        """Runtime Diagnostics card (contract section 2.2)."""
        card = QFrame(self)
        card.setObjectName("diagnostics_card")
        card.setProperty("card", "true")
        column = QVBoxLayout(card)
        column.setContentsMargins(16, 14, 16, 14)
        column.setSpacing(8)

        title = QLabel("Runtime Diagnostics")
        title.setObjectName("diagnostics_title")
        column.addWidget(title)

        summary_row = QHBoxLayout()
        summary_row.setContentsMargins(0, 0, 0, 0)
        summary_row.setSpacing(12)
        self._diagnostics_overall = QLabel("")
        self._diagnostics_overall.setObjectName("diagnostics_overall")
        self._diagnostics_overall.setWordWrap(True)
        summary_row.addWidget(self._diagnostics_overall, 1)
        self._diagnostics_checked_at = QLabel("")
        self._diagnostics_checked_at.setObjectName("diagnostics_checked_at")
        self._diagnostics_checked_at.setWordWrap(True)
        summary_row.addWidget(self._diagnostics_checked_at, 1)
        refresh = QPushButton("Refresh status")
        refresh.setObjectName("system_status_refresh_button")
        refresh.setToolTip(
            "Rerun the bounded local diagnostics and update this section. "
            "Nothing is written and nothing runs in the background."
        )
        refresh.clicked.connect(self.refresh)
        summary_row.addWidget(refresh, 0, Qt.AlignmentFlag.AlignTop)
        column.addLayout(summary_row)

        self._diagnostics_rows = QWidget()
        self._diagnostics_rows.setObjectName("diagnostics_rows")
        self._diagnostics_rows_layout = QVBoxLayout(self._diagnostics_rows)
        self._diagnostics_rows_layout.setContentsMargins(0, 2, 0, 2)
        self._diagnostics_rows_layout.setSpacing(8)
        column.addWidget(self._diagnostics_rows)

        self._diagnostics_error = QLabel("")
        self._diagnostics_error.setObjectName("diagnostics_error")
        self._diagnostics_error.setWordWrap(True)
        self._diagnostics_error.setVisible(False)
        column.addWidget(self._diagnostics_error)
        return card

    @staticmethod
    def _build_note() -> QLabel:
        note = QLabel(
            "Read-only local runtime facts and bounded diagnostics. This "
            "build performs no network checks, starts no background work, "
            "reports no machine identifiers and changes nothing on this "
            "machine. Runtime health describes the local runtime only — it "
            "is not product capability readiness, trading readiness or "
            "release approval."
        )
        note.setObjectName("status_note")
        note.setWordWrap(True)
        return note

    # ------------------------------------------------------------------
    # Rendering (derived values only — nothing is hardcoded)
    # ------------------------------------------------------------------

    @staticmethod
    def _set_state_style(label: QLabel, property_name: str, state: str) -> None:
        label.setProperty(property_name, state)
        label.style().unpolish(label)
        label.style().polish(label)

    def _clear_rows(self) -> None:
        while self._diagnostics_rows_layout.count():
            item = self._diagnostics_rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    def _render_diagnostics(self) -> None:
        """Rebuild the diagnostics rows from the current snapshot only."""
        self._clear_rows()

        if self._snapshot is None:
            self._set_state_style(
                self._diagnostics_overall, "health_state", "UNAVAILABLE"
            )
            self._diagnostics_overall.setText("Overall state: UNAVAILABLE")
            self._diagnostics_checked_at.setText(
                "Last local check: unavailable"
            )
            self._diagnostics_error.setText(
                self._collector_error or "diagnostics could not run"
            )
            self._diagnostics_error.setVisible(True)
            return

        self._diagnostics_error.setVisible(False)
        health = overall_health(self._snapshot)
        self._set_state_style(self._diagnostics_overall, "health_state", health.display)
        self._diagnostics_overall.setText(f"Overall state: {health.display}")
        self._diagnostics_checked_at.setText(
            f"Last local check: {format_checked_at(self._snapshot.checked_at)}"
        )

        for index, check in enumerate(self._snapshot.checks):
            block = QWidget()
            block.setObjectName(f"diagnostics_check_{index}")
            column = QVBoxLayout(block)
            column.setContentsMargins(0, 0, 0, 0)
            column.setSpacing(2)

            header = QHBoxLayout()
            header.setContentsMargins(0, 0, 0, 0)
            header.setSpacing(8)
            state = QLabel(check.status.value)
            state.setObjectName(f"diagnostics_state_{index}")
            state.setProperty("role", "status")
            self._set_state_style(state, "check_state", check.status.value)
            header.addWidget(state)
            check_id = QLabel(check.check_id)
            check_id.setObjectName(f"diagnostics_id_{index}")
            check_id.setProperty("diag_role", "id")
            header.addWidget(check_id)
            label_text = QLabel(check.label)
            label_text.setObjectName(f"diagnostics_label_{index}")
            label_text.setWordWrap(True)
            header.addWidget(label_text, 1)
            column.addLayout(header)

            detail = QLabel(check.detail)
            detail.setObjectName(f"diagnostics_detail_{index}")
            detail.setProperty("diag_role", "detail")
            detail.setWordWrap(True)
            column.addWidget(detail)

            self._diagnostics_rows_layout.addWidget(block)
