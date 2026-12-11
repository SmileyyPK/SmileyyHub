"""Library, Discover and Updates: a scrollable list with one full-width row per module."""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout,
                               QWidget)

from .. import theme
from ..catalog import Module
from ..i18n import pick, t
from ..widgets import ClickArea, GlassPanel, KeyCap, StatusPill, SvgIcon, button, label
from . import icons
from .state import ModuleView


class ElidedLabel(QLabel):
    """One line of text that ends with … when it does not fit."""

    def __init__(self, text: str = "", parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._full = text
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setText(text)

    def setText(self, text: str) -> None:  # noqa: N802 (Qt naming)
        self._full = text
        self.setToolTip(text)
        self._elide()

    def resizeEvent(self, event) -> None:
        self._elide()
        super().resizeEvent(event)

    def _elide(self) -> None:
        super().setText(self.fontMetrics().elidedText(self._full, Qt.ElideRight, max(self.width(), 10)))


class ModuleRow(GlassPanel):
    """Icon, name, tagline, main shortcut, status and actions. Clicking the icon or name opens the details."""

    open_details = Signal(str)
    primary = Signal(str)
    settings = Signal(str)

    def __init__(self, module: Module, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent, radius=18, glow=module.hue, glow_at=(0.0, 0.5), glow_alpha=40, hover=True)
        self.module = module
        self.setMinimumHeight(92)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(18)

        self.name_area = ClickArea()
        self.name_area.setAccessibleName(module.name)
        self.name_area.clicked.connect(lambda: self.open_details.emit(module.id))
        name_layout = QHBoxLayout(self.name_area)
        name_layout.setContentsMargins(0, 0, 0, 0)
        name_layout.setSpacing(16)
        name_layout.addWidget(SvgIcon(module.icon_path, 64))
        text = QVBoxLayout()
        text.setSpacing(3)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.name = label(module.name, 17, weight=QFont.DemiBold)
        self.meta = label("", 11, theme.DIM, mono=True)
        top.addWidget(self.name)
        top.addWidget(self.meta)
        top.addStretch(1)
        text.addLayout(top)
        self.tagline = ElidedLabel(module.text_tagline())
        self.tagline.setFont(theme.sans(13))
        self.tagline.setStyleSheet(f"color: {theme.MUTED};")
        text.addWidget(self.tagline)
        name_layout.addLayout(text, 1)
        layout.addWidget(self.name_area, 1)

        first = module.shortcuts[0] if module.shortcuts else None
        self.key = KeyCap(first.keys() if first else t("shortcut.none_badge"))
        self.key.setMinimumWidth(78)
        self.key.setFixedHeight(32)
        if not first:
            # Not a key: a quiet dashed badge, and the tooltip says how the module is used instead.
            self.key.setStyleSheet(f"QLabel {{ color: {theme.DIM}; background: transparent; border: 1px dashed rgba(255, 255, 255, 0.16);"
                                   " border-radius: 8px; padding: 5px 10px; }")
            self.key.setFont(theme.sans(11))
            self.key.setToolTip(pick(module.no_shortcut))
        else:
            self.key.setToolTip(pick(first.what))
        layout.addWidget(self.key, 0, Qt.AlignVCenter)

        self.pill = StatusPill()
        policy = self.pill.sizePolicy()
        policy.setRetainSizeWhenHidden(True)  # rows stay aligned when the pill is hidden
        self.pill.setSizePolicy(policy)
        layout.addWidget(self.pill, 0, Qt.AlignVCenter)

        actions = QWidget()
        actions.setFixedWidth(176)
        actions_layout = QHBoxLayout(actions)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)
        self.action = button("", lambda: self.primary.emit(module.id))
        self.gear = QPushButton()
        self.gear.setIcon(icons.icon("gear", theme.TEXT, 16))
        self.gear.setFixedSize(38, 36)
        self.gear.setCursor(Qt.PointingHandCursor)
        self.gear.setStyleSheet(theme.ghost_style())
        self.gear.setAccessibleName(t("action.settings"))
        self.gear.setToolTip(t("action.settings"))
        self.gear.clicked.connect(lambda *_: self.settings.emit(module.id))
        actions_layout.addWidget(self.action, 1)
        actions_layout.addWidget(self.gear)
        layout.addWidget(actions)

    def update_view(self, view: ModuleView) -> None:
        self.meta.setText(view.meta())
        self.pill.set_state(*view.status())
        self.pill.setVisible(view.is_installed or view.progress is not None or not view.available)
        self.gear.setVisible(view.is_installed)
        busy = view.progress is not None
        if busy:
            text, primary = t("action.installing", percent=int(view.progress * 100)), False
        elif not view.is_installed:
            size = view.size_text()
            text, primary = (t("action.install", size=size) if size else t("action.install_plain")), True
        elif view.has_update:
            text, primary = t("action.update"), True
        elif view.running:
            text, primary = t("action.stop"), False
        else:
            text, primary = t("action.open"), True
        self.action.setText(text)
        self.action.setStyleSheet(theme.primary_style() if primary else theme.ghost_style())
        self.action.setEnabled(view.available or view.is_installed)

    def retranslate(self) -> None:
        self.tagline.setText(self.module.text_tagline())
        self.gear.setToolTip(t("action.settings"))
        if self.module.shortcuts:
            self.key.setToolTip(pick(self.module.shortcuts[0].what))
        else:
            self.key.setText(t("shortcut.none_badge"))
            self.key.setToolTip(pick(self.module.no_shortcut))


