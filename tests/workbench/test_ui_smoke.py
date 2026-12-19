"""UI smoke tests for the Workbench shell (Mission WB1-M01, extended by WB1-M02).

Covers the M01 criteria AC-002 (factory wiring), AC-003 (window shell),
AC-004 (navigation), AC-005 (honest placeholder pages), AC-006 (Dashboard)
and AC-007 (System Status facts), plus the WB1-M02 diagnostics UI criteria
(M02 AC-007: Dashboard runtime-health summary, derived counts, timestamp
and working Refresh; M02 AC-008: System Status diagnostic results; M02
AC-009: refresh replaces the in-memory snapshot only; M02 AC-010: failures
never crash the page and never appear as PASS). Everything runs offscreen
against the real Qt widget tree. Correction WB1-M01-CR02 replaced the CR01
single-line label
clipping assertion with wrapped-text layout verification (the real UI
word-wraps long navigation labels through a custom delegate, so a
single-line ``horizontalAdvance`` comparison is not a valid layout check)
and adds a wide-font-metrics stress test simulating the owner-reported
Windows 10 failure mode. These tests run headless with
``QT_QPA_PLATFORM=offscreen``; they exercise the real Qt widget tree (real
construction, real layout, real rendering pipeline) but are NOT a
substitute for a manual interactive desktop launch (AC-010, Windows
10 x64) and are NOT Windows verification.
"""

from __future__ import annotations

import os
import platform
import sys
import unittest
from datetime import datetime, timedelta, timezone
from importlib import metadata

# Headless execution default; an explicitly set platform (e.g. on a real
# desktop) wins. The mission command line also exports the variable.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import quantforge_workbench  # noqa: F401,E402
import quantforge_workbench.app  # noqa: F401,E402
import quantforge_workbench.ui.main_window  # noqa: F401,E402
from PySide6.QtCore import QRect, QSize, Qt, QThread, qVersion  # noqa: E402
from PySide6.QtGui import QColor, QFont, QFontMetrics  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QProgressBar,
    QPushButton,
    QListWidget,
    QScrollArea,
    QStackedWidget,
    QWidget,
)
from quantforge_workbench import APP_NAME, APP_VERSION  # noqa: E402
from quantforge_workbench.diagnostics import (  # noqa: E402
    CHECK_IDS,
    CheckResult,
    CheckStatus,
    DiagnosticsSnapshot,
    format_checked_at,
)
from quantforge_workbench.domain.capability_registry import CAPABILITIES  # noqa: E402
from quantforge_workbench.ui.main_window import (  # noqa: E402
    INITIAL_WINDOW_SIZE,
    MINIMUM_WINDOW_SIZE,
    NAV_LABEL_INDENT_PX,
    NAV_RIGHT_MARGIN_PX,
    NAV_ROW_ACCENT,
    NAV_ROW_ACCENT_BAR_PX,
    NAV_ROW_HEIGHT_MIN,
    NAV_ROW_SELECTED_BG,
    NAV_ROW_SPACING,
    NAV_ROW_V_PAD_PX,
    NAV_TEXT_WIDTH,
    SIDEBAR_WIDTH,
    WorkbenchMainWindow,
    navigation_row_height,
    wrapped_navigation_line_count,
)
from quantforge_workbench.ui.navigation import NAV_ITEMS  # noqa: E402
from quantforge_workbench.ui.pages.dashboard_page import DashboardPage  # noqa: E402
from quantforge_workbench.ui.pages.job_center_page import (  # noqa: E402
    JobCenterPage,
)
from quantforge_workbench.ui.pages.module_placeholder_page import (  # noqa: E402
    ModulePlaceholderPage,
)
from quantforge_workbench.ui.pages.system_status_page import (  # noqa: E402
    SystemStatusPage,
    collect_runtime_facts,
)

# Import-side-effect guard (Mission WB1-M01 section 3): importing the
# application modules above must not create a QApplication instance or any
# window. This runs at collection time, before any test builds widgets.
assert QApplication.instance() is None, (
    "importing quantforge_workbench modules must not create a QApplication or window"
)

_QT_APPLICATION: QApplication | None = None


def setUpModule() -> None:
    """Create the single QApplication shared by all UI smoke tests."""
    global _QT_APPLICATION
    _QT_APPLICATION = QApplication.instance() or QApplication([])


def tearDownModule() -> None:
    global _QT_APPLICATION
    _QT_APPLICATION = None


#: The ten navigation labels in the mandated order (M01 section 2.2 +
#: M03 section 2.1: Job Center inserted immediately after Dashboard).
EXPECTED_NAV_LABELS: tuple[str, ...] = (
    "Dashboard",
    "Job Center",
    "Engineering & Repository Management",
    "Product Intake & Warehouse",
    "Quantitative Research",
    "Strategy Development & Validation",
    "MT5 Operations",
    "Evidence, Audit & Journal",
    "Arena Workspace & Artifact Exchange",
    "System Status",
)


#: WB1-M02 UI test fixtures: a fixed, timezone-aware snapshot timestamp
#: (displayed values are fully determined, never read from the live clock)
#: and an injectable fake collector.
M02_FIXED_CHECKED_AT: datetime = datetime(
    2026, 12, 3, 15, 4, 5, tzinfo=timezone(timedelta(hours=3, minutes=30))
)


def make_diagnostics_snapshot(
    statuses: tuple[CheckStatus, ...], checked_at: datetime | None = None
) -> DiagnosticsSnapshot:
    """A snapshot carrying the five stable check ids in contract order."""
    checks = tuple(
        CheckResult(
            check_id,
            f"Label for {check_id}",
            status,
            f"Evidence for {check_id}",
        )
        for check_id, status in zip(CHECK_IDS, statuses)
    )
    return DiagnosticsSnapshot(
        checks, checked_at if checked_at is not None else M02_FIXED_CHECKED_AT
    )


class FakeDiagnosticsCollector:
    """Injectable collector: counts calls and serves queued snapshots.

    With ``fail_first=True`` the first invocation raises (AC-010 page
    tests); later invocations serve the queue so recovery is testable.
    """

    def __init__(
        self,
        snapshots: list[DiagnosticsSnapshot],
        fail_first: bool = False,
    ) -> None:
        self.snapshots = list(snapshots)
        self.fail_first = fail_first
        self.calls = 0

    def __call__(self) -> DiagnosticsSnapshot:
        self.calls += 1
        if self.fail_first and self.calls == 1:
            raise RuntimeError("injected diagnostics failure")
        return self.snapshots[min(self.calls - 1, len(self.snapshots) - 1)]


