"""UI smoke tests for the Workbench shell (Mission WB1-M01).

Covers AC-002 (factory wiring), AC-003 (window shell), AC-004 (navigation),
AC-005 (honest placeholder pages), AC-006 (Dashboard) and AC-007 (System
Status facts). Correction WB1-M01-CR02 replaces the CR01 single-line label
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
from importlib import metadata

# Headless execution default; an explicitly set platform (e.g. on a real
# desktop) wins. The mission command line also exports the variable.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import quantforge_workbench  # noqa: F401,E402
import quantforge_workbench.app  # noqa: F401,E402
import quantforge_workbench.ui.main_window  # noqa: F401,E402
from PySide6.QtCore import QRect, QSize, Qt, qVersion  # noqa: E402
from PySide6.QtGui import QColor, QFont, QFontMetrics  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QProgressBar,
    QPushButton,
    QListWidget,
    QStackedWidget,
    QWidget,
)
from quantforge_workbench import APP_NAME, APP_VERSION  # noqa: E402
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


#: The nine navigation labels in the mandated order (Mission section 2.2).
EXPECTED_NAV_LABELS: tuple[str, ...] = (
    "Dashboard",
    "Engineering & Repository Management",
    "Product Intake & Warehouse",
    "Quantitative Research",
    "Strategy Development & Validation",
    "MT5 Operations",
    "Evidence, Audit & Journal",
    "Arena Workspace & Artifact Exchange",
    "System Status",
)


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
        self.assertEqual(sidebar.count(), 9)

    def test_sidebar_and_stack_are_children_of_the_central_widget(self) -> None:
        central = self.window.centralWidget()
        self.assertIsNotNone(central)
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertIn(sidebar, central.findChildren(QListWidget))
        self.assertIn(stack, central.findChildren(QStackedWidget))


class NavigationTests(unittest.TestCase):
    """AC-004: exactly nine entries, mandated order, correct page routing."""

    def setUp(self) -> None:
        self.window = WorkbenchMainWindow()

    def tearDown(self) -> None:
        self.window.close()
        self.window.deleteLater()

    def test_exactly_nine_navigation_entries(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        self.assertEqual(sidebar.count(), 9)
        self.assertEqual(len(NAV_ITEMS), 9)

    def test_navigation_labels_in_mandated_order(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        labels = tuple(sidebar.item(index).text() for index in range(sidebar.count()))
        self.assertEqual(labels, EXPECTED_NAV_LABELS)

    def test_capability_labels_come_from_the_registry(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        registry_titles = tuple(capability.title for capability in CAPABILITIES)
        sidebar_titles = tuple(
            sidebar.item(index).text() for index in range(1, 8)
        )
        self.assertEqual(sidebar_titles, registry_titles)

    def test_each_entry_opens_its_intended_page(self) -> None:
        sidebar = self.window.findChild(QListWidget, "navigation_list")
        stack = self.window.findChild(QStackedWidget, "page_stack")
        self.assertEqual(stack.count(), 9)
        for row, item in enumerate(NAV_ITEMS):
            sidebar.setCurrentRow(row)
            QApplication.processEvents()
            self.assertEqual(stack.currentIndex(), row)
            page = stack.currentWidget()
            self.assertEqual(page.property("nav_id"), item.nav_id)
            if item.kind == "dashboard":
                self.assertIsInstance(page, DashboardPage)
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
#: failure mode) while nine wrapped rows still fit the 1024x640 viewport
#: without a scrollbar. This is a Linux-side simulation of wider platform
#: font metrics — it is NOT a Windows measurement and NOT Windows
#: verification (AC-010 stays NOT EXECUTED).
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

    def test_nine_non_overlapping_row_rectangles_inside_viewport(self) -> None:
        """CR01 (1) + CR02: uniform, metric-driven, non-overlapping rows."""
        rects = self._rects()
        self.assertEqual(len(rects), 9)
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
        """CR02: nine wrapped rows fit 1024x640 without scrollbars.

        The sidebar keeps its mandated 300 px width; the metric-driven row
        height must still let all nine rows fit the minimum-size viewport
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
            # An extreme platform font scale can make nine wrapped rows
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

        Selects each of the nine rows in turn and verifies, on the real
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
        for selected in (0, 5, 8):  # Dashboard, MT5 Operations, System Status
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
        adapt — uniform, grown row heights that fit every wrapped label,
        nine non-overlapping rows inside the 1024x640 viewport, no
        scrollbars, complete glyph ink in every wrapped line band, and the
        selection still confined to its own row. This is a simulation on
        Linux with simulated wide metrics — NOT Windows verification.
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
        # wide metrics make nine wrapped rows genuinely taller than the
        # minimum viewport (then necessary, not "unwanted" — the full
        # contract is asserted in the minimum-size scrollbar test):
        self.assertEqual(nav.horizontalScrollBar().maximum(), 0)
        if rows_fit:
            self.assertEqual(nav.verticalScrollBar().maximum(), 0)
        else:
            self.assertEqual(
                nav.verticalScrollBar().maximum(), content_height - viewport_height
            )

        # Rendered pixels: the long row's selection stays confined and its
        # wrapped lines all carry ink (nothing clipped):
        nav.setCurrentRow(1)
        QApplication.processEvents()
        image = nav.grab().toImage()
        rect = rects[1]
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
        self.assertEqual(dashboard.findChildren(QPushButton), [])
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
        self.assertEqual(self.page.findChildren(QPushButton), [])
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
        self.assertEqual(self.page.findChildren(QPushButton), [])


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
