"""Hub settings: launch at login, automatic module updates, notifications, language, modules folder, about."""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from .. import __version__, i18n, theme
from ..i18n import t
from ..settings import Settings
from ..widgets import GlassPanel, Segmented, Toggle, button, label


class SettingsPage(QWidget):
    changed = Signal(str, object)      # setting name, new value
    open_folder = Signal()
    check_updates = Signal()

    def __init__(self, settings: Settings, folder: str, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._settings = settings
        self._folder = folder
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 0)
        layout.setSpacing(18)
        self.title = label("", 32, weight=QFont.Bold)
        self.subtitle = label("", 14, theme.MUTED)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        layout.addLayout(titles)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        layout.addWidget(self.scroll, 1)
        self.build()

    def build(self) -> None:
        self.title.setText(t("settings.title"))
        self.subtitle.setText(t("settings.subtitle"))
        body = QWidget()
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 0, 8, 16)
        column.setSpacing(16)

        panel = GlassPanel(radius=20)
        panel.setMaximumWidth(760)
        rows = QVBoxLayout(panel)
        rows.setContentsMargins(24, 6, 24, 6)
        rows.setSpacing(0)
        s = self._settings
        for name, key in (("launch_at_login", "set.login"), ("auto_update", "set.auto"),
                          ("auto_update_hub", "set.hub_auto"), ("notifications", "set.notify")):
            switch = Toggle(getattr(s, name))
            switch.setAccessibleName(t(key))
            switch.toggled.connect(lambda on, n=name: self.changed.emit(n, on))
            self._row(rows, t(key), t(key + ".hint"), switch)
        language = Segmented([(code, code.upper()) for code in i18n.LANGUAGES], s.language)
        language.setAccessibleName(t("set.language"))
        language.changed.connect(lambda code: self.changed.emit("language", code))
        self._row(rows, t("set.language"), t("set.language.hint"), language)
        self._row(rows, t("set.folder"), self._folder, button(t("set.folder.open"), self.open_folder.emit,
                                                               primary=False), hint_mono=True, last=True)
        column.addWidget(panel)

        about = GlassPanel(radius=20, glow=theme.RED, glow_at=(0.0, 0.5), glow_alpha=30)
        about.setMaximumWidth(760)
        line = QHBoxLayout(about)
        line.setContentsMargins(24, 18, 24, 18)
        line.addWidget(label(t("set.about", version=__version__), 14, theme.MUTED))
        line.addStretch(1)
        line.addWidget(button(t("set.check"), self.check_updates.emit, primary=False))
        column.addWidget(about)
        column.addStretch(1)

        old = self.scroll.takeWidget()
        if old:
            old.deleteLater()
        self.scroll.setWidget(body)

    @staticmethod
    def _row(layout: QVBoxLayout, title: str, hint: str, control: QWidget, hint_mono: bool = False,
             last: bool = False) -> None:
        row = QHBoxLayout()
        row.setContentsMargins(0, 16, 0, 16)
        row.setSpacing(16)
        text = QVBoxLayout()
        text.setSpacing(3)
        text.addWidget(label(title, 15, weight=QFont.DemiBold))
        text.addWidget(label(hint, 12 if hint_mono else 13, theme.MUTED, mono=hint_mono, wrap=True))
        row.addLayout(text, 1)
        row.addWidget(control, 0, Qt.AlignVCenter)
        layout.addLayout(row)
        if not last:
            line = QFrame()
            line.setFixedHeight(1)
            line.setStyleSheet("background: rgba(255, 255, 255, 0.06);")
            layout.addWidget(line)
