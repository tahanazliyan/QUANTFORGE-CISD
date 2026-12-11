"""Main application window: persistent sidebar navigation + page stack.

Implements Mission WB1-M01 section 2.1: one ``QMainWindow`` titled
"QUANTFORGE Workbench", minimum size 1024x640, initial size 1280x800, a
persistent left navigation sidebar (a ``QListWidget``, fully keyboard
operable with a visible selected state and a readable focus indication) and
a central ``QStackedWidget`` page host. The navigation entries come
from :mod:`quantforge_workbench.ui.navigation` (ten entries since
Mission WB1-M03 section 2.1: Job Center inserted immediately after
Dashboard); the styling is a restrained
dark-neutral Qt stylesheet with a muted blue accent. Native system fonts
are used and there are no external images, fonts or decorative assets.

Mission WB1-M03 section 4 adds the Job Center close guard: while a
diagnostics run is active the window rejects/defers closing with a clear
operator message — the running ``QThread`` is never destroyed or
force-terminated, and closing becomes possible again only after the
bounded task finishes and thread cleanup is confirmed.

Correction WB1-M01-CR02 (Windows navigation label clipping): the default
``QListWidget`` item painting renders every label on a single line and
clips it when it does not fit the available width. On the owner's Windows
10 host the label "Engineering & Repository Management" needed 420 px of
single-line width against ~280 px available (owner-reported unittest
failure): the CR01 single-line width assumption did not transfer to the
Windows font metrics. The navigation list now renders its labels through
:class:`NavigationLabelDelegate`, which paints the complete label with
genuine word wrapping inside the item rectangle, and the uniform row
height is computed once from the live system font metrics
(:func:`navigation_row_height`): the wrapped height of the longest label
plus vertical padding, floored at the CR01 usability minimum. The labels,
their order, the palette, keyboard navigation, the focus indication and
every CR01 geometry guarantee (no vertical QSS item padding, no
overlapping rows, no selected-state bleed, no horizontal scrollbar) are
unchanged; the mandated 300 px sidebar width is preserved.
"""

from __future__ import annotations

from PySide6.QtCore import QModelIndex, QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QStackedWidget,
    QStyle,
    QStyleOptionViewItem,
    QStyledItemDelegate,
    QVBoxLayout,
    QWidget,
)

from .. import APP_NAME, APP_VERSION
from ..domain.capability_registry import get_capability
from ..job_controller import JobController
from .navigation import NAV_ITEMS, NavItem
from .pages.dashboard_page import DashboardPage
from .pages.job_center_page import JobCenterPage
from .pages.module_placeholder_page import ModulePlaceholderPage
from .pages.system_status_page import SystemStatusPage

#: Operator message shown when a close is rejected because a Job Center
#: run is still active (Mission WB1-M03 section 4).
JOB_CLOSE_GUARD_MESSAGE = (
    "Job Center: a diagnostics run is still active — wait for it to "
    "finish before closing."
)

#: Mission WB1-M01 section 2.1: minimum window size.
MINIMUM_WINDOW_SIZE = QSize(1024, 640)

#: Mission WB1-M01 section 2.1: initial window size (approximately 1280x800).
INITIAL_WINDOW_SIZE = QSize(1280, 800)

#: Sidebar column width in pixels (Mission WB1-M01 section 2.1).
#: CR02 preserves the 300 px width: no implementation evidence showed a
#: different width to be necessary — the clipping defect is resolved by
#: genuine word wrapping plus a font-metrics-driven row height, not by
#: widening the sidebar, shrinking the font or shortening labels.
SIDEBAR_WIDTH = 300

#: Navigation row geometry contract (Mission WB1-M01-CR01 + CR02).
#:
#: The uniform row height is computed once at construction from the live
#: system font metrics (:func:`navigation_row_height`): the wrapped height
#: of the longest navigation label plus vertical padding, floored at
#: ``NAV_ROW_HEIGHT_MIN`` (the CR01 usability floor, which also keeps the
#: appearance on typical narrow-font platforms identical to package -002).
#: All rows share this single height, so rows can never overlap and
#: the selected state always has room for its fill and accent bar.
#:
#: The stylesheet must NOT use vertical ``::item`` padding: QSS vertical
#: padding is applied to the painted item/selection rect but not to the
#: view's row pitch, which desynchronises geometry from rendering and made
#: the selected background bleed into adjacent rows (the CR01 defect).
#: With explicit size hints, no vertical padding and delegate-painted
#: rows, the painted selection rect equals the item's visual rect exactly.
NAV_ROW_HEIGHT_MIN = 40
NAV_ROW_SPACING = 2
NAV_LABEL_INDENT_PX = 16
NAV_RIGHT_MARGIN_PX = 10
NAV_ROW_V_PAD_PX = 4
NAV_ROW_ACCENT_BAR_PX = 3