class WindowShellTests(unittest.TestCase):
    """AC-003: window title, dimensions, sidebar and central page host."""

    def setUp(self) -> None:
        self.window = WorkbenchMainWindow()

    def tearDown(self) -> None:
        self.window.close()
        self.window.deleteLater()

    def test_window_title_matches_product_identity(self) -> None:
        self.assertEqual(self.window.windowTitle(), "QUANTFORGE Workbench")
        self.assertEqual(APP_NAME, "QUANTFORGE Workbench")

    def test_minimum_size_is_1024x640(self) -> None:
        self.assertEqual(self.window.minimumSize(), QSize(1024, 640))
        self.assertEqual(MINIMUM_WINDOW_SIZE, QSize(1024, 640))

    def test_initial_size_is_1280x800(self) -> None:
        self.assertEqual(self.window.size(), QSize(1280, 800))
        self.assertEqual(INITIAL_WINDOW_SIZE, QSize(1280, 800))

    def test_layout_remains_usable_at_minimum_size(self) -> None:
        self.window.resize(MINIMUM_WINDOW_SIZE)
        self.window.show()  # offscreen platform: renders without a display
        QApplication.processEvents()
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertIsNotNone(sidebar)
        self.assertIsNotNone(stack)
        self.assertGreaterEqual(sidebar.width(), 200)
        self.assertGreater(stack.width(), 600)
        self.assertEqual(sidebar.count(), 10)

    def test_sidebar_and_stack_are_children_of_the_central_widget(self) -> None:
        central = self.window.centralWidget()
        self.assertIsNotNone(central)
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertIn(sidebar, central.findChildren(QListWidget))
        self.assertIn(stack, central.findChildren(QStackedWidget))


