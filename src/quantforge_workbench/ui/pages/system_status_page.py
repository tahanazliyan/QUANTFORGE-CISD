"""System Status page — minimum first slice (Mission WB1-M01 section 2.4).

Displays only locally available, read-only runtime facts: Workbench
version, Python version, PySide6 version, Qt runtime version, operating
system name and architecture. No serial numbers, account names, machine
identifiers or environment secrets are collected, and no network check is
performed; the machine is not modified. Extended readiness and health
checks belong to WB1-M02.
"""

from __future__ import annotations

import platform
from importlib import metadata as importlib_metadata

from PySide6.QtCore import qVersion
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from ... import APP_VERSION

#: The fact rows shown on the page, in display order.
SYSTEM_STATUS_FACT_NAMES: tuple[str, ...] = (
    "Workbench version",
    "Python version",
    "PySide6 version",
    "Qt runtime version",
    "Operating system",
    "Architecture",
)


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
    """Read-only runtime facts; no identifiers, no network activity."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("system_status_page")
        self.setProperty("nav_id", "system_status")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        heading = QLabel("System Status")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        layout.addWidget(self._build_facts_panel())
        layout.addWidget(self._build_note())
        layout.addStretch(1)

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

    @staticmethod
    def _build_note() -> QLabel:
        note = QLabel(
            "Read-only local runtime facts. This build performs no network "
            "checks, reports no machine identifiers and changes nothing on "
            "this machine. Extended readiness and health checks are planned "
            "for WB1-M02."
        )
        note.setObjectName("status_note")
        note.setWordWrap(True)
        return note
