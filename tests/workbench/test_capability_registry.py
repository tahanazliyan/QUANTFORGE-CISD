"""Unit tests for the capability registry (Mission WB1-M01, AC-008).

Covers: exactly seven records, unique identifiers, unique titles, the
mandated registry order, the initial ``NOT_IMPLEMENTED`` status of every
capability, the operator-visible status text and record immutability.
"""

from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError

from quantforge_workbench.domain.capability_registry import (
    CAPABILITIES,
    Capability,
    CapabilityStatus,
    capability_ids,
    get_capability,
)

#: The seven domain labels in the mandated navigation order (Mission 2.2).
EXPECTED_TITLES: tuple[str, ...] = (
    "Engineering & Repository Management",
    "Product Intake & Warehouse",
    "Quantitative Research",
    "Strategy Development & Validation",
    "MT5 Operations",
    "Evidence, Audit & Journal",
    "Arena Workspace & Artifact Exchange",
)


class CapabilityRegistryTests(unittest.TestCase):
    """The registry is the single typed source of truth for capabilities."""

    def test_exactly_seven_capability_records(self) -> None:
        self.assertEqual(len(CAPABILITIES), 7)
        self.assertEqual(len(capability_ids()), 7)

    def test_capability_identifiers_are_unique(self) -> None:
        identifiers = capability_ids()
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_all_capabilities_start_not_implemented(self) -> None:
        for capability in CAPABILITIES:
            self.assertIs(capability.status, CapabilityStatus.NOT_IMPLEMENTED)

    def test_only_not_implemented_status_exists(self) -> None:
        statuses = {capability.status for capability in CAPABILITIES}
        self.assertEqual(statuses, {CapabilityStatus.NOT_IMPLEMENTED})

    def test_titles_match_mandated_order_and_are_unique(self) -> None:
        titles = tuple(capability.title for capability in CAPABILITIES)
        self.assertEqual(titles, EXPECTED_TITLES)
        self.assertEqual(len(set(titles)), len(titles))

    def test_records_are_immutable(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            CAPABILITIES[0].title = "changed"  # type: ignore[misc]

    def test_status_display_text(self) -> None:
        self.assertEqual(CapabilityStatus.NOT_IMPLEMENTED.display, "NOT IMPLEMENTED")

    def test_get_capability_round_trip(self) -> None:
        for capability in CAPABILITIES:
            self.assertIs(get_capability(capability.capability_id), capability)

    def test_get_capability_rejects_unknown_id(self) -> None:
        with self.assertRaises(KeyError):
            get_capability("does_not_exist")

    def test_every_record_is_a_capability_with_text_fields(self) -> None:
        for capability in CAPABILITIES:
            self.assertIsInstance(capability, Capability)
            self.assertTrue(capability.capability_id.strip())
            self.assertTrue(capability.summary.strip())
            self.assertTrue(capability.not_implemented_reason.strip())


if __name__ == "__main__":
    unittest.main()
