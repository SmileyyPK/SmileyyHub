"""A module's own page: shortcut first, then screenshots, how to use it (from its README) and system requirements."""

from __future__ import annotations

import sys
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QVBoxLayout, QWidget)

from .. import theme
from ..i18n import pick, t
from ..widgets import GlassPanel, KeyCap, Placeholder, RoundedImage, SvgIcon, button, label
from . import icons
from .state import ModuleView

SHOT_HEIGHT = 240


def _divider() -> QFrame:
    line = QFrame()
    line.setFixedHeight(1)
    line.setStyleSheet("background: rgba(255, 255, 255, 0.06);")
    return line


class DetailPage(QWidget):
    back = Signal()
    primary = Signal(str)
    settings = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.module_id: Optional[str] = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 0)
        layout.setSpacing(0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        layout.addWidget(self.scroll)
        self._body: Optional[QWidget] = None
        self._action: Optional[QPushButton] = None
        self._settings_button: Optional[QPushButton] = None
        self._meta: Optional[QLabel] = None

    # The page is rebuilt when another module opens or the language changes; state changes only touch the buttons.
    def show_module(self, view: ModuleView, back_label: str) -> None:
        self.module_id = view.module.id
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 0, 8, 20)
        column.setSpacing(16)

        back = QPushButton(back_label)
        back.setIcon(icons.icon("back", theme.MUTED, 16))
        back.setCursor(Qt.PointingHandCursor)
        back.setFixedHeight(34)
        back.setStyleSheet(theme.ghost_style(size=13, text=theme.MUTED).replace("padding: 0 16px", "padding: 0 14px 0 8px"))
        back.clicked.connect(lambda *_: self.back.emit())
        column.addWidget(back, 0, Qt.AlignLeft)

        column.addWidget(self._hero(view))
        column.addLayout(self._section_title(t("detail.screenshots"), self._shot_count(view)))
        column.addWidget(self._screenshots(view))

        grid = QHBoxLayout()
        grid.setSpacing(16)
        grid.addWidget(self._howto(view), 3)
        grid.addWidget(self._requirements(view), 2)
        column.addLayout(grid)
        column.addStretch(1)

        old = self.scroll.takeWidget()
        if old:
            old.deleteLater()
        self.scroll.setWidget(body)
        self.scroll.verticalScrollBar().setValue(0)
        self.update_view(view)

    def update_view(self, view: ModuleView) -> None:
        """Refreshes the install/open button and version line without rebuilding the page."""
        if view.module.id != self.module_id or not self._action:
            return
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
        self._action.setText(text)
        self._action.setStyleSheet(theme.primary_style(size=14) if primary else theme.ghost_style(size=14))
        self._action.setMinimumWidth(max(130, self._action.sizeHint().width()))  # never clip "Install · 39 MB"
        self._action.setEnabled(view.available or view.is_installed)
        self._settings_button.setVisible(view.is_installed and not busy)
        self._meta.setText(view.meta())
        for key, value in self._req_values.items():
            value.setText(self._req_value(view, key))

    # ---------- blocks ----------

    def _hero(self, view: ModuleView) -> GlassPanel:
        module = view.module
        hero = GlassPanel(radius=22, glow=module.hue, glow_at=(0.0, 0.0), glow_alpha=64)
        row = QHBoxLayout(hero)
        row.setContentsMargins(24, 24, 24, 24)
        row.setSpacing(24)

        left = QHBoxLayout()
        left.setSpacing(20)
        left.addWidget(SvgIcon(module.icon_path, 112), 0, Qt.AlignVCenter)
        text = QVBoxLayout()
        text.setSpacing(8)
        text.addStretch(1)
        text.addWidget(label(module.name, 34, weight=QFont.Bold))
        text.addWidget(label(module.text_tagline(), 14, theme.MUTED, wrap=True))
        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self._action = button("", lambda: self.primary.emit(module.id), height=40, size=14)
        self._action.setMinimumWidth(130)
        self._settings_button = button(t("action.settings"), lambda: self.settings.emit(module.id), primary=False,
                                       height=40, size=14)
        github = QPushButton()
        github.setIcon(icons.icon("external", theme.MUTED, 16))
        github.setToolTip(t("detail.github"))
        github.setAccessibleName(t("detail.github"))
        github.setFixedSize(40, 40)
        github.setCursor(Qt.PointingHandCursor)
        github.setStyleSheet(theme.ghost_style())
        github.clicked.connect(lambda *_: QDesktopServices.openUrl(QUrl(module.github_url)))
        self._meta = label("", 12, theme.DIM, mono=True)
        self._meta.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)  # the first thing to give way
        buttons.addWidget(self._action)
        buttons.addWidget(self._settings_button)
        buttons.addWidget(github)
        buttons.addSpacing(6)
        buttons.addWidget(self._meta)
        buttons.addStretch(1)
        text.addSpacing(6)
        text.addLayout(buttons)
        text.addStretch(1)
        left.addLayout(text, 1)
        row.addLayout(left, 1)
        row.addWidget(self._shortcut_card(view))
        return hero

    def _shortcut_card(self, view: ModuleView) -> QWidget:
        module = view.module
        card = QWidget()
        card.setObjectName("shortcutCard")
        card.setAttribute(Qt.WA_StyledBackground)
        card.setStyleSheet("#shortcutCard { background: rgba(0, 0, 0, 0.28); border: 1px solid rgba(255, 255, 255, 0.08);"
                           " border-radius: 16px; }")
        card.setMinimumWidth(270)
        card.setMaximumWidth(340)
        column = QVBoxLayout(card)
        column.setContentsMargins(18, 18, 18, 18)
        column.setSpacing(12)
        heading = label(t("detail.shortcut"), 11, theme.MUTED, mono=True)
        heading.setStyleSheet(f"color: {theme.MUTED}; letter-spacing: 1.5px;")
        column.addWidget(heading)
        if module.shortcuts:
            first = module.shortcuts[0]
            top = QHBoxLayout()
            top.setSpacing(12)
            top.addWidget(KeyCap(first.keys(), hue=module.hue, size=22), 0, Qt.AlignLeft)
            what = label(pick(first.what), 14, weight=QFont.DemiBold, wrap=True)
            top.addWidget(what, 1)
            column.addLayout(top)
            other = "detail.shortcut.mac" if sys.platform.startswith("win") else "detail.shortcut.windows"
            column.addWidget(label(t(other, keys=first.other_keys()), 12, theme.DIM, mono=True))
            if len(module.shortcuts) > 1:
                column.addWidget(_divider())
                for shortcut in module.shortcuts[1:]:
                    line = QHBoxLayout()
                    line.setSpacing(10)
                    key = KeyCap(shortcut.keys(), size=12)
                    key.setMinimumWidth(64)
                    line.addWidget(key)
                    line.addWidget(label(pick(shortcut.what), 13, theme.MUTED, wrap=True), 1)
                    column.addLayout(line)
        else:
            column.addWidget(label(t("detail.shortcut.none"), 15, weight=QFont.DemiBold))
            column.addWidget(label(pick(module.no_shortcut), 13, theme.MUTED, wrap=True))
        column.addStretch(1)
        return card

    @staticmethod
    def _section_title(text: str, note: str) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(0, 6, 0, 0)
        row.addWidget(label(text, 18, weight=QFont.DemiBold))
        row.addStretch(1)
        row.addWidget(label(note, 11, theme.DIM, mono=True))
        return row

    @staticmethod
    def _shot_count(view: ModuleView) -> str:
        count = len(view.module.screenshots)
        if not count:
            return t("detail.screenshots.none")
        return t("detail.screenshots.one") if count == 1 else t("detail.screenshots.count", count=count)

    def _screenshots(self, view: ModuleView) -> QScrollArea:
        module = view.module
        strip = QScrollArea()
        strip.setWidgetResizable(True)
        strip.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        strip.setFixedHeight(SHOT_HEIGHT + 14)
        inner = QWidget()
        row = QHBoxLayout(inner)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)
        shots = [module.screenshot_path(s) for s in module.screenshots]
        shots = [p for p in shots if p.exists()]
        if shots:
            for shot, meta in zip(shots, module.screenshots):
                image = RoundedImage(shot, SHOT_HEIGHT)
                image.setToolTip(pick(meta.get("alt")))
                image.setAccessibleName(pick(meta.get("alt")))
                row.addWidget(image)
        else:
            for _ in range(2):
                row.addWidget(Placeholder(module.icon_path, module.hue, t("detail.screenshot.placeholder"), SHOT_HEIGHT))
        row.addStretch(1)
        strip.setWidget(inner)
        return strip

    def _howto(self, view: ModuleView) -> GlassPanel:
        module = view.module
        panel = GlassPanel(radius=20)
        column = QVBoxLayout(panel)
        column.setContentsMargins(22, 20, 22, 14)
        column.setSpacing(0)
        column.addWidget(label(t("detail.howto"), 18, weight=QFont.DemiBold))
        column.addSpacing(4)
        column.addWidget(label(t("detail.howto.source", name=module.name), 12, theme.DIM))
        column.addSpacing(10)
        for number, step in enumerate(module.text_steps(), start=1):
            column.addWidget(_divider())
            line = QHBoxLayout()
            line.setContentsMargins(0, 10, 0, 10)
            line.setSpacing(14)
            badge = QLabel(str(number))
            badge.setFont(theme.mono(12, QFont.DemiBold))
            badge.setAlignment(Qt.AlignCenter)
            badge.setFixedSize(26, 26)
            badge.setStyleSheet(f"color: {module.hue}; background: {theme.rgba(module.hue, 0.15)}; border-radius: 8px;")
            line.addWidget(badge, 0, Qt.AlignTop)
            text = label(step, 14, "#d4d4d8", wrap=True)
            text.setTextInteractionFlags(Qt.TextSelectableByMouse)
            line.addWidget(text, 1)
            column.addLayout(line)
        column.addStretch(1)
        return panel

    def _requirements(self, view: ModuleView) -> GlassPanel:
        module = view.module
        panel = GlassPanel(radius=20)
        column = QVBoxLayout(panel)
        column.setContentsMargins(22, 20, 22, 14)
        column.setSpacing(0)
        column.addWidget(label(t("detail.requirements"), 18, weight=QFont.DemiBold))
        column.addSpacing(14)
        self._req_values: dict[str, QLabel] = {}
        rows = [("macos", t("req.macos")), ("windows", t("req.windows")), ("version", t("req.version")),
                ("download", t("req.download")), ("internet", t("req.internet"))]
        if module.extra:
            rows.append(("extra", pick(module.extra.get("label"))))
        rows.append(("languages", t("req.languages")))
        for key, name in rows:
            column.addWidget(_divider())
            line = QHBoxLayout()
            line.setContentsMargins(0, 9, 0, 9)
            line.setSpacing(12)
            line.addWidget(label(name, 13, theme.MUTED), 0, Qt.AlignTop)
            value = label(self._req_value(view, key), 13, wrap=True)
            value.setAlignment(Qt.AlignRight | Qt.AlignTop)
            line.addWidget(value, 1)
            self._req_values[key] = value
            column.addLayout(line)
        column.addStretch(1)
        return panel

    @staticmethod
    def _req_value(view: ModuleView, key: str) -> str:
        module = view.module
        if key == "macos":
            return pick(module.macos) or t("req.macos.default")
        if key == "windows":
            return t("req.windows.default")
        if key == "version":
            return f"v{view.release.version}" if view.release else t("req.unknown")
        if key == "download":
            if not view.release:
                return t("req.unknown")
            sizes = []
            for system, machine, name in (("darwin", "arm64", "Apple Silicon"), ("darwin", "x86_64", "Intel"),
                                          ("win32", "", "Windows")):
                asset = view.release.assets.get(module.asset_name(system, machine))
                if asset:
                    sizes.append((name, max(1, round(asset.size / 1048576))))
            if module.mac_universal and len(sizes) >= 2 and sizes[0][1] == sizes[1][1]:
                sizes = [("Mac", sizes[0][1])] + sizes[2:]
            return " · ".join(f"{name} {mb} MB" for name, mb in sizes) or "—"
        if key == "internet":
            return pick(module.internet) or "—"
        if key == "extra":
            return pick((module.extra or {}).get("value")) or "—"
        if key == "languages":
            return t("req.languages.value")
        return ""
