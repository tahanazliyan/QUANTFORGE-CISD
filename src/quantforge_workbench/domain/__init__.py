"""Domain layer of the QUANTFORGE Workbench.

The capability registry in :mod:`quantforge_workbench.domain.capability_registry`
is the single typed, immutable source of truth for the seven Workbench
capability domains and their implementation statuses (Mission WB1-M01
sections 2.2 and 3). UI modules must read from it and must not redeclare
capability names or statuses independently.
"""
