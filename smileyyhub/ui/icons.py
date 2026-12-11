"""Small stroke icons (search, gear, back, close, folder, refresh, GitHub link) drawn from inline SVG."""

from __future__ import annotations

from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget

PATHS = {
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3'
            'M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    "back": '<path d="M15 6l-6 6 6 6"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "refresh": '<path d="M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "library": '<rect x="3" y="4" width="18" height="5" rx="2"/><rect x="3" y="11" width="18" height="5" rx="2"/>'
               '<path d="M7 20h10"/>',
    "discover": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "updates": '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>',
    "settings": '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
}


def _svg(name: str, color: str, stroke: float) -> QByteArray:
    return QByteArray(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{PATHS[name]}</svg>'.encode())


def pixmap(name: str, color: str, size: int = 16, stroke: float = 2.0, ratio: float = 2.0) -> QPixmap:
    result = QPixmap(int(size * ratio), int(size * ratio))
    result.fill(Qt.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(_svg(name, color, stroke)).render(painter, QRectF(0, 0, size * ratio, size * ratio))
    painter.end()
    result.setDevicePixelRatio(ratio)
    return result


def icon(name: str, color: str, size: int = 16, stroke: float = 2.0) -> QIcon:
    return QIcon(pixmap(name, color, size, stroke))


class IconLabel(QWidget):
    """A fixed-size stroke icon that ignores the mouse."""

    def __init__(self, name: str, color: str, size: int = 16, stroke: float = 2.0, parent=None) -> None:
        super().__init__(parent)
        self._renderer = QSvgRenderer(_svg(name, color, stroke))
        self.setFixedSize(QSize(size, size))
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self._renderer.render(painter, QRectF(self.rect()))