class NavigationTests(unittest.TestCase):
    """AC-004 + WB1-M03 AC-013: exactly ten entries, mandated order, routing."""

    def setUp(self) -> None:
        self.window = WorkbenchMainWindow()

    def tearDown(self) -> None:
        self.window.close()
        self.window.deleteLater()

    def test_exactly_ten_navigation_entries(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        self.assertEqual(sidebar.count(), 10)
        self.assertEqual(len(NAV_ITEMS), 10)

    def test_navigation_labels_in_mandated_order(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        labels = tuple(sidebar.item(index).text() for index in range(sidebar.count()))
        self.assertEqual(labels, EXPECTED_NAV_LABELS)

    def test_capability_labels_come_from_the_registry(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        registry_titles = tuple(capability.title for capability in CAPABILITIES)
        # M03: the seven capability rows shifted from indices 1-7 to 2-8
        # because Job Center was inserted immediately after Dashboard.
        sidebar_titles = tuple(
            sidebar.item(index).text() for index in range(2, 9)
        )
        self.assertEqual(sidebar_titles, registry_titles)

    def test_each_entry_opens_its_intended_page(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertEqual(stack.count(), 10)
        for row, item in enumerate(NAV_ITEMS):
            sidebar.setCurrentRow(row)
            QApplication.processEvents()
            self.assertEqual(stack.currentIndex(), row)
            page = stack.currentWidget()
            self.assertEqual(page.property("nav_id"), item.nav_id)
            if item.kind == "dashboard":
                self.assertIsInstance(page, DashboardPage)
            elif item.kind == "job_center":
                # WB1-M03 section 2.1: control-plane page, row 1.
                self.assertIsInstance(page, JobCenterPage)
            elif item.kind == "capability":
                self.assertIsInstance(page, ModulePlaceholderPage)
                self.assertEqual(page.capability.title, item.label)
            else:
                self.assertIsInstance(page, SystemStatusPage)

    def test_first_entry_is_dashboard_on_startup(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertEqual(sidebar.currentRow(), 0)
        self.assertIsInstance(stack.currentWidget(), DashboardPage)


#: Navigation geometry contract (Mission WB1-M01-CR01 + CR02).
#:
#: Row height is no longer a fixed 40 px: it is computed from the live
#: font metrics (main_window.navigation_row_height) as the wrapped height
#: of the longest label plus padding, floored at NAV_ROW_HEIGHT_MIN. The
#: CR01 single-line clipping assertion (QFontMetrics.horizontalAdvance vs
#: the available width) described an invalid single-line layout — labels
#: now word-wrap — and was the direct cause of the CR02 Windows failure
#: signal (needed=420 vs available=280 for "Engineering & Repository
#: Management"). It is replaced below by wrapped-text layout verification
#: using the very helpers and font metrics the real UI uses. The colour
#: constants below are the paint contract the rendered pixels must stay
#: confined to; fill/accent are derived from the production constants so
#: test and UI cannot drift.
NAV_BG_RGB = (30, 33, 38)  # #1e2126 - navigation background (sidebar QSS)
NAV_FILL_RGB = NAV_ROW_SELECTED_BG.getRgb()[:3]  # #2e3d4d - selected fill
NAV_ACCENT_RGB = NAV_ROW_ACCENT.getRgb()[:3]  # #6f9ec9 - accent bar
NAV_TEXT_RGB = (200, 204, 211)  # #c8ccd3 - normal-row label text
NAV_SELECTED_TEXT_RGB = (255, 255, 255)  # selected-row label text

#: Wide-font stress factor (CR02). The owner's Windows 10 run reported the
#: label "Engineering & Repository Management" needing 420 px of single-
#: line width against ~280 px available. The exact Windows font metrics
#: are not reproducible on Linux, so the stress test scales the live
#: application font by this factor before building the window: wide
#: enough that the long labels must word-wrap (reproducing the CR02
#: failure mode) while the wrapped rows still fit the 1024x640 viewport
#: without a scrollbar. This is a Linux-side simulation of wider platform
#: font metrics — it is NOT a Windows measurement and NOT Windows
#: verification (the M01 Windows AC stays NOT EXECUTED).
WIDE_FONT_STRESS_FACTOR = 1.30


class NavigationGeometryTests(unittest.TestCase):
    """CR01 + CR02 regression: real widget-tree geometry and painted pixels.

    These tests exercise the actual Qt widget tree (real construction,
    real layout, real paint pipeline under the offscreen platform) and
    sample rendered pixels; nothing is mocked.
    """

    def setUp(self) -> None:
        self.window = WorkbenchMainWindow()
        self.window.show()
        QApplication.processEvents()
        self.nav: QListWidget = self.window.findChild(QListWidget, "navigation_list")

    def tearDown(self) -> None:
        self.window.close()
        self.window.deleteLater()

    def _rects(self) -> list:
        return [
            self.nav.visualItemRect(self.nav.item(index))
            for index in range(self.nav.count())
        ]

    def _rgb(self, image, x: int, y: int) -> tuple[int, int, int]:
        return QColor(image.pixel(x, y)).getRgb()[:3]

    def _classify(self, image, x: int, y: int) -> str:
        """Classify a painted pixel into the navigation colour families.

        The offscreen software rasteriser dithers solid fills by +/-2 per
        channel, so exact equality would be brittle (and would not transfer
        to other platforms' fonts/rendering). Nearest-family classification
        with a generous margin keeps the check decisive: a bleed of selection
        colour into an adjacent row classifies as ``fill`` where ``bg`` is
        expected and fails.
        """
        rgb = self._rgb(image, x, y)
        families = {
            "bg": NAV_BG_RGB,
            "fill": NAV_FILL_RGB,
            "accent": NAV_ACCENT_RGB,
        }
        name, colour = min(
            families.items(),
            key=lambda kv: sum((a - b) ** 2 for a, b in zip(rgb, kv[1])),
        )
        distance = sum((a - b) ** 2 for a, b in zip(rgb, colour)) ** 0.5
        if distance > 24.0:
            self.fail(
                f"unexpected pixel {rgb} at ({x},{y}): no navigation colour family nearby"
            )
        return name

    def _ink_bands_present(
        self,
        image,
        rect,
        selected: bool,
        line_count: int,
        label: str,
        font: QFont | None = None,
    ) -> None:
        """Assert every wrapped-line band of a row carries glyph ink.

        A clipped, elided or missing line leaves its band empty. This
        samples the real painted widget inside the row's text area —
        excluding the accent-bar column — and requires at least one pixel
        clearly different from the row's base colour in every one of the
        ``line_count`` horizontal bands of the vertically centred text
        block (the delegate draws with AlignVCenter).
        """
        base = NAV_FILL_RGB if selected else NAV_BG_RGB
        left = rect.left() + NAV_ROW_ACCENT_BAR_PX + 4
        right = rect.right() - 2
        active_font = font if font is not None else self.nav.font()
        line_height = QFontMetrics(active_font).height()
        text_height = line_count * line_height
        top = rect.top() + max(0, rect.height() - text_height) // 2
        band_height = max(1, text_height // line_count)
        for band in range(line_count):
            band_top = top + band * band_height
            band_bottom = min(top + (band + 1) * band_height, rect.bottom())
            found_ink = False
            for y in range(band_top, band_bottom):
                for x in range(left, right, 2):
                    rgb = self._rgb(image, x, y)
                    distance = sum((a - b) ** 2 for a, b in zip(rgb, base)) ** 0.5
                    if distance > 30.0:
                        found_ink = True
                        break
                if found_ink:
                    break
            self.assertTrue(
                found_ink,
                f"no glyph ink in wrapped line band {band + 1} of {line_count} "
                f"for {label!r} (label clipped or missing)",
            )

    def test_ten_non_overlapping_row_rectangles_inside_viewport(self) -> None:
        """CR01 (1) + CR02: uniform, metric-driven, non-overlapping rows.

        WB1-M03 AC-013: the tenth row (Job Center, inserted after
        Dashboard) follows the identical uniform, non-overlapping
        geometry contract as the nine original rows.
        """
        rects = self._rects()
        self.assertEqual(len(rects), 10)
        expected_height = navigation_row_height(self.nav.font())
        self.assertGreaterEqual(expected_height, NAV_ROW_HEIGHT_MIN)
        viewport_height = self.nav.viewport().height()
        content_height = (
            sum(rect.height() for rect in rects) + self.nav.spacing() * (len(rects) - 1)
        )
        rows_fit = content_height <= viewport_height
        for index, rect in enumerate(rects):
            self.assertTrue(rect.isValid(), f"row {index}")
            self.assertEqual(rect.height(), expected_height, f"row {index}")
            if rows_fit:
                # Every row fully inside the viewport whenever the wrapped
                # rows fit it — always true with typical platform fonts.
                # At extreme font scales the list scrolls by design (see
                # test_no_unwanted_scrollbars_at_minimum_window_size for
                # the full contract).
                self.assertGreaterEqual(rect.top(), 0, f"row {index}")
                self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
        for first, second in zip(rects, rects[1:]):
            self.assertLessEqual(
                first.bottom(), second.top(), "consecutive navigation rows overlap"
            )
        self.assertEqual(len({rect.height() for rect in rects}), 1)

    def test_row_height_and_gap_support_selected_state_styling(self) -> None:
        """CR01 (2) + CR02: consistent row geometry with room for wrapping.

        The uniform height equals the production metric-driven value and
        accommodates the worst-case wrapped label plus the vertical
        padding; the CR01 inter-row gap is preserved.
        """
        rects = self._rects()
        font = self.nav.font()
        expected_height = navigation_row_height(font)
        self.assertEqual(rects[0].height(), expected_height)
        font_metrics = QFontMetrics(font)
        worst_lines = max(
            wrapped_navigation_line_count(item.label, font) for item in NAV_ITEMS
        )
        self.assertGreaterEqual(
            expected_height,
            worst_lines * font_metrics.height() + 2 * NAV_ROW_V_PAD_PX,
        )
        self.assertGreaterEqual(expected_height, NAV_ROW_HEIGHT_MIN)
        self.assertGreaterEqual(rects[0].height(), font_metrics.height() + 12)
        self.assertEqual(self.nav.spacing(), NAV_ROW_SPACING)
        for first, second in zip(rects, rects[1:]):
            self.assertGreaterEqual(second.top() - first.bottom(), 1)

    def test_labels_not_clipped_at_minimum_window_size(self) -> None:
        """CR02: every label renders complete and unclipped at 1024x640.

        Replaces the CR01 assertion that compared
        ``QFontMetrics.horizontalAdvance(label)`` against the available
        width. That check described a single-line layout only — invalid
        once labels word-wrap — and produced the CR02 Windows failure
        signal (needed=420 vs available=280). The wrapped-text
        verification below uses the same helpers and live font metrics as
        the real UI:

        * the real item rectangle leaves at least ``NAV_TEXT_WIDTH`` for
          text, even when the focus border narrows the viewport;
        * whenever the single-line width exceeds that reserve, word wrap
          engages (>= 2 lines) — a label is never forced onto one line;
        * the wrapped block fits the available text width;
        * the wrapped height fits the row's available text height;
        * the view holds the complete mandated label — nothing is
          abbreviated, renamed, truncated or replaced, and the delegate
          never elides (it receives the full string).
        """
        self.window.resize(MINIMUM_WINDOW_SIZE)
        QApplication.processEvents()
        self.nav.setFocus()
        QApplication.processEvents()
        font = self.nav.font()
        metrics = QFontMetrics(font)
        rects = self._rects()
        for index in range(self.nav.count()):
            label = self.nav.item(index).text()
            rect = rects[index]
            self.assertGreaterEqual(
                rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX,
                NAV_TEXT_WIDTH,
                f"text area narrower than the wrapping width: {label!r}",
            )
            single_line = metrics.horizontalAdvance(label)
            lines = wrapped_navigation_line_count(label, font)
            if single_line > NAV_TEXT_WIDTH:
                self.assertGreaterEqual(
                    lines, 2, f"word wrap did not engage for {label!r}"
                )
            bounding = metrics.boundingRect(
                QRect(0, 0, NAV_TEXT_WIDTH, 10000), Qt.TextFlag.TextWordWrap, label
            )
            self.assertLessEqual(
                bounding.width(), NAV_TEXT_WIDTH, f"wrapped label too wide: {label!r}"
            )
            self.assertLessEqual(
                lines * metrics.height() + 2 * NAV_ROW_V_PAD_PX,
                rect.height(),
                f"row too short for wrapped label: {label!r}",
            )
            self.assertIn(label, EXPECTED_NAV_LABELS)

    def test_no_unwanted_scrollbars_at_minimum_window_size(self) -> None:
        """CR02: the wrapped rows fit 1024x640 without scrollbars.

        The sidebar keeps its mandated 300 px width; the metric-driven row
        height must still let all ten rows fit the minimum-size viewport
        so navigation stays usable without unwanted scrollbars (CR01
        preserved the no-horizontal-scrollbar rule; CR02 adds the vertical
        rule that wrapped rows must respect).
        """
        self.window.resize(MINIMUM_WINDOW_SIZE)
        QApplication.processEvents()
        sidebar = self.window.findChild(QWidget, "navigation_sidebar")
        self.assertIsNotNone(sidebar)
        self.assertEqual(sidebar.width(), SIDEBAR_WIDTH)
        rects = self._rects()
        content_height = (
            sum(rect.height() for rect in rects) + self.nav.spacing() * (len(rects) - 1)
        )
        viewport_height = self.nav.viewport().height()
        # Horizontal: never. The item width is 0 (viewport-fill) and the
        # label text wraps inside its row, so no platform font can
        # overflow the sidebar width (the CR01 rule, kept unconditional).
        self.assertEqual(self.nav.horizontalScrollBar().maximum(), 0)
        self.assertFalse(self.nav.horizontalScrollBar().isVisible())
        if content_height <= viewport_height:
            # Wrapped rows fit the minimum-size viewport: no scrollbars.
            self.assertEqual(self.nav.verticalScrollBar().maximum(), 0)
            self.assertFalse(self.nav.verticalScrollBar().isVisible())
            for index, rect in enumerate(rects):
                self.assertGreaterEqual(rect.top(), 0, f"row {index}")
                self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
        else:
            # An extreme platform font scale can make the wrapped rows
            # genuinely taller than the 640 px minimum viewport. A
            # scrollbar is then necessary, not "unwanted": shrinking the
            # font or using non-uniform rows is forbidden by the mission.
            # Assert the scrollbar is exactly the necessary size and the
            # rows stay uniform and non-overlapping.
            self.assertEqual(
                self.nav.verticalScrollBar().maximum(),
                content_height - viewport_height,
            )
            for first, second in zip(rects, rects[1:]):
                self.assertLessEqual(
                    first.bottom(), second.top(), "rows overlap when scrolled"
                )
            self.assertEqual(len({rect.height() for rect in rects}), 1)

    def test_every_row_renders_its_full_wrapped_label(self) -> None:
        """CR02: every label's wrapped lines all carry glyph ink.

        Selects each of the ten rows in turn and verifies, on the real
        painted widget, that every wrapped-line band of that row contains
        glyph pixels: a clipped, elided or missing line would leave its
        band empty. Complements the geometric fit checks above with
        rendered-pixel evidence; nothing is mocked.
        """
        for row in range(self.nav.count()):
            with self.subTest(row=row):
                label = self.nav.item(row).text()
                rect = self._rects()[row]
                text_area = rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX
                # Line count at the width the delegate actually paints
                # into, so the bands align exactly with the rendered text:
                lines = wrapped_navigation_line_count(
                    label, self.nav.font(), text_area
                )
                self.nav.setCurrentRow(row)
                QApplication.processEvents()
                image = self.nav.grab().toImage()
                self._ink_bands_present(
                    image, rect, selected=True, line_count=lines, label=label
                )

    def test_selected_state_confined_to_its_own_row(self) -> None:
        """CR01 (4): painted selection stays inside the selected row only."""
        # M03: indices shifted by the Job Center insertion — 0 = Dashboard,
        # 6 = MT5 Operations, 9 = System Status (same semantic rows).
        for selected in (0, 6, 9):  # Dashboard, MT5 Operations, System Status
            with self.subTest(selected_row=selected):
                self.nav.setCurrentRow(selected)
                QApplication.processEvents()
                image = self.nav.grab().toImage()
                rects = self._rects()
                for index, rect in enumerate(rects):
                    is_selected = index == selected
                    mid_y = (rect.top() + rect.bottom()) // 2
                    expected_fill = "fill" if is_selected else "bg"
                    expected_accent = "accent" if is_selected else "bg"
                    where = f"row {index} with row {selected} selected"
                    # Sample points stay clear of glyph pixels: the accent
                    # column sits left of the label indent, the fill/edge
                    # points sit between indent and first glyph or beyond
                    # the longest wrapped line, and the gap points sit in
                    # row spacing.
                    self.assertEqual(
                        self._classify(image, rect.left() + 1, mid_y),
                        expected_accent,
                        f"accent bar wrong at {where}",
                    )
                    self.assertEqual(
                        self._classify(image, rect.left() + 6, mid_y),
                        expected_fill,
                        f"fill wrong at {where}",
                    )
                    self.assertEqual(
                        self._classify(image, rect.left() + 6, rect.top() + 2),
                        expected_fill,
                        f"fill wrong at row top edge, {where}",
                    )
                    self.assertEqual(
                        self._classify(image, rect.left() + 6, rect.bottom() - 2),
                        expected_fill,
                        f"fill wrong at row bottom edge, {where}",
                    )
                    self.assertEqual(
                        self._classify(image, rect.right() - 3, mid_y),
                        expected_fill,
                        f"fill wrong at row right edge, {where}",
                    )
                    if rect.top() - 3 >= 0:
                        self.assertEqual(
                            self._classify(image, rect.left() + 6, rect.top() - 3),
                            "bg",
                            f"selection bleeds above row, {where}",
                        )
                    if rect.bottom() + 3 < image.height():
                        self.assertEqual(
                            self._classify(image, rect.left() + 6, rect.bottom() + 3),
                            "bg",
                            f"selection bleeds below row, {where}",
                        )

    def test_wrapped_layout_adapts_to_wide_font_metrics(self) -> None:
        """CR02 stress: wider platform font metrics (Windows simulation).

        The owner's Windows 10 run reported needed=420 vs available=280
        for "Engineering & Repository Management" under real Windows font
        metrics. Those exact metrics are not reproducible on Linux, so
        this test scales the live application font by
        ``WIDE_FONT_STRESS_FACTOR`` before building a second window: the
        single-line width of the long labels then exceeds the reserved
        text width (the CR02 failure mode), and the production code must
        adapt — the checks performed here are:

        * ten uniform, metric-driven, non-overlapping rows (the tenth,
          Job Center, included) inside the 1024x640 minimum viewport
          whenever the wrapped rows fit it;
        * horizontal scrolling is prohibited unconditionally (the row
          text wraps instead of widening the view);
        * vertical scrolling is prohibited when all rows fit the
          viewport (``maximum() == 0``);
        * when the calculated content genuinely exceeds the viewport, a
          vertical scrollbar is permitted — and expected to have a
          positive range;
        * that scrollbar's *numeric range* is style-dependent: Qt selects
          the default vertical scroll mode from the active widget style
          (``QStyle::SH_ItemView_ScrollMode``), so the view may scroll
          ``ScrollPerItem`` (range in rows) or ``ScrollPerPixel`` (range
          in pixels). Exact pixel-range equality is therefore asserted
          only in ``ScrollPerPixel`` mode; item-based scrolling is
          checked for a positive range instead (see the R2 testfix note
          in FINAL_VALIDATION_REPORT.md);
        * complete glyph ink in every wrapped line band, and the
          selection still confined to its own row.

        Because vertical scrolling is permitted for genuine overflow,
        this stress test does NOT guarantee "no scrollbars" in that case.
        This is a simulation on Linux with simulated wide metrics — NOT
        Windows verification.
        """
        app = QApplication.instance()
        self.assertIsNotNone(app)
        original_font = app.font()
        wide_font = QFont(original_font)
        if original_font.pointSizeF() > 0:
            wide_font.setPointSizeF(
                original_font.pointSizeF() * WIDE_FONT_STRESS_FACTOR
            )
        else:
            wide_font.setPixelSize(
                max(1, int(original_font.pixelSize() * WIDE_FONT_STRESS_FACTOR))
            )
        app.setFont(wide_font)
        self.addCleanup(app.setFont, original_font)

        window = WorkbenchMainWindow()
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        window.resize(MINIMUM_WINDOW_SIZE)
        window.show()
        QApplication.processEvents()
        nav: QListWidget = window.findChild(QListWidget, "navigation_list")
        font = nav.font()
        metrics = QFontMetrics(font)

        longest = "Engineering & Repository Management"
        # The stress font must recreate the CR02 single-line failure mode
        # for the long labels:
        self.assertGreater(
            metrics.horizontalAdvance(longest),
            NAV_TEXT_WIDTH,
            "stress factor too small: single-line width no longer exceeds "
            "the reserved text width",
        )
        lines_longest = wrapped_navigation_line_count(longest, font)
        self.assertGreaterEqual(
            lines_longest, 2, "word wrap did not engage under wide metrics"
        )

        rects = [nav.visualItemRect(nav.item(i)) for i in range(nav.count())]
        expected_height = navigation_row_height(font)
        # Rows grew beyond the CR01 floor to accommodate wrapped text:
        self.assertGreater(expected_height, NAV_ROW_HEIGHT_MIN)
        viewport_height = nav.viewport().height()
        content_height = (
            sum(rect.height() for rect in rects) + nav.spacing() * (len(rects) - 1)
        )
        rows_fit = content_height <= viewport_height
        for index, rect in enumerate(rects):
            self.assertTrue(rect.isValid(), f"row {index}")
            self.assertEqual(rect.height(), expected_height, f"row {index}")
            if rows_fit:
                self.assertGreaterEqual(rect.top(), 0, f"row {index}")
                self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
        for first, second in zip(rects, rects[1:]):
            self.assertLessEqual(
                first.bottom(), second.top(), "rows overlap under wide metrics"
            )
        self.assertEqual(len({rect.height() for rect in rects}), 1)

        for index in range(nav.count()):
            label = nav.item(index).text()
            lines = wrapped_navigation_line_count(label, font)
            bounding = metrics.boundingRect(
                QRect(0, 0, NAV_TEXT_WIDTH, 10000), Qt.TextFlag.TextWordWrap, label
            )
            self.assertLessEqual(
                bounding.width(), NAV_TEXT_WIDTH, f"wrapped label too wide: {label!r}"
            )
            self.assertLessEqual(
                lines * metrics.height() + 2 * NAV_ROW_V_PAD_PX,
                rects[index].height(),
                f"row too short for wrapped label: {label!r}",
            )

        # Scrollbars: horizontal never; vertical only if the simulated
        # wide metrics make the wrapped rows genuinely taller than the
        # minimum viewport (then necessary, not "unwanted" — the full
        # contract is asserted in the minimum-size scrollbar test):
        self.assertEqual(nav.horizontalScrollBar().maximum(), 0)
        vertical_scrollbar = nav.verticalScrollBar()
        if rows_fit:
            self.assertEqual(vertical_scrollbar.maximum(), 0)
        else:
            # Qt selects the default scroll mode from the active style.
            # ScrollPerItem and ScrollPerPixel use different scrollbar
            # units, so a pixel-height difference is only comparable in
            # ScrollPerPixel mode.
            self.assertGreater(vertical_scrollbar.maximum(), 0)
            if (
                nav.verticalScrollMode()
                == QAbstractItemView.ScrollMode.ScrollPerPixel
            ):
                self.assertEqual(
                    vertical_scrollbar.maximum(),
                    content_height - viewport_height,
                )

        # Rendered pixels: the long row's selection stays confined and its
        # wrapped lines all carry ink (nothing clipped). M03: the first
        # capability row ("Engineering & Repository Management", the
        # longest label) shifted from index 1 to index 2 with the Job
        # Center insertion.
        nav.setCurrentRow(2)
        QApplication.processEvents()
        image = nav.grab().toImage()
        rect = rects[2]
        mid_y = (rect.top() + rect.bottom()) // 2
        self.assertEqual(self._classify(image, rect.left() + 6, mid_y), "fill")
        if rect.top() - 3 >= 0:
            self.assertEqual(
                self._classify(image, rect.left() + 6, rect.top() - 3),
                "bg",
                "selection bleeds above row under wide metrics",
            )
        if rect.bottom() + 3 < image.height():
            self.assertEqual(
                self._classify(image, rect.left() + 6, rect.bottom() + 3),
                "bg",
                "selection bleeds below row under wide metrics",
            )
        text_area = rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX
        lines_painted = wrapped_navigation_line_count(longest, font, text_area)
        self._ink_bands_present(
            image, rect, selected=True, line_count=lines_painted, label=longest, font=font
        )


class CapabilityPlaceholderTests(unittest.TestCase):
    """AC-005: honest NOT IMPLEMENTED pages without fake operational controls."""

    def _capability_pages(self) -> dict[str, QWidget]:
        window = WorkbenchMainWindow()
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        pages: dict[str, QWidget] = {}
        for row, item in enumerate(NAV_ITEMS):
            if item.kind == "capability":
                pages[item.nav_id] = window.page_stack.widget(row)
        return pages

    def test_every_capability_page_states_not_implemented(self) -> None:
        pages = self._capability_pages()
        self.assertEqual(len(pages), 7)
        for nav_id, page in pages.items():
            status = page.findChild(QWidget, "capability_status_label")
            self.assertIsNotNone(status, f"missing status label on {nav_id}")
            self.assertEqual(status.text(), "NOT IMPLEMENTED")

    def test_no_page_contains_operational_controls(self) -> None:
        for nav_id, page in self._capability_pages().items():
            self.assertEqual(page.findChildren(QPushButton), [], nav_id)
            self.assertEqual(page.findChildren(QCheckBox), [], nav_id)
            self.assertEqual(page.findChildren(QProgressBar), [], nav_id)
        dashboard = DashboardPage()
        self.addCleanup(dashboard.deleteLater)
        # WB1-M02 section 2.1 requires exactly one functional action on the
        # Dashboard: the "Refresh status" diagnostics button. It is not an
        # operational control; checkboxes and progress bars stay banned.
        buttons = dashboard.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].objectName(), "dashboard_refresh_button")
        self.assertEqual(buttons[0].text(), "Refresh status")
        self.assertEqual(dashboard.findChildren(QCheckBox), [])
        self.assertEqual(dashboard.findChildren(QProgressBar), [])

    def test_placeholder_pages_describe_scope_and_reason(self) -> None:
        for nav_id, page in self._capability_pages().items():
            summary = page.findChild(QWidget, "placeholder_summary")
            reason = page.findChild(QWidget, "placeholder_reason")
            self.assertIsNotNone(summary, nav_id)
            self.assertIsNotNone(reason, nav_id)
            self.assertTrue(summary.text().strip())
            self.assertTrue(reason.text().strip())


class DashboardTests(unittest.TestCase):
    """AC-006: identity, Stage 1 status, seven capability cards, notice."""

    def setUp(self) -> None:
        self.page = DashboardPage()

    def tearDown(self) -> None:
        self.page.deleteLater()

    def test_shows_identity_and_version(self) -> None:
        identity = self.page.findChild(QWidget, "dashboard_identity")
        self.assertIsNotNone(identity)
        self.assertIn("QUANTFORGE Workbench", identity.text())
        self.assertIn(APP_VERSION, identity.text())

    def test_stage_one_is_in_progress(self) -> None:
        title = self.page.findChild(QWidget, "stage_card_title")
        status = self.page.findChild(QWidget, "stage_status_label")
        self.assertIsNotNone(title)
        self.assertIsNotNone(status)
        self.assertIn("Stage 1", title.text())
        self.assertEqual(status.text(), "IN PROGRESS")

    def test_seven_capability_cards_all_not_implemented(self) -> None:
        statuses = []
        for capability in CAPABILITIES:
            label = self.page.findChild(
                QWidget, f"capability_status_{capability.capability_id}"
            )
            self.assertIsNotNone(label, capability.capability_id)
            statuses.append(label.text())
        self.assertEqual(len(statuses), 7)
        self.assertEqual(set(statuses), {"NOT IMPLEMENTED"})

    def test_development_build_notice_present(self) -> None:
        notice = self.page.findChild(QWidget, "dev_build_notice")
        self.assertIsNotNone(notice)
        self.assertIn("Local development build", notice.text())

    def test_no_fabricated_metrics_widgets(self) -> None:
        # WB1-M02: the only permitted QPushButton is the contract-required
        # "Refresh status" diagnostics action; no progress bars, checkboxes
        # or other metrics/operational widgets may appear.
        buttons = self.page.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].objectName(), "dashboard_refresh_button")
        self.assertEqual(self.page.findChildren(QProgressBar), [])
        self.assertEqual(self.page.findChildren(QCheckBox), [])


class SystemStatusTests(unittest.TestCase):
    """AC-007: truthful read-only runtime facts, nothing else."""

    def setUp(self) -> None:
        self.page = SystemStatusPage()

    def tearDown(self) -> None:
        self.page.deleteLater()

    def test_shows_all_required_facts(self) -> None:
        facts = collect_runtime_facts()
        names = tuple(name for name, _ in facts)
        self.assertEqual(
            names,
            (
                "Workbench version",
                "Python version",
                "PySide6 version",
                "Qt runtime version",
                "Operating system",
                "Architecture",
            ),
        )
        for row, (_, value) in enumerate(facts):
            label = self.page.findChild(QWidget, f"status_value_{row}")
            self.assertIsNotNone(label)
            self.assertEqual(label.text(), value)
            self.assertTrue(value.strip())

    def test_facts_match_the_real_environment(self) -> None:
        facts = dict(collect_runtime_facts())
        self.assertEqual(facts["Workbench version"], APP_VERSION)
        self.assertEqual(facts["Python version"], platform.python_version())
        self.assertEqual(facts["PySide6 version"], metadata.version("PySide6"))
        self.assertEqual(facts["Qt runtime version"], qVersion())
        self.assertEqual(facts["Operating system"], platform.system())
        self.assertEqual(facts["Architecture"], platform.machine())

    def test_collects_no_machine_identifiers(self) -> None:
        joined = " ".join(value for _, value in collect_runtime_facts()).lower()
        for forbidden in ("hostname", "user", "machine-id", "serial", "uuid", "ip "):
            self.assertNotIn(forbidden, joined)

    def test_page_states_no_network_and_has_no_controls(self) -> None:
        note = self.page.findChild(QWidget, "status_note")
        self.assertIsNotNone(note)
        self.assertIn("no network", note.text().lower())
        # WB1-M02 section 2.2 requires exactly one functional action: the
        # "Refresh status" diagnostics button. No other control is allowed.
        buttons = self.page.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].objectName(), "system_status_refresh_button")
        self.assertEqual(buttons[0].text(), "Refresh status")


