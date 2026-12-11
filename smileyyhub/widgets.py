"""Reusable glass widgets: panels, switches, key caps, status pills, icons and screenshots."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional, Sequence

from PySide6.QtCore import (Property, QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSize, Qt, Signal)
from PySide6.QtGui import (QBrush, QColor, QCursor, QFont, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QAbstractButton, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout,
                               QWidget)

from . import theme


def paint_backdrop(painter: QPainter, rect: QRectF, accent: Optional[str] = None) -> None:
    """Window background: near-black with large soft colour blobs. `accent` recolours the right-hand blob."""
    painter.fillRect(rect, QColor(theme.BG))
    for index, (hue, alpha, (cx, cy), radius) in enumerate(theme.BLOBS):
        if index == 1 and accent:
            hue, alpha = accent, 70
        centre = QPointF(rect.left() + rect.width() * cx, rect.top() + rect.height() * cy)
        r = rect.width() * radius
        gradient = QRadialGradient(centre, r)
        gradient.setColorAt(0.0, theme.color(hue, alpha))
        gradient.setColorAt(0.45, theme.color(hue, int(alpha * 0.45)))
        gradient.setColorAt(1.0, theme.color(hue, 0))
        painter.fillRect(rect, QBrush(gradient))


class GlassPanel(QFrame):
    """A rounded, semi-transparent panel. `glow` adds a soft hue in one corner; `hover` lightens it on mouse-over."""

    def __init__(self, parent: Optional[QWidget] = None, radius: int = 20, glow: Optional[str] = None,
                 glow_at: tuple[float, float] = (0.0, 0.5), glow_alpha: int = 46, strong: bool = False,
                 hover: bool = False) -> None:
        super().__init__(parent)
        self.radius = radius
        self.glow = glow
        self.glow_at = glow_at
        self.glow_alpha = glow_alpha
        self.strong = strong
        self.hover = hover
        self._hovered = False
        self.setAttribute(Qt.WA_Hover, hover)

    def set_glow(self, hue: Optional[str]) -> None:
        self.glow = hue
        self.update()

    def enterEvent(self, event) -> None:
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, self.radius, self.radius)
        hovered = self.hover and self._hovered
        fill = theme.GLASS_STRONG if self.strong else (theme.GLASS_FILL_HOVER if hovered else theme.GLASS_FILL)
        painter.fillPath(path, fill)
        if self.glow:
            centre = QPointF(rect.left() + rect.width() * self.glow_at[0], rect.top() + rect.height() * self.glow_at[1])
            gradient = QRadialGradient(centre, max(rect.width(), rect.height()) * 0.6)
            gradient.setColorAt(0.0, theme.color(self.glow, self.glow_alpha))
            gradient.setColorAt(1.0, theme.color(self.glow, 0))
            painter.fillPath(path, QBrush(gradient))
        painter.setPen(QPen(theme.GLASS_BORDER_HOVER if hovered else theme.GLASS_BORDER, 1))
        painter.drawPath(path)


class SvgIcon(QWidget):
    """An SVG (an app icon) drawn crisply at any size, with an optional soft shadow under it."""

    def __init__(self, path: Optional[Path], size: int, shadow: bool = True, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._renderer = QSvgRenderer(str(path)) if path and Path(path).exists() else None
        self._shadow = shadow
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def set_path(self, path: Optional[Path]) -> None:
        self._renderer = QSvgRenderer(str(path)) if path and Path(path).exists() else None
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        if self._shadow:
            gradient = QRadialGradient(rect.center() + QPointF(0, rect.height() * 0.08), rect.width() * 0.5)
            gradient.setColorAt(0.55, QColor(0, 0, 0, 110))
            gradient.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.fillRect(rect, QBrush(gradient))
        if self._renderer and self._renderer.isValid():
            self._renderer.render(painter, rect)


class Toggle(QAbstractButton):
    """An animated on/off switch: red with a glow when on."""

    def __init__(self, checked: bool = False, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(46, 26)
        self._pos = 1.0 if checked else 0.0
        self._anim = QPropertyAnimation(self, b"knob", self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)

    def _animate(self, on: bool) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if on else 0.0)
        self._anim.start()

    def _get_knob(self) -> float:
        return self._pos

    def _set_knob(self, value: float) -> None:
        self._pos = value
        self.update()

    knob = Property(float, _get_knob, _set_knob)

    def sizeHint(self) -> QSize:
        return QSize(46, 26)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        off, on = QColor(255, 255, 255, 31), QColor(theme.RED)
        track = QColor(
            int(off.red() + (on.red() - off.red()) * self._pos),
            int(off.green() + (on.green() - off.green()) * self._pos),
            int(off.blue() + (on.blue() - off.blue()) * self._pos),
            int(off.alpha() + (on.alpha() - off.alpha()) * self._pos))
        if self._pos > 0.05:
            glow = QRadialGradient(rect.center(), rect.width() * 0.75)
            glow.setColorAt(0.0, theme.color(theme.RED, int(70 * self._pos)))
            glow.setColorAt(1.0, theme.color(theme.RED, 0))
            painter.fillRect(rect, QBrush(glow))
        painter.setPen(Qt.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(rect, 13, 13)
        x = 3 + (rect.width() - 26) * self._pos
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(QRectF(x, 3, 20, 20))


class KeyCap(QLabel):
    """A keyboard key, e.g. ⌃⌘V. `hue` makes it a large, coloured hero key."""

    def __init__(self, text: str, hue: Optional[str] = None, size: int = 13, parent: Optional[QWidget] = None) -> None:
        super().__init__(text, parent)
        self.setFont(theme.mono(size, QFont.DemiBold))
        self.setAlignment(Qt.AlignCenter)
        if hue:
            self.setStyleSheet(f"""QLabel {{ color: #ffffff; padding: 9px 16px; border-radius: 12px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {hue}, stop:1 {theme.rgba(hue, 0.66)});
                border: 1px solid rgba(255, 255, 255, 0.22); border-bottom: 3px solid rgba(0, 0, 0, 0.35); }}""")
        else:
            self.setStyleSheet("""QLabel { color: #f5f5f6; padding: 5px 10px; border-radius: 8px;
                background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.10);
                border-bottom: 2px solid rgba(255, 255, 255, 0.10); }""")


class StatusPill(QWidget):
    """A small rounded label with a glowing dot: Running, Update, Ready, Get…"""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._text = ""
        self._hue = theme.MUTED
        self.setFixedSize(96, 26)
        self.setFont(theme.sans(11, QFont.DemiBold))

    def set_state(self, text: str, hue: str) -> None:
        self._text, self._hue = text, hue
        self.setAccessibleName(text)
        self.update()

    def text(self) -> str:
        return self._text

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        painter.setPen(Qt.NoPen)
        painter.setBrush(theme.color(self._hue, 31))
        painter.drawRoundedRect(rect, 13, 13)
        metrics = self.fontMetrics()
        text_w = metrics.horizontalAdvance(self._text)
        start = (rect.width() - (text_w + 12)) / 2
        glow = QRadialGradient(QPointF(start + 3, rect.center().y()), 7)
        glow.setColorAt(0.0, theme.color(self._hue, 150))
        glow.setColorAt(1.0, theme.color(self._hue, 0))
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(QPointF(start + 3, rect.center().y()), 7, 7)
        painter.setBrush(QColor(self._hue))
        painter.drawEllipse(QPointF(start + 3, rect.center().y()), 3, 3)
        painter.setPen(QColor(self._hue))
        painter.drawText(QRectF(start + 12, 0, text_w + 2, rect.height()), Qt.AlignVCenter | Qt.AlignLeft, self._text)


class RoundedImage(QWidget):
    """A screenshot with rounded corners, scaled to cover its box."""

    def __init__(self, path: Path, height: int = 240, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._pixmap = QPixmap(str(path))
        ratio = self._pixmap.width() / self._pixmap.height() if not self._pixmap.isNull() else 1.6
        self.setFixedSize(int(height * ratio), height)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, 16, 16)
        painter.setClipPath(path)
        if not self._pixmap.isNull():
            painter.drawPixmap(self.rect(), self._pixmap)
        painter.setClipping(False)
        painter.setPen(QPen(QColor(255, 255, 255, 22), 1))
        painter.drawPath(path)


class Placeholder(GlassPanel):
    """Stand-in for a screenshot that is not in the catalog yet: the app icon on a tinted tile."""

    def __init__(self, icon: Optional[Path], hue: str, text: str, height: int = 240,
                 parent: Optional[QWidget] = None) -> None:
        super().__init__(parent, radius=16, glow=hue, glow_at=(0.0, 0.0), glow_alpha=40)
        self.setFixedSize(int(height * 1.6), height)
        layout = QHBoxLayout(self)
        column = QWidget()
        inner = QVBoxLayout(column)
        inner.setAlignment(Qt.AlignCenter)
        inner.setSpacing(10)
        inner.addWidget(SvgIcon(icon, 60), 0, Qt.AlignHCenter)
        label = QLabel(text)
        label.setStyleSheet(f"color: {theme.MUTED}; font-size: 13px;")
        inner.addWidget(label, 0, Qt.AlignHCenter)
        layout.addWidget(column)


def label(text: str = "", size: int = 14, color: str = theme.TEXT, weight=None, mono: bool = False,
          wrap: bool = False, parent: Optional[QWidget] = None) -> QLabel:
    widget = QLabel(text, parent)
    font = theme.mono(size) if mono else theme.sans(size)
    if weight is not None:
        font.setWeight(weight)
    widget.setFont(font)
    widget.setStyleSheet(f"color: {color};")
    widget.setWordWrap(wrap)
    if wrap:
        widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    return widget


def button(text: str, on_click: Callable[[], None], primary: bool = True, height: int = 36,
           size: int = 13, color: str = theme.TEXT) -> QPushButton:
    widget = QPushButton(text)
    widget.setCursor(Qt.PointingHandCursor)
    widget.setFixedHeight(height)
    widget.setStyleSheet(theme.primary_style(size=size) if primary else theme.ghost_style(size=size, text=color))
    widget.clicked.connect(lambda *_: on_click())
    return widget


class Segmented(QWidget):
    """Two or more options side by side; the chosen one is red. Emits `changed(value)`."""

    changed = Signal(str)

    def __init__(self, options: Sequence[tuple[str, str]], value: str, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("segmented")
        self.setStyleSheet("#segmented { background: rgba(255, 255, 255, 0.06); border-radius: 12px; }")
        self.setAttribute(Qt.WA_StyledBackground)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)
        self._buttons: dict[str, QPushButton] = {}
        for key, text in options:
            item = QPushButton(text)
            item.setCursor(Qt.PointingHandCursor)
            item.setFixedSize(64, 32)
            item.clicked.connect(lambda *_, k=key: self.set_value(k, emit=True))
            layout.addWidget(item)
            self._buttons[key] = item
        self._value = value
        self._restyle()

    def value(self) -> str:
        return self._value

    def set_value(self, value: str, emit: bool = False) -> None:
        if value not in self._buttons:
            return
        changed = value != self._value
        self._value = value
        self._restyle()
        if emit and changed:
            self.changed.emit(value)

    def _restyle(self) -> None:
        for key, item in self._buttons.items():
            if key == self._value:
                item.setStyleSheet(f"QPushButton {{ background: {theme.RED}; color: #fff; border-radius: 9px;"
                                   f" font-weight: 600; font-size: 13px; }}")
            else:
                item.setStyleSheet(f"QPushButton {{ background: transparent; color: {theme.MUTED}; border-radius: 9px;"
                                   f" font-weight: 600; font-size: 13px; }} QPushButton:hover {{ color: {theme.TEXT}; }}")


class ClickArea(QWidget):
    """A plain container that acts like a button (keyboard focus, Enter/Space, pointer cursor)."""

    clicked = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setFocusPolicy(Qt.StrongFocus)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.clicked.emit()
            return
        super().keyPressEvent(event)