#: Each navigation item rect is inset ~2 px per side inside the 300 px
#: sidebar (pre-existing Qt/stylesheet box behaviour, identical in package
#: -002), and the stylesheet's focus border can shrink the item viewport
#: by another 2 px on a real desktop. Reserving 4 px per side covers both
#: effects with margin, so ``NAV_TEXT_WIDTH`` is never wider than the text
#: area the delegate actually paints into — the wrapping computation can
#: then never underestimate the wrapped line count on any platform.
NAV_ITEM_SIDE_INSET_PX = 4

#: Width genuinely available for navigation label text inside a row —
#: the conservative width the wrapping computation and the CR02
#: regression tests use: 300 - 2x4 - 16 - 10 = 266 px.
NAV_TEXT_WIDTH = (
    SIDEBAR_WIDTH
    - 2 * NAV_ITEM_SIDE_INSET_PX
    - NAV_LABEL_INDENT_PX
    - NAV_RIGHT_MARGIN_PX
)

#: Row colours painted by :class:`NavigationLabelDelegate`; identical to
#: the former QSS ``::item`` rules (CR01 palette contract — CR02 keeps the
#: exact colours). The stylesheet keeps no ``::item`` rules at all.
NAV_ROW_HOVER_BG = QColor("#262b32")
NAV_ROW_SELECTED_BG = QColor("#2e3d4d")
NAV_ROW_ACCENT = QColor("#6f9ec9")
NAV_ROW_TEXT = QColor("#c8ccd3")
NAV_ROW_SELECTED_TEXT = QColor("#ffffff")


def wrapped_navigation_line_count(
    label: str, font: QFont, text_width: int = NAV_TEXT_WIDTH
) -> int:
    """Number of word-wrapped lines ``label`` occupies at ``text_width``.

    Uses the real ``QFontMetrics`` word-wrap layout — the same computation
    the delegate rendering and the CR02 regression tests rely on — so the
    UI and its tests can never drift apart. Mnemonic flags are
    deliberately NOT set: the mandated labels contain literal '&'
    characters (for example "Engineering & Repository Management") that
    must render exactly as written.
    """
    metrics = QFontMetrics(font)
    line_height = metrics.height()
    if line_height <= 0 or text_width <= 0:
        return 1
    bounding = metrics.boundingRect(
        QRect(0, 0, text_width, 10000), Qt.TextFlag.TextWordWrap, label
    )
    return max(1, round(bounding.height() / line_height))


def navigation_row_height(font: QFont, text_width: int = NAV_TEXT_WIDTH) -> int:
    """Uniform navigation row height for the given font (CR02).

    The tallest wrapped label (worst case across all mandated
    labels) plus vertical padding, floored at ``NAV_ROW_HEIGHT_MIN``.
    Computed from the live system font metrics, so every platform's font
    — narrow Linux defaults or the wider Windows metrics that exposed the
    CR02 defect — yields rows that fit their wrapped labels.
    """
    line_height = QFontMetrics(font).height()
    worst_lines = max(
        wrapped_navigation_line_count(item.label, font, text_width)
        for item in NAV_ITEMS
    )
    needed = worst_lines * line_height + 2 * NAV_ROW_V_PAD_PX
    return max(NAV_ROW_HEIGHT_MIN, needed)