class DashboardDiagnosticsTests(unittest.TestCase):
    """WB1-M02 AC-007: health summary, derived counts, timestamp, Refresh."""

    def setUp(self) -> None:
        self.snapshot = make_diagnostics_snapshot(
            (
                CheckStatus.PASS,
                CheckStatus.PASS,
                CheckStatus.UNKNOWN,
                CheckStatus.FAIL,
                CheckStatus.PASS,
            )
        )
        self.collector = FakeDiagnosticsCollector([self.snapshot])
        self.page = DashboardPage(collector=self.collector)

    def tearDown(self) -> None:
        self.page.deleteLater()

    def _label(self, name: str) -> QWidget:
        label = self.page.findChild(QWidget, name)
        self.assertIsNotNone(label, name)
        return label

    def test_health_summary_is_derived_from_the_snapshot(self) -> None:
        self.assertEqual(
            self._label("runtime_health_overall").text(),
            "Overall state: NOT READY",
        )
        self.assertEqual(
            self._label("runtime_health_counts").text(),
            "PASS: 3, UNKNOWN: 1, FAIL: 1",
        )
        self.assertEqual(
            self._label("runtime_health_checked_at").text(),
            f"Last local check: {format_checked_at(self.snapshot.checked_at)}",
        )

    def test_counts_are_derived_not_hardcoded(self) -> None:
        other = make_diagnostics_snapshot((CheckStatus.UNKNOWN,) * 5)
        page = DashboardPage(collector=FakeDiagnosticsCollector([other]))
        self.addCleanup(page.deleteLater)
        counts = page.findChild(QWidget, "runtime_health_counts")
        self.assertIsNotNone(counts)
        self.assertEqual(counts.text(), "PASS: 0, UNKNOWN: 5, FAIL: 0")
        overall = page.findChild(QWidget, "runtime_health_overall")
        self.assertIsNotNone(overall)
        self.assertEqual(overall.text(), "Overall state: DEGRADED")

    def test_disclaimer_separates_health_from_capability_readiness(self) -> None:
        text = self._label("runtime_health_disclaimer").text().lower()
        for phrase in (
            "not product capability readiness",
            "trading readiness",
            "broker connectivity",
            "release approval",
        ):
            self.assertIn(phrase, text)

    def test_refresh_button_reruns_diagnostics_and_updates_display(self) -> None:
        healthy = make_diagnostics_snapshot(
            (CheckStatus.PASS,) * 5,
            checked_at=datetime(2026, 12, 4, 8, 0, 0, tzinfo=timezone.utc),
        )
        self.collector.snapshots.append(healthy)
        button = self.page.findChild(QPushButton, "dashboard_refresh_button")
        self.assertIsNotNone(button)
        button.click()
        QApplication.processEvents()
        self.assertEqual(self.collector.calls, 2)
        self.assertEqual(
            self._label("runtime_health_overall").text(),
            "Overall state: HEALTHY",
        )
        self.assertEqual(
            self._label("runtime_health_counts").text(),
            "PASS: 5, UNKNOWN: 0, FAIL: 0",
        )
        self.assertEqual(
            self._label("runtime_health_checked_at").text(),
            f"Last local check: {format_checked_at(healthy.checked_at)}",
        )

    def test_refresh_button_is_enabled_and_keyboard_accessible(self) -> None:
        buttons = self.page.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        button = buttons[0]
        self.assertTrue(button.isEnabled())
        self.assertNotEqual(button.focusPolicy(), Qt.FocusPolicy.NoFocus)

    def test_no_progress_indicators_exist(self) -> None:
        self.assertEqual(self.page.findChildren(QProgressBar), [])

    def test_capability_cards_remain_visible_with_injected_collector(self) -> None:
        for capability in CAPABILITIES:
            label = self.page.findChild(
                QWidget, f"capability_status_{capability.capability_id}"
            )
            self.assertIsNotNone(label, capability.capability_id)
            self.assertEqual(label.text(), "NOT IMPLEMENTED")

    def test_real_collector_produces_a_structurally_truthful_summary(self) -> None:
        page = DashboardPage()
        self.addCleanup(page.deleteLater)
        counts = page.findChild(QWidget, "runtime_health_counts")
        self.assertIsNotNone(counts)
        parts = dict(
            (part.split(":")[0].strip(), int(part.split(":")[1]))
            for part in counts.text().split(",")
        )
        self.assertEqual(sum(parts.values()), len(CHECK_IDS))
        overall = page.findChild(QWidget, "runtime_health_overall")
        self.assertIsNotNone(overall)
        self.assertIn(
            overall.text(),
            (
                "Overall state: HEALTHY",
                "Overall state: DEGRADED",
                "Overall state: NOT READY",
                "Overall state: UNAVAILABLE",
            ),
        )
        checked = page.findChild(QWidget, "runtime_health_checked_at")
        self.assertIsNotNone(checked)
        self.assertRegex(
            checked.text(),
            r"Last local check: \d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}",
        )


