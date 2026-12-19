"""Application assembly for the QUANTFORGE Workbench.

This module wires the Qt application object to the main window. It exposes
factory functions only: importing this module never creates a GUI object,
opens a window or starts an event loop. All such work happens when
:func:`run` is called from the command-line entry point.

Normal startup requires no network access, cloud service, telemetry,
account login or QUANTFORGE server (Mission WB1-M01 section 3).
"""

from __future__ import annotations

import sys
from typing import Sequence

from PySide6.QtWidgets import QApplication, QWidget

from . import APP_NAME
from .ui.main_window import WorkbenchMainWindow

__all__ = [
    "APP_NAME",
    "WorkbenchMainWindow",
    "create_application",
    "create_main_window",
    "run",
    "main",
]


def create_application(argv: Sequence[str] | None = None) -> QApplication:
    """Create the single :class:`QApplication`, or return the existing one."""
    existing = QApplication.instance()
    if existing is not None:
        return existing
    return QApplication(list(argv) if argv is not None else [APP_NAME])


def create_main_window(parent: QWidget | None = None) -> WorkbenchMainWindow:
    """Construct the Workbench main window. The window is not shown here."""
    return WorkbenchMainWindow(parent)


def run(argv: Sequence[str] | None = None) -> int:
    """Create the application, show the main window and run the event loop.

    Returns the event-loop exit code. This is the only function that starts
    the GUI; it is invoked exclusively from ``main()`` / ``__main__``.
    """
    application = create_application(argv)
    window = create_main_window()
    window.show()
    return application.exec()


def main() -> int:
    """Console entry point used by ``python -m quantforge_workbench``."""
    return run(sys.argv)
