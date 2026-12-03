"""Dashboard page — first-slice behavior (Mission WB1-M01 section 2.3).

The Dashboard shows the Workbench identity and version, the Stage 1 status,
one status card per capability domain (all derived from the capability
registry) and the development-build notice. It intentionally contains no
performance metrics, charts, live data or interactive controls: this is the
foundation slice, not the full Dashboard planned for WB1-M02.
"""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from ... import APP_NAME, APP_VERSION, STAGE_LABEL, STAGE_STATUS
from ...domain.capability_registry import CAPABILITIES, Capability


class DashboardPage(QWidget):
    """Identity, stage status, capability status cards and build notice."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("dashboard_page")
        self.setProperty("nav_id", "dashboard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel("Dashboard")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        identity = QLabel(f"{APP_NAME}  |  version {APP_VERSION}  |  {STAGE_LABEL}: {STAGE_STATUS}")
        identity.setObjectName("dashboard_identity")
        identity.setWordWrap(True)
        layout.addWidget(identity)

        layout.addWidget(self._build_stage_card())
        layout.addWidget(self._build_capability_grid())
        layout.addWidget(self._build_notice())
        layout.addStretch(1)

    def _build_stage_card(self) -> QFrame:
        """Stage 1 card: label plus its truthful status."""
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