class SystemStatusDiagnosticsTests(unittest.TestCase):
    """WB1-M02 AC-008: facts preserved + full diagnostics display."""

    def setUp(self) -> None:
        self.snapshot = make_diagnostics_snapshot(
            (
                CheckStatus.PASS,
                CheckStatus.FAIL,
                CheckStatus.UNKNOWN,
                CheckStatus.PASS,
                CheckStatus.PASS,
            )
        )
        self.collector = FakeDiagnosticsCollector([self.snapshot])
        self.page = SystemStatusPage(collector=self.collector)

    def tearDown(self) -> None:
        self.page.deleteLater()

    def test_required_facts_are_preserved(self) -> None:
        for row in range(6):
            label = self.page.findChild(QWidget, f"status_value_{row}")
            self.assertIsNotNone(label, row)
            self.assertTrue(label.text().strip())

    def test_every_check_renders_id_state_label_and_detail(self) -> None:
        for index, check in enumerate(self.snapshot.checks):
            state = self.page.findChild(QWidget, f"diagnostics_state_{index}")
            check_id = self.page.findChild(QWidget, f"diagnostics_id_{index}")
            label_text = self.page.findChild(QWidget, f"diagnostics_label_{index}")
            detail = self.page.findChild(QWidget, f"diagnostics_detail_{index}")
            self.assertIsNotNone(state, index)
            self.assertIsNotNone(check_id, index)
            self.assertIsNotNone(label_text, index)
            self.assertIsNotNone(detail, index)
            self.assertEqual(state.text(), check.status.value)
            self.assertEqual(check_id.text(), check.check_id)
            self.assertEqual(label_text.text(), check.label)
            self.assertEqual(detail.text(), check.detail)
        blocks = [
            widget
            for widget in self.page.findChildren(QWidget)
            if widget.objectName().startswith("diagnostics_check_")
        ]
        self.assertEqual(len(blocks), len(self.snapshot.checks))

    def test_overall_state_and_timestamp(self) -> None:
        overall = self.page.findChild(QWidget, "diagnostics_overall")
        checked = self.page.findChild(QWidget, "diagnostics_checked_at")
        self.assertIsNotNone(overall)
        self.assertIsNotNone(checked)
        self.assertEqual(overall.text(), "Overall state: NOT READY")
        self.assertEqual(
            checked.text(),
            f"Last local check: {format_checked_at(self.snapshot.checked_at)}",
        )

    def test_refresh_rebuilds_rows_from_the_new_snapshot_only(self) -> None:
        shorter = DiagnosticsSnapshot(
            self.snapshot.checks[:3],
            datetime(2026, 12, 4, 9, 0, 0, tzinfo=timezone.utc),
        )
        self.collector.snapshots.append(shorter)
        button = self.page.findChild(QPushButton, "system_status_refresh_button")
        self.assertIsNotNone(button)
        button.click()
        QApplication.processEvents()
        self.assertEqual(self.collector.calls, 2)
        blocks = [
            widget
            for widget in self.page.findChildren(QWidget)
            if widget.objectName().startswith("diagnostics_check_")
        ]
        self.assertEqual(len(blocks), 3)  # replaced, not accumulated
        self.assertIsNone(self.page.findChild(QWidget, "diagnostics_state_3"))
        first_state = self.page.findChild(QWidget, "diagnostics_state_0")
        self.assertIsNotNone(first_state)
        self.assertEqual(first_state.text(), CheckStatus.PASS.value)

    def test_no_thread_or_progress_objects_and_single_action(self) -> None:
        self.assertEqual(self.page.findChildren(QThread), [])
        self.assertEqual(self.page.findChildren(QProgressBar), [])
        buttons = self.page.findChildren(QPushButton)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].objectName(), "system_status_refresh_button")


