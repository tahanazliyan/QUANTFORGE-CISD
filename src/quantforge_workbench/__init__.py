"""QUANTFORGE Workbench - desktop application package.

Stage 1 / Mission 01 (WB1-M01) foundation shell.

This package contains the application shell, the typed capability registry
and the Qt Widgets UI. Importing any module of this package must not create
GUI objects, open windows or start processes; all such work happens behind
explicit factory functions invoked from the command-line entry point
(``python -m quantforge_workbench``).

Normal startup requires no network, cloud service, telemetry or login.
"""

from __future__ import annotations

__all__ = [
    "APP_ID",
    "APP_NAME",
    "APP_VERSION",
    "STAGE_LABEL",
    "STAGE_STATUS",
    "__version__",
]

#: Stable application identifier.
APP_ID: str = "quantforge-workbench"

#: Operator-visible product and window title (Mission WB1-M01 section 2.1).
APP_NAME: str = "QUANTFORGE Workbench"

#: Development version string delivered by Mission WB1-M01.
APP_VERSION: str = "0.1.0.dev0"

#: Stage label shown on the Dashboard (Mission WB1-M01 section 2.3).
STAGE_LABEL: str = "Stage 1 — Foundation Shell"

#: Status of Stage 1 shown on the Dashboard (Mission WB1-M01 section 2.3).
STAGE_STATUS: str = "IN PROGRESS"

__version__: str = APP_VERSION