class NavigationLabelDelegate(QStyledItemDelegate):
    """Renders navigation labels with genuine word wrapping (CR02).

    The default ``QListWidget`` painting draws each label as a single line
    and clips it when it exceeds the available width — the CR02 defect on
    Windows font metrics ("Engineering & Repository Management" needed
    420 px against ~280 px available). This delegate instead paints the
    complete label word-wrapped inside the item rectangle and paints the
    row explicitly (selection fill, accent bar, hover and text colours as
    module constants), so that:

    * the full, unmodified, unabbreviated label always renders — never
      elided, never clipped (the row height is computed to fit the worst
      wrapped case for the live font metrics);
    * the painted selection/background rect equals the item's visual rect
      exactly (CR01 guarantee — rows cannot overlap or bleed);
    * rendering is style-engine independent: identical behaviour on every
      platform style, driven only by font metrics and explicit colours.
    """

    def __init__(self, row_height: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._row_height = row_height

    def sizeHint(
        self, option: QStyleOptionViewItem, index: QModelIndex
    ) -> QSize:
        """Uniform row height; the 0 width lets the item fill the viewport.

        An explicit pixel width could exceed the item viewport (item rects
        are inset within the sidebar and the focus state can narrow the
        viewport) and trigger a horizontal scrollbar — the CR01 lesson,
        preserved here.
        """
        return QSize(0, self._row_height)

    def paint(
        self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex
    ) -> None:
        rect = option.rect
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        painter.save()
        if selected:
            painter.fillRect(rect, NAV_ROW_SELECTED_BG)
            painter.fillRect(
                QRect(rect.left(), rect.top(), NAV_ROW_ACCENT_BAR_PX, rect.height()),
                NAV_ROW_ACCENT,
            )
        elif option.state & QStyle.StateFlag.State_MouseOver:
            painter.fillRect(rect, NAV_ROW_HOVER_BG)
        text_rect = QRect(
            rect.left() + NAV_LABEL_INDENT_PX,
            rect.top(),
            rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX,
            rect.height(),
        )
        painter.setPen(NAV_ROW_SELECTED_TEXT if selected else NAV_ROW_TEXT)
        text = index.data(Qt.ItemDataRole.DisplayRole)
        if text:
            flags = (
                Qt.AlignmentFlag.AlignLeft.value
                | Qt.AlignmentFlag.AlignVCenter.value
                | Qt.TextFlag.TextWordWrap.value
            )
            painter.drawText(text_rect, flags, str(text))
        painter.restore()


#: Restrained dark-neutral palette with a muted blue accent; native system
#: fonts, no external assets (Mission WB1-M01 section 2.1). CR02: the
#: stylesheet keeps NO ``::item`` rules — row backgrounds, the selection
#: accent bar and the wrapped label text are painted by
#: :class:`NavigationLabelDelegate` from explicit constants (CR01 forbids
#: QSS vertical item padding; CR02 requires delegate-driven word wrap).
_APP_STYLE_SHEET = """
QMainWindow, QWidget#central_area {
    background-color: #23262b;
}
QLabel {
    color: #e8eaed;
    background: transparent;
}
QLabel#page_heading {
    font-size: 20px;
    font-weight: 600;
    color: #f2f4f7;
}
QLabel#dashboard_identity {
    color: #aab2bd;
}
QLabel#section_label {
    color: #8f98a3;
    font-size: 11px;
    font-weight: 600;
}
QLabel[role="status"] {
    color: #c3cad3;
    font-weight: 600;
}
QLabel#dev_build_notice,
QLabel#status_note {
    color: #98a0aa;
}
QFrame[card="true"] {
    background-color: #2a2e34;
    border: 1px solid #3a3f47;
    border-radius: 6px;
}
QFrame#stage_card {
    border-left: 3px solid #c9973f;
}
QWidget#navigation_sidebar {
    background-color: #1e2126;
    border-right: 1px solid #33373d;
}
QLabel#sidebar_brand {
    color: #f2f4f7;
    font-size: 15px;
    font-weight: 600;
}
QLabel#sidebar_brand_sub {
    color: #8f98a3;
    font-size: 11px;
}
QListWidget#navigation_list {
    background-color: #1e2126;
    border: none;
}
QListWidget#navigation_list:focus {
    border-left: 2px solid #6f9ec9;
}
"""


class WorkbenchMainWindow(QMainWindow):
    """The single main window of the QUANTFORGE Workbench shell."""

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        job_controller: JobController | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(MINIMUM_WINDOW_SIZE)
        self.resize(INITIAL_WINDOW_SIZE)
        self.setStyleSheet(_APP_STYLE_SHEET)

        #: GUI-thread-owned job lifecycle + session-only history
        #: (Mission WB1-M03 section 4). The optional injection is a test
        #: seam; production uses the fixed PRODUCTION_JOBS registry.
        self.job_controller = (
            job_controller if job_controller is not None else JobController(self)
        )

        central = QWidget(self)
        central.setObjectName("central_area")
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.navigation_list = self._build_navigation_list()
        sidebar = self._build_sidebar()
        self.page_stack = self._build_page_stack()

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.page_stack, 1)
        self.setCentralWidget(central)

        self.navigation_list.currentRowChanged.connect(self._on_navigation_row_changed)
        self.navigation_list.setCurrentRow(0)

    # -- construction helpers -------------------------------------------------

    def _build_sidebar(self) -> QWidget:
        """Persistent left column: compact brand header + navigation list."""
        sidebar = QWidget(self)
        sidebar.setObjectName("navigation_sidebar")
        sidebar.setFixedWidth(SIDEBAR_WIDTH)
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)

        header = QWidget(sidebar)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(16, 14, 16, 10)
        header_layout.setSpacing(2)
        brand = QLabel(APP_NAME)
        brand.setObjectName("sidebar_brand")
        brand_sub = QLabel(f"version {APP_VERSION} - local development build")
        brand_sub.setObjectName("sidebar_brand_sub")
        brand_sub.setWordWrap(True)
        header_layout.addWidget(brand)
        header_layout.addWidget(brand_sub)

        column.addWidget(header)
        column.addWidget(self.navigation_list, 1)
        return sidebar

    def _build_navigation_list(self) -> QListWidget:
        """The mandated navigation entries, in order (M01 §2.2 + M03 §2.1).

        Row geometry is computed from the live system font metrics (CR02):
        every row receives the same height — the wrapped height of the
        longest label plus padding, floored at ``NAV_ROW_HEIGHT_MIN`` — so
        long labels word-wrap inside their own row under every platform's
        font metrics instead of being clipped or elided.
        """
        navigation = QListWidget(self)
        navigation.setObjectName("navigation_list")
        navigation.setFrameShape(QFrame.Shape.NoFrame)
        navigation.setSpacing(NAV_ROW_SPACING)
        navigation.setAccessibleName("Workbench navigation")
        row_height = navigation_row_height(navigation.font())
        navigation.setItemDelegate(NavigationLabelDelegate(row_height, navigation))
        for item in NAV_ITEMS:
            list_item = QListWidgetItem(item.label, navigation)
            list_item.setData(Qt.ItemDataRole.UserRole, item.nav_id)
            list_item.setData(Qt.ItemDataRole.UserRole + 1, item.kind)
            # Explicit, uniform row height (CR01/CR02): the painted
            # selection/background rect equals this rect exactly, so the
            # selected state can never bleed into an adjacent row. The
            # width component is 0 so the item takes the viewport width
            # (an explicit pixel width could exceed the viewport by the
            # focus border and trigger a horizontal scrollbar).
            list_item.setSizeHint(QSize(0, row_height))
        return navigation

    def _build_page_stack(self) -> QStackedWidget:
        """Central page host: one page per navigation entry, in the same order."""
        stack = QStackedWidget(self)
        stack.setObjectName("page_stack")
        for item in NAV_ITEMS:
            if item.kind == "job_center":
                stack.addWidget(
                    JobCenterPage(controller=self.job_controller)
                )
            else:
                stack.addWidget(self._build_page(item))
        return stack

    @staticmethod
    def _build_page(item: NavItem) -> QWidget:
        """Construct the page belonging to one navigation entry."""
        if item.kind == "dashboard":
            return DashboardPage()
        if item.kind == "capability":
            return ModulePlaceholderPage(get_capability(item.nav_id))
        if item.kind == "system_status":
            return SystemStatusPage()
        raise ValueError(f"Unknown navigation kind: {item.kind!r}")

    # -- behavior -------------------------------------------------------------

    def _on_navigation_row_changed(self, row: int) -> None:
        """Show the page that belongs to the selected navigation entry."""
        if 0 <= row < self.page_stack.count():
            self.page_stack.setCurrentIndex(row)

    # -- Mission WB1-M03 section 4: close guard -------------------------------

    def closeEvent(self, event) -> None:  # noqa: N802 — Qt override
        """Reject/defer closing while a Job Center run is active.

        The running ``QThread`` is never destroyed and never
        force-terminated (``QThread.terminate()`` is not used anywhere
        in this codebase). The close event is ignored and the operator
        gets a clear message; closing becomes possible again only after
        the bounded task finishes and the controller's thread cleanup —
        connected to the real ``QThread.finished`` signal — has
        completed.
        """
        if self.job_controller.is_active():
            event.ignore()
            self.statusBar().showMessage(JOB_CLOSE_GUARD_MESSAGE, 8000)
            return
        super().closeEvent(event)
