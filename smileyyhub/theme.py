"""Look of SmileyyHub: the black-and-red smileyy style with frosted-glass panels and soft colour glows.

The window paints a dark background with large, blurred-looking colour blobs (radial gradients). Panels are
semi-transparent on top of it, so the colours shine through them like frosted glass. Every module has its own
hue, used in its icon glow, its shortcut key and the window blob while its page is open.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication

ASSETS = Path(__file__).resolve().parent / "assets"

BG = "#070708"
PANEL = "#101012"
LINE = "#1c1c1f"
TEXT = "#f5f5f6"
MUTED = "#a1a1aa"
DIM = "#63636c"
RED = "#ff2a3d"
RED_HOVER = "#ff4757"
RED_SOFT = "#26090c"
SUCCESS = "#22c55e"
ERROR_TEXT = "#fca5ad"

# Glass: fill and border drawn over the colour blobs.
GLASS_FILL = QColor(20, 20, 24, 140)
GLASS_FILL_HOVER = QColor(30, 30, 36, 165)
GLASS_STRONG = QColor(18, 18, 22, 248)
GLASS_BORDER = QColor(255, 255, 255, 18)
GLASS_BORDER_HOVER = QColor(255, 255, 255, 40)

# Background blobs: (colour, alpha 0-255, centre x/y as a fraction of the window, radius as a fraction of width).
BLOBS = [
    ("#ff2a3d", 80, (0.05, -0.05), 0.42),
    ("#7c3aed", 62, (0.98, 0.32), 0.38),
    ("#0ea5e9", 40, (0.45, 1.12), 0.34),
]

FONT_SANS = "Space Grotesk"
FONT_MONO = "JetBrains Mono"


def load_fonts() -> None:
    """The site fonts, for this program only (nothing is installed in the system)."""
    global FONT_SANS, FONT_MONO
    families: set[str] = set()
    for path in sorted((ASSETS / "fonts").glob("*.ttf")):
        font_id = QFontDatabase.addApplicationFont(str(path))
        if font_id >= 0:
            families.update(QFontDatabase.applicationFontFamilies(font_id))
    if "Space Grotesk" not in families:
        FONT_SANS = "Segoe UI"
    if "JetBrains Mono" not in families:
        FONT_MONO = "Consolas"


def sans(size: float, weight: QFont.Weight = QFont.Normal) -> QFont:
    font = QFont(FONT_SANS)
    font.setPixelSize(round(size))
    font.setWeight(weight)
    return font


def mono(size: float, weight: QFont.Weight = QFont.Normal) -> QFont:
    font = QFont(FONT_MONO)
    font.setPixelSize(round(size))
    font.setWeight(weight)
    return font


def color(hex_color: str, alpha: int = 255) -> QColor:
    result = QColor(hex_color)
    result.setAlpha(alpha)
    return result


def rgba(hex_color: str, alpha: float) -> str:
    """'#ff2a3d', 0.2 -> 'rgba(255, 42, 61, 0.2)' for style sheets."""
    c = QColor(hex_color)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha:g})"


def apply(qt_app) -> None:
    """Fonts, dark window frames (macOS and Windows 11) and the shared style sheet."""
    load_fonts()
    try:
        QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark)
    except AttributeError:  # Qt older than 6.8
        pass
    qt_app.setFont(sans(14))
    qt_app.setStyleSheet(stylesheet())


def stylesheet() -> str:
    return f"""
    QWidget {{ color: {TEXT}; background: transparent; }}
    QLabel {{ background: transparent; }}
    QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle {{ background: rgba(255, 255, 255, 0.14); border-radius: 3px; min-height: 30px; min-width: 30px; }}
    QScrollBar::handle:hover {{ background: rgba(255, 255, 255, 0.26); }}
    QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{
        width: 0; height: 0; background: none; }}
    QToolTip {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; padding: 5px 8px; border-radius: 6px; }}
    QMenu {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; padding: 4px; }}
    QMenu::item {{ padding: 6px 18px; border-radius: 6px; }}
    QMenu::item:selected {{ background: {RED_SOFT}; }}
    QMenu::separator {{ height: 1px; background: {LINE}; margin: 4px 8px; }}
    QLineEdit {{ background: transparent; border: none; color: {TEXT}; font-size: 14px;
                 selection-background-color: {RED}; selection-color: #ffffff; }}
    QPushButton {{ border: none; }}
    QPushButton:focus {{ outline: none; }}
    """


def primary_style(radius: int = 10, size: int = 13) -> str:
    return f"""
        QPushButton {{ background: {RED}; color: #ffffff; border-radius: {radius}px; padding: 0 18px;
                       font-weight: 600; font-size: {size}px; }}
        QPushButton:hover {{ background: {RED_HOVER}; }}
        QPushButton:pressed {{ background: #e01e31; }}
        QPushButton:disabled {{ background: {RED_SOFT}; color: {rgba(RED, 0.5)}; }}"""


def ghost_style(radius: int = 10, size: int = 13, text: str = TEXT) -> str:
    return f"""
        QPushButton {{ background: rgba(255, 255, 255, 0.07); color: {text}; border-radius: {radius}px;
                       padding: 0 16px; font-size: {size}px; }}
        QPushButton:hover {{ background: rgba(255, 255, 255, 0.13); }}
        QPushButton:pressed {{ background: rgba(255, 255, 255, 0.18); }}
        QPushButton:disabled {{ color: {DIM}; }}"""
