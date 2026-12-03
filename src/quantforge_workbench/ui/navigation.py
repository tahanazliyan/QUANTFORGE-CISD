"""Navigation model for the Workbench shell (Mission WB1-M01 section 2.2).

Exactly nine entries in the mandated order: Dashboard, the seven capability
domains in registry order, then System Status. The seven domain labels are
taken from the capability registry and are not redefined here, so the
sidebar, the Dashboard and the registry can never drift apart.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from ..domain.capability_registry import CAPABILITIES

#: Navigation identifier of the Dashboard entry (structural page, not a capability).
DASHBOARD_NAV_ID: Final[str] = "dashboard"

#: Navigation identifier of the System Status entry (structural page, not a capability).
SYSTEM_STATUS_NAV_ID: Final[str] = "system_status"

DASHBOARD_LABEL: Final[str] = "Dashboard"
SYSTEM_STATUS_LABEL: Final[str] = "System Status"


@dataclass(frozen=True)
class NavItem:
    """One navigation entry.

    ``kind`` selects the page implementation: ``"dashboard"``,
    ``"capability"`` or ``"system_status"``. ``nav_id`` is the capability id
    for capability entries and a fixed identifier for the two structural
    entries. ``label`` is the visible sidebar text.
    """

    nav_id: str
    label: str
    kind: str


def build_nav_items() -> tuple[NavItem, ...]:
    """Return the nine navigation entries in the mandated order."""
    items: list[NavItem] = [
        NavItem(nav_id=DASHBOARD_NAV_ID, label=DASHBOARD_LABEL, kind="dashboard"),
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
