"""The module settings sheet: slides in from the right over a dimmed window."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRect, Qt, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QFont, QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from .. import theme
from ..i18n import t
from ..settings import ModulePrefs
from ..widgets import GlassPanel, SvgIcon, Toggle, button, label
from . import icons
from .state import ModuleView

WIDTH = 390


class ModuleSheet(QWidget):
    """Covers its parent; click outside the panel or press Esc to close."""

    closed = Signal()
    pref_changed = Signal(str, str, bool)   # module id, pref name, value
    open_full = Signal(str)
    uninstall = Signal(str)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.module_id: Optional[str] = None
        self.setFocusPolicy(Qt.StrongFocus)
        self.panel = GlassPanel(self, radius=22, strong=True, glow_at=(0.0, 0.0), glow_alpha=70)
        self._anim = QPropertyAnimation(self.panel, b"pos", self)
        self._anim.setDuration(220)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.hide()

    def open(self, view: ModuleView, prefs: ModulePrefs, folder: Optional[Path] = None, disk_bytes: int = 0) -> None:
        module = view.module
        self.module_id = module.id
        for child in self.panel.findChildren(QWidget, options=Qt.FindDirectChildrenOnly):
            child.deleteLater()
        if self.panel.layout():
            QWidget().setLayout(self.panel.layout())  # detach the old layout
        self.panel.set_glow(module.hue)
        column = QVBoxLayout(self.panel)
        column.setContentsMargins(24, 24, 24, 24)
        column.setSpacing(18)

        head = QHBoxLayout()
        head.setSpacing(14)
        head.addWidget(SvgIcon(module.icon_path, 60))
        names = QVBoxLayout()
        names.setSpacing(2)
        names.addWidget(label(module.name, 20, weight=QFont.Bold))
        names.addWidget(label(view.meta(), 12, theme.DIM, mono=True))
        head.addLayout(names, 1)
        close = QPushButton()
        close.setIcon(icons.icon("close", theme.TEXT, 14))
        close.setFixedSize(34, 34)
        close.setCursor(Qt.PointingHandCursor)
        close.setStyleSheet(theme.ghost_style())
        close.setAccessibleName(t("sheet.close"))
        close.clicked.connect(lambda *_: self.close_sheet())
        head.addWidget(close, 0, Qt.AlignTop)
        column.addLayout(head)

        rows = QVBoxLayout()
        rows.setSpacing(0)
        for index, (name, key) in enumerate((("autostart", "sheet.autostart"), ("auto_update", "sheet.autoupdate"))):
            if index:
                line = QFrame()
                line.setFixedHeight(1)
                line.setStyleSheet("background: rgba(255, 255, 255, 0.06);")
                rows.addWidget(line)
            row = QHBoxLayout()
            row.setContentsMargins(0, 14, 0, 14)
            text = QVBoxLayout()
            text.setSpacing(2)
            text.addWidget(label(t(key), 14, weight=QFont.DemiBold))
            text.addWidget(label(t(key + ".hint"), 12, theme.MUTED, wrap=True))
            row.addLayout(text, 1)
            switch = Toggle(getattr(prefs, name))
            switch.setAccessibleName(t(key))
            switch.toggled.connect(lambda on, n=name: self.pref_changed.emit(module.id, n, on))
            row.addWidget(switch, 0, Qt.AlignVCenter)
            rows.addLayout(row)
        column.addLayout(rows)
        column.addWidget(self._facts(view, folder, disk_bytes))
        column.addStretch(1)
        column.addWidget(button(t("sheet.full"), lambda: self.open_full.emit(module.id), height=44, size=14))
        column.addWidget(button(t("sheet.uninstall"), lambda: self.uninstall.emit(module.id), primary=False,
                                height=40, color=theme.ERROR_TEXT))

        self.setGeometry(self.parentWidget().rect())
        self._place(animate=True)
        self.show()
        self.raise_()
        self.setFocus()

    def _facts(self, view: ModuleView, folder: Optional[Path], disk_bytes: int) -> QWidget:
        """Version, install date, size on disk, with links to the release notes and the module's folder."""
        box = QFrame()
        box.setObjectName("facts")
        box.setStyleSheet("QFrame#facts { background: rgba(255, 255, 255, 0.03);"
                          " border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 14px; }")
        grid = QVBoxLayout(box)
        grid.setContentsMargins(16, 12, 16, 12)
        grid.setSpacing(8)
        info = view.installed
        facts = [(t("sheet.fact.version"), f"v{view.version}")]
        if info and info.installed_at:
            facts.append((t("sheet.fact.installed"), time.strftime("%Y-%m-%d", time.localtime(info.installed_at))))
        if disk_bytes:
            facts.append((t("sheet.fact.disk"), t("size.mb", size=f"{disk_bytes / 1048576:.0f}")))
        for name, value in facts:
            line = QHBoxLayout()
            line.addWidget(label(name, 12, theme.MUTED))
            line.addStretch(1)
            line.addWidget(label(value, 12, theme.TEXT, mono=True))
            grid.addLayout(line)
        links = QHBoxLayout()
        links.setSpacing(8)
        notes_url = f"{view.module.github_url}/releases/tag/v{view.version}"
        links.addWidget(button(t("sheet.notes"), lambda: QDesktopServices.openUrl(QUrl(notes_url)),
                               primary=False, height=32, size=12))
        if folder:
            links.addWidget(button(t("sheet.folder"), lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder))),
                                   primary=False, height=32, size=12))
        grid.addSpacing(4)
        grid.addLayout(links)
        return box

    def _place(self, animate: bool = False) -> None:
        top, margin = 16, 16
        target = QRect(self.width() - WIDTH - margin, top, WIDTH, self.height() - top - margin)
        self.panel.setFixedSize(target.size())
        if animate:
            self._anim.stop()
            self._anim.setStartValue(QPoint(self.width(), target.top()))
            self._anim.setEndValue(target.topLeft())
            self._anim.start()
        else:
            self.panel.move(target.topLeft())

    def close_sheet(self) -> None:
        if self.isVisible():
            self.hide()
            self.module_id = None
            self.closed.emit()

    def resizeEvent(self, event) -> None:
        self._place()
        super().resizeEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 105))

    def mousePressEvent(self, event) -> None:
        if not self.panel.geometry().contains(event.position().toPoint()):
            self.close_sheet()

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key_Escape:
            self.close_sheet()
            return
        super().keyPressEvent(event)
