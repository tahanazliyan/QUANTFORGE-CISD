"""Presentation layer of the QUANTFORGE Workbench (Qt Widgets).

Modules in this package construct widgets only when explicitly called by
the application factory or the main window. Importing them never creates
windows and never runs an event loop. All capability labels and statuses
come from :mod:`quantforge_workbench.domain.capability_registry`; they are
never redefined here (Mission WB1-M01 section 3).
"""
