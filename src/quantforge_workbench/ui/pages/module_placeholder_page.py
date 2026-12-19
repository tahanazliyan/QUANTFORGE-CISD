"""Capability placeholder page (Mission WB1-M01 sections 2.2 and 5).

Every unimplemented capability domain opens this page. It states the domain
title, an explicit ``NOT IMPLEMENTED`` status, a short summary of the
planned scope and an honest reason why nothing is operational yet. The page
intentionally contains no buttons, toggles or any other control, so it can
never imply functionality that does not exist or a service that is not
connected.
"""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from ...domain.capability_registry import Capability


class ModulePlaceholderPage(QWidget):
    """Honest "not implemented" page for one capability domain."""

    def __init__(self, capability: Capability, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("module_placeholder_page")
        self.setProperty("nav_id", capability.capability_id)
        #: The immutable registry record this page renders.
        self.capability = capability

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel(capability.title)
        heading.setObjectName("page_heading")
        heading.setWordWrap(True)
        layout.addWidget(heading)

        status = QLabel(capability.status.display)
        status.setObjectName("capability_status_label")
        status.setProperty("role", "status")
        layout.addWidget(status)

        layout.addWidget(self._build_explanation_panel())
        layout.addStretch(1)

    def _build_explanation_panel(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName("placeholder_panel")
        panel.setProperty("card", "true")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 14, 16, 14)
        panel_layout.setSpacing(10)

        summary_title = QLabel("Planned scope")
        summary_title.setObjectName("section_label")
        summary = QLabel(self.capability.summary)
        summary.setObjectName("placeholder_summary")
        summary.setWordWrap(True)

        reason_title = QLabel("Why nothing works yet")
        reason_title.setObjectName("section_label")
        reason = QLabel(self.capability.not_implemented_reason)
        reason.setObjectName("placeholder_reason")
        reason.setWordWrap(True)

        panel_layout.addWidget(summary_title)
        panel_layout.addWidget(summary)
        panel_layout.addWidget(reason_title)
        panel_layout.addWidget(reason)
        return panel
