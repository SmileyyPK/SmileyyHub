"""The glass sidebar: hub icon and name, the four sections, the hub update card and the storage meter."""

from __future__ import annotations

import sys

from typing import Optional

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QAbstractButton, QHBoxLayout, QVBoxLayout, QWidget

from .. import theme
from ..catalog import ASSETS
from ..i18n import t
from ..widgets import GlassPanel, SvgIcon, button, label
from . import icons

SECTIONS = ("library", "discover", "updates", "settings")


class NavButton(QAbstractButton):
    """A sidebar item: icon, text and an optional red badge. The active one has a red glass highlight."""

    def __init__(self, key: str, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.key = key
        self.badge = ""
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(42)
        self.setAttribute(Qt.WA_Hover)

    def sizeHint(self) -> QSize:
        return QSize(190, 42)

    def set_badge(self, text: str) -> None:
        self.badge = text
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        active = self.isChecked()
        if active:
            gradient = QLinearGradient(rect.topLeft(), rect.topRight())
            gradient.setColorAt(0.0, theme.color(theme.RED, 56))
            gradient.setColorAt(1.0, theme.color(theme.RED, 14))
            painter.setBrush(QBrush(gradient))
            painter.setPen(QPen(theme.color(theme.RED, 90), 1))
            painter.drawRoundedRect(rect, 10, 10)
        elif self.underMouse():
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 255, 255, 13))
            painter.drawRoundedRect(rect, 10, 10)
        tint = theme.TEXT if active else theme.MUTED
        painter.drawPixmap(14, 13, icons.pixmap(self.key, theme.RED if active else theme.MUTED, 16))
        font = theme.sans(14, QFont.DemiBold if active else QFont.Normal)
        painter.setFont(font)
        painter.setPen(QColor(tint))
        painter.drawText(QRectF(40, 0, rect.width() - 80, rect.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        if self.badge:
            painter.setFont(theme.mono(11, QFont.DemiBold))
            width = max(20, painter.fontMetrics().horizontalAdvance(self.badge) + 14)
            pill = QRectF(rect.right() - width - 10, rect.center().y() - 10, width, 20)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(theme.RED))
            painter.drawRoundedRect(pill, 10, 10)
            painter.setPen(QColor("#ffffff"))
            painter.drawText(pill, Qt.AlignCenter, self.badge)


class StorageMeter(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._fraction = 0.0
        self.setFixedHeight(6)

    def set_fraction(self, value: float) -> None:
        self._fraction = max(0.0, min(1.0, value))
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(255, 255, 255, 20))
        painter.drawRoundedRect(rect, 3, 3)
        if self._fraction > 0:
            filled = QRectF(rect.left(), rect.top(), max(6.0, rect.width() * self._fraction), rect.height())
            gradient = QLinearGradient(filled.topLeft(), filled.topRight())
            gradient.setColorAt(0.0, QColor(theme.RED))
            gradient.setColorAt(1.0, QColor("#a855f7"))
            painter.setBrush(QBrush(gradient))
            painter.drawRoundedRect(filled, 3, 3)


class HubUpdateCard(QWidget):
    """Shown while a newer SmileyyHub is waiting: version, progress and the "Update now" button."""

    clicked = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("hubupdate")
        self.setAttribute(Qt.WA_StyledBackground)
        self.setStyleSheet(f"#hubupdate {{ background: {theme.RED_SOFT}; border: 1px solid rgba(255, 42, 61, 0.45);"
                           " border-radius: 14px; }")
        box = QVBoxLayout(self)
        box.setContentsMargins(14, 12, 14, 12)
        box.setSpacing(6)
        self.title = label("", 13, weight=QFont.DemiBold)
        self.detail = label("", 12, theme.MUTED, wrap=True)
        self.action = button("", self.clicked.emit, height=32, size=12)
        box.addWidget(self.title)
        box.addWidget(self.detail)
        box.addWidget(self.action)
        self.version = ""
        self.hide()

    def show_version(self, version: str) -> None:
        self.version = version
        self.set_busy("")
        self.show()

    def set_busy(self, text: str) -> None:
        """text = progress ("Downloading… 40%"); "" = ready to click again."""
        self.title.setText(t("update.card", version=self.version))
        self.detail.setText(text or t("update.card.detail"))
        self.action.setText(t("update.install"))
        self.action.setVisible(not text)


class Sidebar(GlassPanel):
    section_changed = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent, radius=20)
        self.setFixedWidth(232)
        column = QVBoxLayout(self)
        column.setContentsMargins(14, 18, 14, 14)
        column.setSpacing(4)

        brand = QHBoxLayout()
        brand.setContentsMargins(2, 0, 0, 18)
        brand.setSpacing(8)
        brand.addWidget(SvgIcon(ASSETS / "icon.svg", 44, shadow=False))
        name = label("SmileyyHub", 17, weight=QFont.Bold)
        brand.addWidget(name)
        brand.addStretch(1)
        column.addLayout(brand)

        self.buttons: dict[str, NavButton] = {}
        for key in SECTIONS:
            item = NavButton(key)
            item.clicked.connect(lambda *_, k=key: self.select(k, emit=True))
            column.addWidget(item)
            self.buttons[key] = item
        column.addStretch(1)
        self.hub_update = HubUpdateCard()
        column.addWidget(self.hub_update)
        column.addSpacing(8)

        storage = QWidget()
        storage.setObjectName("storage")
        storage.setAttribute(Qt.WA_StyledBackground)
        storage.setStyleSheet("#storage { background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.06);"
                              " border-radius: 14px; }")
        box = QVBoxLayout(storage)
        box.setContentsMargins(14, 12, 14, 14)
        box.setSpacing(4)
        self.storage_title = label("", 12, theme.MUTED)
        self.storage_value = label("0 MB", 15, mono=True)
        self.meter = StorageMeter()
        box.addWidget(self.storage_title)
        box.addWidget(self.storage_value)
        box.addSpacing(6)
        box.addWidget(self.meter)
        column.addWidget(storage)
        self.retranslate()
        self.select("library")

    def select(self, key: str, emit: bool = False) -> None:
        for name, item in self.buttons.items():
            item.setChecked(name == key)
        if emit:
            self.section_changed.emit(key)

    def set_badge(self, key: str, text: str) -> None:
        self.buttons[key].set_badge(text)

    def set_storage(self, used_bytes: int, catalog_bytes: int) -> None:
        mb = used_bytes / 1048576
        self.storage_value.setText(f"{mb:,.0f} MB".replace(",", " ") if mb >= 1 else "0 MB")
        self.meter.set_fraction(used_bytes / catalog_bytes if catalog_bytes else 0.0)

    def retranslate(self) -> None:
        for key, item in self.buttons.items():
            item.setText(t(f"nav.{key}"))
            item.setAccessibleName(t(f"nav.{key}"))
            mod = "Ctrl+" if sys.platform.startswith("win") else "⌘"
            item.setToolTip(f"{t(f'nav.{key}')}  ·  {mod}{SECTIONS.index(key) + 1}")
        self.storage_title.setText(t("storage.title"))
        if self.hub_update.version:
            self.hub_update.set_busy("")