class DiagnosticsFailureTests(unittest.TestCase):
    """WB1-M02 AC-010: failures never crash and never appear as PASS."""

    def test_dashboard_exception_renders_explicit_unavailable(self) -> None:
        page = DashboardPage(
            collector=FakeDiagnosticsCollector(
                [make_diagnostics_snapshot((CheckStatus.PASS,) * 5)],
                fail_first=True,
            )
        )
        self.addCleanup(page.deleteLater)
        overall = page.findChild(QWidget, "runtime_health_overall")
        counts = page.findChild(QWidget, "runtime_health_counts")
        error = page.findChild(QWidget, "runtime_health_error")
        checked = page.findChild(QWidget, "runtime_health_checked_at")
        self.assertIsNotNone(overall)
        self.assertEqual(overall.text(), "Overall state: UNAVAILABLE")
        self.assertEqual(counts.text(), "no checks completed")
        self.assertNotIn("PASS", counts.text())
        self.assertEqual(checked.text(), "Last local check: unavailable")
        self.assertIsNotNone(error)
        self.assertFalse(error.isHidden())
        self.assertIn("RuntimeError", error.text())

    def test_system_status_exception_renders_explicit_unavailable(self) -> None:
        page = SystemStatusPage(
            collector=FakeDiagnosticsCollector(
                [make_diagnostics_snapshot((CheckStatus.PASS,) * 5)],
                fail_first=True,
            )
        )
        self.addCleanup(page.deleteLater)
        overall = page.findChild(QWidget, "diagnostics_overall")
        error = page.findChild(QWidget, "diagnostics_error")
        checked = page.findChild(QWidget, "diagnostics_checked_at")
        self.assertIsNotNone(overall)
        self.assertEqual(overall.text(), "Overall state: UNAVAILABLE")
        self.assertEqual(checked.text(), "Last local check: unavailable")
        self.assertIsNotNone(error)
        self.assertFalse(error.isHidden())
        self.assertIn("RuntimeError", error.text())
        states = [
            widget
            for widget in page.findChildren(QWidget)
            if widget.objectName().startswith("diagnostics_state_")
        ]
        self.assertEqual(states, [])  # no check may claim any state, let alone PASS

    def test_failed_checks_render_not_ready(self) -> None:
        snapshot = make_diagnostics_snapshot(
            (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL, CheckStatus.PASS, CheckStatus.PASS)
        )
        page = SystemStatusPage(collector=FakeDiagnosticsCollector([snapshot]))
        self.addCleanup(page.deleteLater)
        overall = page.findChild(QWidget, "diagnostics_overall")
        self.assertEqual(overall.text(), "Overall state: NOT READY")
        failed = page.findChild(QWidget, "diagnostics_state_2")
        self.assertEqual(failed.text(), CheckStatus.FAIL.value)

    def test_refresh_recovers_after_a_collector_failure(self) -> None:
        healthy = make_diagnostics_snapshot(
            (CheckStatus.PASS,) * 5,
            checked_at=datetime(2026, 12, 4, 10, 0, 0, tzinfo=timezone.utc),
        )
        dashboard = DashboardPage(
            collector=FakeDiagnosticsCollector([healthy], fail_first=True)
        )
        self.addCleanup(dashboard.deleteLater)
        self.assertEqual(
            dashboard.findChild(QWidget, "runtime_health_overall").text(),
            "Overall state: UNAVAILABLE",
        )
        dashboard.findChild(QPushButton, "dashboard_refresh_button").click()
        QApplication.processEvents()
        self.assertEqual(
            dashboard.findChild(QWidget, "runtime_health_overall").text(),
            "Overall state: HEALTHY",
        )
        error = dashboard.findChild(QWidget, "runtime_health_error")
        self.assertTrue(error.isHidden())
        status = SystemStatusPage(
            collector=FakeDiagnosticsCollector([healthy], fail_first=True)
        )
        self.addCleanup(status.deleteLater)
        status.findChild(QPushButton, "system_status_refresh_button").click()
        QApplication.processEvents()
        self.assertEqual(
            status.findChild(QWidget, "diagnostics_overall").text(),
            "Overall state: HEALTHY",
        )


