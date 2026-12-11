"""Typed, immutable capability registry — the single source of truth.

This module defines the seven QUANTFORGE Workbench capability domains
(Mission WB1-M01 section 2.2) and their initial implementation statuses
exactly once, as a tuple of frozen dataclasses. The navigation sidebar, the
Dashboard status cards and the capability placeholder pages all derive their
labels and statuses from ``CAPABILITIES``; no other module may declare a
competing definition.

The registry is intentionally minimal for this mission: every capability
starts at :attr:`CapabilityStatus.NOT_IMPLEMENTED`. Later missions flip a
status only together with implementation evidence; nothing here implies a
connected service, a running job or live data.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Final

_NOT_IMPLEMENTED_REASON: Final[str] = (
    "This capability domain is not implemented in the WB1-M01 foundation "
    "shell. It will be delivered by a later mission together with its own "
    "acceptance evidence. No operation of this domain is available in the "
    "running application."
)


class CapabilityStatus(Enum):
    """Implementation status of a capability domain.

    Only ``NOT_IMPLEMENTED`` exists in this mission. Statuses are extended
    by later missions; they are never changed silently.
    """

    NOT_IMPLEMENTED = "NOT_IMPLEMENTED"

    @property
    def display(self) -> str:
        """Operator-visible status text (Mission WB1-M01 section 2.2)."""
        return self.value.replace("_", " ")


@dataclass(frozen=True)
class Capability:
    """One Workbench capability domain.

    Instances are immutable; the registry tuple is fixed at import time.
    """

    capability_id: str
    title: str
    status: CapabilityStatus
    summary: str
    not_implemented_reason: str


CAPABILITIES: Final[tuple[Capability, ...]] = (
    Capability(
        capability_id="engineering_repository_management",
        title="Engineering & Repository Management",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Approved local working copies, repository profiles, canonical "
            "source identity and controlled integration of reviewed changes."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No Git or repository operation exists in this build."
        ),
    ),
    Capability(
        capability_id="product_intake_warehouse",
        title="Product Intake & Warehouse",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Registration and qualification of incoming product files, "
            "datasets and tools, with immutable originals and provenance "
            "records."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No product intake, file qualification or warehouse storage "
            "exists in this build."
        ),
    ),
    Capability(
        capability_id="quantitative_research",
        title="Quantitative Research",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Qualified market-data inputs, instrument registry, "
            "deterministic experiments and reproducible research runs."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No market-data connection, experiment runner or backtest "
            "engine is present in this build."
        ),
    ),
    Capability(
        capability_id="strategy_development_validation",
        title="Strategy Development & Validation",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Versioned strategy requirements, specifications, invariants "
            "and independent validation evidence."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No strategy engine, reference fixtures or validation "
            "pipeline is present in this build."
        ),
    ),
    Capability(
        capability_id="mt5_operations",
        title="MT5 Operations",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Bounded, replaceable MetaTrader 5 adapter access under "
            "explicit owner-gated operating modes."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No MetaTrader 5 terminal connection, broker adapter, "
            "signal, order or account access exists in this build."
        ),
    ),
    Capability(
        capability_id="evidence_audit_journal",
        title="Evidence, Audit & Journal",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Reproducible run manifests, logs, data lineage and the "
            "trade and decision journal."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No evidence store, audit log or journal persistence exists "
            "in this build."
        ),
    ),
    Capability(
        capability_id="arena_workspace_artifact_exchange",
        title="Arena Workspace & Artifact Exchange",
        status=CapabilityStatus.NOT_IMPLEMENTED,
        summary=(
            "Bounded mission dispatch and validated, quarantined exchange "
            "of Arena work packages."
        ),
        not_implemented_reason=(
            _NOT_IMPLEMENTED_REASON
            + " No package importer, quarantine or artifact-exchange "
            "pipeline exists in this build; packages such as the one "
            "containing this code are delivered outside the application."
        ),
    ),
)


def capabilities() -> tuple[Capability, ...]:
    """Return the full capability registry as an immutable tuple."""
    return CAPABILITIES


def capability_ids() -> tuple[str, ...]:
    """Return the capability identifiers in registry order."""
    return tuple(capability.capability_id for capability in CAPABILITIES)


def get_capability(capability_id: str) -> Capability:
    """Return the capability carrying ``capability_id``.

    Raises:
        KeyError: if no capability carries the given identifier.
    """
    for capability in CAPABILITIES:
        if capability.capability_id == capability_id:
            return capability
    raise KeyError(f"Unknown capability id: {capability_id!r}")
