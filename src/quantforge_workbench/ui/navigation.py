"""Navigation model for the Workbench shell (M01 §2.2, extended by M03 §2.1).

Exactly ten entries in the mandated order: Dashboard, Job Center, the
seven capability domains in registry order, then System Status. The seven
domain labels are taken from the capability registry and are not redefined
here, so the sidebar, the Dashboard and the registry can never drift
apart. The Job Center entry (Mission WB1-M03 section 2.1) is a
cross-cutting control-plane page, NOT an eighth capability domain: it is
inserted immediately after Dashboard, it is absent from the capability
registry and it never mutates the seven capability records.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from ..domain.capability_registry import CAPABILITIES

#: Navigation identifier of the Dashboard entry (structural page, not a capability).
DASHBOARD_NAV_ID: Final[str] = "dashboard"

#: Navigation identifier of the Job Center entry (Mission WB1-M03 §2.1:
#: control-plane page, not a capability domain).
JOB_CENTER_NAV_ID: Final[str] = "job_center"

#: Navigation identifier of the System Status entry (structural page, not a capability).
SYSTEM_STATUS_NAV_ID: Final[str] = "system_status"

DASHBOARD_LABEL: Final[str] = "Dashboard"
JOB_CENTER_LABEL: Final[str] = "Job Center"
SYSTEM_STATUS_LABEL: Final[str] = "System Status"


@dataclass(frozen=True)
class NavItem:
    """One navigation entry.

    ``kind`` selects the page implementation: ``"dashboard"``,
    ``"job_center"``, ``"capability"`` or ``"system_status"``. ``nav_id``
    is the capability id for capability entries and a fixed identifier
    for the three structural entries. ``label`` is the visible sidebar
    text.
    """

    nav_id: str
    label: str
    kind: str


def build_nav_items() -> tuple[NavItem, ...]:
    """Return the ten navigation entries in the mandated order."""
    items: list[NavItem] = [
        NavItem(nav_id=DASHBOARD_NAV_ID, label=DASHBOARD_LABEL, kind="dashboard"),
        # Mission WB1-M03 section 2.1: Job Center immediately after
        # Dashboard; the relative order and labels of the nine existing
        # entries (Dashboard first, System Status last) are preserved.
        NavItem(nav_id=JOB_CENTER_NAV_ID, label=JOB_CENTER_LABEL, kind="job_center"),
    ]
    for capability in CAPABILITIES:
        items.append(
            NavItem(
                nav_id=capability.capability_id,
                label=capability.title,
                kind="capability",
            )
        )
    items.append(
        NavItem(nav_id=SYSTEM_STATUS_NAV_ID, label=SYSTEM_STATUS_LABEL, kind="system_status")
    )
    return tuple(items)


#: The complete, immutable navigation model consumed by the main window.
NAV_ITEMS: Final[tuple[NavItem, ...]] = build_nav_items()