class DiagnosticsMinimumSizeTests(unittest.TestCase):
    """WB1-M02 section 2.3: both pages readable at 1024x640; scrolling allowed."""

    def test_pages_scroll_vertically_and_never_horizontally(self) -> None:
        window = WorkbenchMainWindow()
        self.addCleanup(window.close)
        self.addCleanup(window.deleteLater)
        window.resize(MINIMUM_WINDOW_SIZE)
        window.show()
        QApplication.processEvents()
        stack = window.findChild(QStackedWidget, "page_stack")
        sidebar = window.findChild(QListWidget, "navigation_list")
        self.assertIsNotNone(stack)
        self.assertIsNotNone(sidebar)
        for row in (0, 1, 9):  # Dashboard, Job Center (M03) and System Status
            # A hidden stacked page is not laid out; navigate to it exactly
            # like the routing tests do, then let the layout settle.
            sidebar.setCurrentRow(row)
            QApplication.processEvents()
            QApplication.processEvents()
            page = stack.widget(row)
            scroll = page.findChild(QScrollArea)
            self.assertIsNotNone(scroll, row)
            self.assertEqual(
                scroll.horizontalScrollBarPolicy(),
                Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
                row,
            )
            self.assertEqual(
                scroll.verticalScrollBarPolicy(),
                Qt.ScrollBarPolicy.ScrollBarAsNeeded,
                row,
            )
            content = scroll.widget()
            self.assertIsNotNone(content)
            self.assertLessEqual(content.width(), scroll.viewport().width() + 1)


class ApplicationFactoryTests(unittest.TestCase):
    """AC-002 support: entry-point factories exist without import side effects."""

    def test_factory_functions_are_callable(self) -> None:
        import quantforge_workbench.app as app_module

        self.assertTrue(callable(app_module.create_application))
        self.assertTrue(callable(app_module.create_main_window))
        self.assertTrue(callable(app_module.run))
        self.assertTrue(callable(app_module.main))

    def test_create_main_window_returns_a_hidden_window(self) -> None:
        import quantforge_workbench.app as app_module

        window = app_module.create_main_window()
        self.addCleanup(window.deleteLater)
        self.assertFalse(window.isVisible())
        self.assertEqual(window.windowTitle(), "QUANTFORGE Workbench")


if __name__ == "__main__":
    unittest.main()