class ListPage(QWidget):
    """Header (title, subtitle, search) and the scrollable list of rows. Shared by Library, Discover and Updates."""

    open_details = Signal(str)
    primary = Signal(str)
    settings = Signal(str)
    search_changed = Signal(str)
    empty_action = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 0)
        layout.setSpacing(18)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 8, 0)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        self.title = label("", 32, weight=QFont.Bold)
        self.subtitle = label("", 14, theme.MUTED)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        header.addLayout(titles, 1)
        self.extra = QHBoxLayout()
        self.extra.setSpacing(10)
        header.addLayout(self.extra)

        search_box = GlassPanel(radius=12)
        search_box.setFixedSize(290, 44)
        search_layout = QHBoxLayout(search_box)
        search_layout.setContentsMargins(14, 0, 10, 0)
        search_layout.setSpacing(10)
        search_layout.addWidget(icons.IconLabel("search", theme.MUTED, 16))
        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.search_changed.emit)
        search_layout.addWidget(self.search, 1)
        self.search_hint = KeyCap("⌘K" if not _is_windows() else "Ctrl+K", size=10)
        self.search_hint.setStyleSheet(self.search_hint.styleSheet().replace("padding: 5px 10px", "padding: 2px 6px")
                                       .replace("color: #f5f5f6", f"color: {theme.DIM}"))
        self.search_hint.setFixedHeight(22)
        search_layout.addWidget(self.search_hint, 0, Qt.AlignVCenter)
        header.addWidget(search_box, 0, Qt.AlignBottom)
        layout.addLayout(header)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget()
        self.rows_layout = QVBoxLayout(body)
        self.rows_layout.setContentsMargins(0, 0, 8, 16)
        self.rows_layout.setSpacing(12)
        self.empty = self._empty_state()
        self.rows_layout.addWidget(self.empty)
        self._teaser_ids: list[str] = []
        self.teaser = self._teaser()
        self.rows_layout.addWidget(self.teaser)
        self.rows_layout.addStretch(1)
        self.scroll.setWidget(body)
        layout.addWidget(self.scroll, 1)
        self.rows: dict[str, ModuleRow] = {}
        self.retranslate()

    def _empty_state(self) -> GlassPanel:
        panel = GlassPanel(radius=20, glow=theme.RED, glow_at=(0.5, 0.0), glow_alpha=36)
        column = QVBoxLayout(panel)
        column.setContentsMargins(32, 40, 32, 40)
        column.setSpacing(10)
        column.setAlignment(Qt.AlignCenter)
        self.empty_title = label("", 20, weight=QFont.DemiBold)
        self.empty_text = label("", 14, theme.MUTED)
        self.empty_title.setAlignment(Qt.AlignCenter)
        self.empty_text.setAlignment(Qt.AlignCenter)
        self.empty_button = button("", self.empty_action.emit, height=40)
        column.addWidget(self.empty_title)
        column.addWidget(self.empty_text)
        column.addSpacing(8)
        column.addWidget(self.empty_button, 0, Qt.AlignCenter)
        panel.hide()
        return panel

    def _teaser(self) -> GlassPanel:
        """Below a short Library: the modules still waiting in Discover, one click away."""
        panel = GlassPanel(radius=18, glow=theme.RED, glow_at=(0.0, 0.5), glow_alpha=22)
        row = QHBoxLayout(panel)
        row.setContentsMargins(22, 18, 18, 18)
        row.setSpacing(16)
        self.teaser_icons = QHBoxLayout()
        self.teaser_icons.setSpacing(8)
        row.addLayout(self.teaser_icons)
        text = QVBoxLayout()
        text.setSpacing(3)
        self.teaser_title = label("", 15, weight=QFont.DemiBold)
        self.teaser_text = ElidedLabel("")
        self.teaser_text.setFont(theme.sans(13))
        self.teaser_text.setStyleSheet(f"color: {theme.MUTED};")
        text.addWidget(self.teaser_title)
        text.addWidget(self.teaser_text)
        row.addLayout(text, 1)
        self.teaser_button = button("", self.empty_action.emit, height=38, primary=False)
        row.addWidget(self.teaser_button, 0, Qt.AlignVCenter)
        panel.hide()
        return panel

    def set_teaser(self, modules: list[Module], title: str = "", text: str = "", action: str = "") -> None:
        """Shows the Discover teaser for `modules`, or hides it when the list is empty."""
        shown = [m.id for m in modules[:5]]
        if shown != self._teaser_ids:  # refresh() runs often: rebuild the icons only when the list changes
            self._teaser_ids = shown
            while self.teaser_icons.count():
                widget = self.teaser_icons.takeAt(0).widget()
                if widget:
                    widget.hide()
                    widget.deleteLater()
            for module in modules[:5]:
                self.teaser_icons.addWidget(SvgIcon(module.icon_path, 36))
        self.teaser_title.setText(title)
        self.teaser_text.setText(text)
        self.teaser_button.setText(action)
        self.teaser.setVisible(bool(modules))

    def set_empty(self, title: str, text: str = "", action: str = "") -> None:
        self.empty_title.setText(title)
        self.empty_text.setText(text)
        self.empty_text.setVisible(bool(text))
        self.empty_button.setText(action)
        self.empty_button.setVisible(bool(action))

    def set_modules(self, modules: list[Module]) -> None:
        """Creates one row per catalog module (kept for the life of the page, shown or hidden as needed)."""
        for row in self.rows.values():
            row.deleteLater()
        self.rows = {}
        for index, module in enumerate(modules):
            row = ModuleRow(module)
            row.open_details.connect(self.open_details.emit)
            row.primary.connect(self.primary.emit)
            row.settings.connect(self.settings.emit)
            self.rows_layout.insertWidget(index, row)
            self.rows[module.id] = row

    def show_views(self, views: list[ModuleView], visible: set[str]) -> None:
        for view in views:
            row = self.rows.get(view.module.id)
            if row:
                row.update_view(view)
                row.setVisible(view.module.id in visible)
        self.empty.setVisible(not visible)

    def retranslate(self) -> None:
        self.search.setPlaceholderText(t("search.placeholder"))
        for row in self.rows.values():
            row.retranslate()


def _is_windows() -> bool:
    import sys
    return sys.platform.startswith("win")
