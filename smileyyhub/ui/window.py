"""The main window: glass sidebar, module list, module page, settings, module sheet and toasts.

It owns the state (catalog, releases, installed and running modules, installs in progress) and turns user
actions into Manager calls that run in the background (tasks.py).
"""

from __future__ import annotations

import sys
import time
from typing import Optional

from PySide6.QtCore import QEasingCurve, QEvent, Signal, QTimer, QUrl, QVariantAnimation, Qt
from PySide6.QtGui import QColor, QDesktopServices, QKeySequence, QPainter, QShortcut
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QMessageBox, QStackedWidget, QSystemTrayIcon, QVBoxLayout,
                               QWidget)

from .. import __version__, APP_NAME, REPO, autostart, i18n, selfupdate, theme, updates
from ..catalog import Module, Release
from ..i18n import t
from ..modules import Manager, folder_size
from ..settings import Settings
from ..widgets import GlassPanel, button, label, paint_backdrop
from .detail import DetailPage
from .library import ListPage
from .settings_page import SettingsPage
from .sheet import ModuleSheet
from .sidebar import SECTIONS, Sidebar
from .state import ModuleView
from .tasks import Tasks

POLL_MS = 2500
RELEASES_EVERY_MS = 10 * 60 * 1000  # new versions while the hub stays open (unchanged ones cost no GitHub limit)
RECHECK_ON_FOCUS_S = 60  # coming back to the window checks again when the last check is older than this


class Toast(GlassPanel):
    """A short message at the bottom of the window, with an optional button."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent, radius=14, strong=True, glow=theme.RED, glow_at=(0.0, 0.5), glow_alpha=50)
        row = QHBoxLayout(self)
        row.setContentsMargins(18, 10, 10, 10)
        row.setSpacing(14)
        self.text = label("", 13)
        row.addWidget(self.text)
        self.action = button("", lambda: None, height=30, size=12)
        row.addWidget(self.action)
        self._timer = QTimer(self, singleShot=True, timeout=self.hide)
        self.hide()

    def show_message(self, text: str, action: str = "", on_action=None, seconds: float = 4.0) -> None:
        self.text.setText(text)
        self.action.setVisible(bool(action))
        if action:
            self.action.setText(action)
            try:
                self.action.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            self.action.clicked.connect(lambda *_: (self.hide(), on_action and on_action()))
        self.adjustSize()
        self.reposition()
        self.show()
        self.raise_()
        self._timer.start(int(seconds * 1000))

    def reposition(self) -> None:
        parent = self.parentWidget()
        self.move((parent.width() - self.width()) // 2, parent.height() - self.height() - 26)


class MainWindow(QWidget):
    hub_checked = Signal(object, object, bool)

    def __init__(self, settings: Settings, manager: Optional[Manager] = None) -> None:
        super().__init__()
        self.settings = settings
        self.manager = manager or Manager()
        self.manager.cleanup()
        self.modules: list[Module] = []
        self.releases: dict[str, Release] = {}
        self.running: set[str] = set()
        self.progress: dict[str, float] = {}
        self._updating: set[str] = set()  # modules whose running install replaces an older version
        self.section = "library"
        self.detail_id: Optional[str] = None
        self.query = ""
        self._accent = QColor("#7c3aed")
        self._auto_updated: set[str] = set()

        self.setWindowTitle("SmileyyHub")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 820)

        self.tasks = Tasks(self.manager, self)
        self.tasks.catalog_loaded.connect(self._on_catalog)
        self.tasks.releases_loaded.connect(self._on_releases)
        self.tasks.install_progress.connect(self._on_progress)
        self.tasks.install_done.connect(self._on_installed)
        self.tasks.running_changed.connect(self._on_running)
        self.tasks.action_failed.connect(self._on_action_failed)
        self.tasks.hub_progress.connect(self._on_hub_progress)
        self.tasks.hub_ready.connect(self._on_hub_ready)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(16)
        self.sidebar = Sidebar()
        self.sidebar.section_changed.connect(self.show_section)
        self.sidebar.hub_update.clicked.connect(self.install_hub_update)
        outer.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.list_page = ListPage()
        self.list_page.open_details.connect(self.open_details)
        self.list_page.primary.connect(self.primary_action)
        self.list_page.settings.connect(self.open_sheet)
        self.list_page.search_changed.connect(self._on_search)
        self.list_page.empty_action.connect(lambda: self.show_section("discover"))
        self.detail_page = DetailPage()
        self.detail_page.back.connect(self.close_details)
        self.detail_page.primary.connect(self.primary_action)
        self.detail_page.settings.connect(self.open_sheet)
        self.settings_page = SettingsPage(self.settings, str(self.manager.root))
        self.settings_page.changed.connect(self._on_setting)
        self.settings_page.open_folder.connect(self._open_folder)
        self.settings_page.check_updates.connect(lambda: self.check_hub_update(manual=True))
        for page in (self.list_page, self.detail_page, self.settings_page):
            self.stack.addWidget(page)
        outer.addWidget(self.stack, 1)

        self.update_all = button(t("updates.all"), self.update_all_modules, height=40)
        self.list_page.extra.addWidget(self.update_all, 0, Qt.AlignBottom)

        self.sheet = ModuleSheet(self)
        self.sheet.pref_changed.connect(self._on_pref)
        self.sheet.open_full.connect(self.open_module_settings)
        self.sheet.uninstall.connect(self.uninstall)
        self.toast = Toast(self)

        self._accent_anim = QVariantAnimation(self, duration=600, easingCurve=QEasingCurve.InOutCubic)
        self._accent_anim.valueChanged.connect(self._set_accent)

        find = QShortcut(QKeySequence.Find, self)
        find.activated.connect(self.focus_search)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.focus_search)
        QShortcut(QKeySequence(Qt.Key_Escape), self, activated=self._escape)
        for number, key in enumerate(SECTIONS, start=1):  # Ctrl = ⌘ on macOS
            QShortcut(QKeySequence(f"Ctrl+{number}"), self, activated=lambda k=key: self._go(k))
        QShortcut(QKeySequence("Ctrl+,"), self, activated=lambda: self._go("settings"))
        QShortcut(QKeySequence("Ctrl+R"), self, activated=self.reload_releases)

        self._poll = QTimer(self, interval=POLL_MS, timeout=self._poll_running)
        self._last_release_check = 0.0
        self.hub_checked.connect(self._on_hub_update, Qt.ConnectionType.QueuedConnection)
        self._hub_notified = ""
        self._hub_release = None
        self._hub_busy = False
        self._release_timer = QTimer(self, interval=RELEASES_EVERY_MS, timeout=self._periodic_check)
        self._release_timer.start()
        self.modules = []
        self._load_bundled_now()
        self.tasks.load_catalog()
        self._poll.start()
        self.show_section("library")
        if updates.auto_check_allowed():
            updates.check_in_background(REPO, APP_NAME, __version__,
                                        lambda r, e: self.hub_checked.emit(r, e, False),
                                        delay=4)

    # ---------- data ----------

    def _load_bundled_now(self) -> None:
        from .. import catalog
        self._set_modules(catalog.load_bundled())

    def _set_modules(self, modules: list[Module]) -> None:
        self.modules = modules
        self.list_page.set_modules(modules)
        self.refresh()

    def _on_catalog(self, modules: list, online: bool) -> None:
        if [m.id for m in modules] != [m.id for m in self.modules] or modules != self.modules:
            self._set_modules(modules)
        self.check_releases()
        self._poll_running()

    def _on_releases(self, releases: dict) -> None:
        self.releases = releases
        self.refresh()
        self._auto_update()

    def module(self, module_id: str) -> Optional[Module]:
        return next((m for m in self.modules if m.id == module_id), None)

    def view(self, module: Module) -> ModuleView:
        return ModuleView(module=module, installed=self.manager.installed(module),
                          release=self.releases.get(module.id), running=module.id in self.running,
                          progress=self.progress.get(module.id))

    def views(self) -> list[ModuleView]:
        return [self.view(m) for m in self.modules]

    # ---------- refresh ----------

    def refresh(self) -> None:
        views = self.views()
        installed = [v for v in views if v.is_installed]
        updates_ready = [v for v in installed if v.has_update]
        if self.section == "library":
            shown = installed + [v for v in views if v.progress is not None and not v.is_installed]
        elif self.section == "discover":
            shown = [v for v in views if not v.is_installed]
        elif self.section == "updates":
            shown = updates_ready
        else:
            shown = []
        matching = [v for v in shown if v.module.matches(self.query)]
        self.list_page.show_views(views, {v.module.id for v in matching})

        titles = {
            "library": (t("library.title"), t("library.subtitle", installed=len(installed),
                                                 running=len([v for v in installed if v.running]))),
            "discover": (t("discover.title"), t("discover.subtitle", count=len(shown)) if shown else t("discover.all")),
            "updates": (t("updates.title"), t("updates.subtitle", count=len(shown)) if shown else t("updates.none")),
        }
        if self.section in titles:
            title, subtitle = titles[self.section]
            if self.query.strip():
                subtitle = t("search.results", count=len(matching), query=self.query.strip())
            self.list_page.title.setText(title)
            self.list_page.subtitle.setText(subtitle)
            if self.query.strip() and not matching:
                self.list_page.set_empty(t("search.none", query=self.query.strip()))
            elif self.section == "library":
                self.list_page.set_empty(t("library.empty.title"), t("library.empty.text"), t("library.empty.button"))
            elif self.section == "discover":
                self.list_page.set_empty(t("discover.all"))
            else:
                self.list_page.set_empty(t("updates.none"))
        waiting = [v.module for v in views if not v.is_installed and v.progress is None]
        if self.section == "library" and matching and waiting and not self.query.strip():
            names = [m.name for m in waiting]
            listed = ", ".join(names[:3]) + (t("library.teaser.more", count=len(names) - 3) if len(names) > 3 else "")
            self.list_page.set_teaser(waiting, t("library.teaser.title", count=len(waiting)), listed,
                                      t("library.teaser.button"))
        else:
            self.list_page.set_teaser([])
        self.update_all.setVisible(self.section == "updates" and len(updates_ready) > 1)
        self.sidebar.set_badge("updates", str(len(updates_ready)) if updates_ready else "")
        total = sum(v.download_size for v in views) or 1
        self.sidebar.set_storage(sum(self.manager.disk_usage([v.module]) for v in installed), int(total * 1.6))
        if self.detail_id:
            module = self.module(self.detail_id)
            if module:
                self.detail_page.update_view(self.view(module))

    # ---------- navigation ----------

    def _go(self, key: str) -> None:
        if self.sheet.isVisible():
            self.sheet.close_sheet()
        self.show_section(key)

    def check_releases(self) -> None:
        """Ask GitHub for every module's newest release (conditional requests: unchanged ones are free)."""
        self._last_release_check = time.monotonic()
        self.tasks.load_releases(self.modules, force=True)

    def _periodic_check(self) -> None:
        self.check_releases()
        if updates.auto_check_allowed():
            self.check_hub_update()

    def changeEvent(self, event) -> None:
        if (event.type() == QEvent.ActivationChange and self.isActiveWindow() and self.modules
                and time.monotonic() - self._last_release_check > RECHECK_ON_FOCUS_S):
            self.check_releases()
        super().changeEvent(event)

    def reload_releases(self) -> None:
        """⌘R: ask GitHub again for every module's newest release."""
        self.check_releases()
        self.toast.show_message(t("msg.releases_checking"), seconds=2)

    def show_section(self, key: str) -> None:
        self.section = key
        self.detail_id = None
        self.sidebar.select(key)
        self._animate_accent(QColor("#7c3aed"))
        self.stack.setCurrentWidget(self.settings_page if key == "settings" else self.list_page)
        self.refresh()

    def open_details(self, module_id: str) -> None:
        module = self.module(module_id)
        if not module:
            return
        self.detail_id = module_id
        back = t(f"nav.{self.section}") if self.section != "settings" else t("detail.back")
        self.detail_page.show_module(self.view(module), back)
        self.stack.setCurrentWidget(self.detail_page)
        self._animate_accent(QColor(module.hue))

    def close_details(self) -> None:
        self.show_section(self.section)

    def focus_search(self) -> None:
        if self.stack.currentWidget() is not self.list_page:
            self.show_section("library" if self.section == "settings" else self.section)
        self.list_page.search.setFocus()
        self.list_page.search.selectAll()

    def _escape(self) -> None:
        if self.sheet.isVisible():
            self.sheet.close_sheet()
        elif self.detail_id:
            self.close_details()
        elif self.list_page.search.text():
            self.list_page.search.clear()

    def _on_search(self, text: str) -> None:
        self.query = text
        self.refresh()

    # ---------- actions ----------

    def primary_action(self, module_id: str) -> None:
        module = self.module(module_id)
        if not module or module_id in self.progress:
            if module_id in self.progress:
                self.tasks.cancel(module_id)
            return
        view = self.view(module)
        if not view.is_installed or view.has_update:
            self.install(module)
        elif view.running:
            self.running.discard(module_id)
            self.refresh()
            self.tasks.run(module, lambda: self.manager.stop(module))
        else:
            self.running.add(module_id)
            self.refresh()
            self.tasks.run(module, lambda: self.manager.launch(
                module, language=self.settings.language, contract=module.supports_contract(view.version)))

    def install(self, module: Module) -> None:
        release = self.releases.get(module.id)
        if not release:
            self.toast.show_message(t("msg.install_failed", name=module.name, error=t("err.download", error="offline")))
            self.tasks.load_releases(self.modules, force=True)
            return
        self.progress[module.id] = 0.0
        if self.manager.installed(module):
            self._updating.add(module.id)
        else:
            self._updating.discard(module.id)
        self.tasks.install(module, release)
        self.refresh()

    def update_all_modules(self) -> None:
        for view in self.views():
            if view.has_update:
                self.install(view.module)

    def _auto_update(self) -> None:
        if not self.settings.auto_update:
            return
        for view in self.views():
            if (view.has_update and not view.running and view.module.id not in self._auto_updated
                    and self.settings.prefs(view.module.id).auto_update):
                self._auto_updated.add(view.module.id)
                self.install(view.module)

    def _on_progress(self, module_id: str, value: float) -> None:
        if module_id in self.progress:
            self.progress[module_id] = value
            row = self.list_page.rows.get(module_id)
            module = self.module(module_id)
            if module:
                if row:
                    row.update_view(self.view(module))
                if self.detail_id == module_id:
                    self.detail_page.update_view(self.view(module))

    def _on_installed(self, module_id: str, info, error: str) -> None:
        self.progress.pop(module_id, None)
        was_installed = module_id in self._updating
        self._updating.discard(module_id)
        module = self.module(module_id)
        name = module.name if module else module_id
        if error and error != "cancel":
            self.toast.show_message(t("msg.install_failed", name=name, error=error), t("action.retry"),
                                    lambda: module and self.install(module), seconds=8)
        elif info:
            message = t("msg.updated", name=name, version=info.version) if was_installed else t("msg.installed", name=name)
            self.toast.show_message(message, t("action.open"), lambda: self.primary_action(module_id))
            self._notify(message)
        self.refresh()
        self._poll_running()

    def _on_running(self, running: set) -> None:
        self.running = set(running)
        self.refresh()

    def _on_action_failed(self, module_id: str, message: str) -> None:
        module = self.module(module_id)
        self.toast.show_message(t("msg.launch_failed", name=module.name if module else module_id, error=message))

    def _poll_running(self) -> None:
        if self.modules:
            self.tasks.poll_running(self.modules)

    # ---------- module sheet ----------

    def open_sheet(self, module_id: str) -> None:
        module = self.module(module_id)
        if module and self.manager.installed(module):
            folder = self.manager.folder(module)
            self.sheet.open(self.view(module), self.settings.prefs(module_id), folder, folder_size(folder))

    def _on_pref(self, module_id: str, name: str, value: bool) -> None:
        setattr(self.settings.prefs(module_id), name, value)
        self.settings.save()

    def open_module_settings(self, module_id: str) -> None:
        module = self.module(module_id)
        if not module:
            return
        self.sheet.close_sheet()
        view = self.view(module)
        self.tasks.run(module, lambda: self.manager.restart_with_settings(
            module, self.settings.language, module.supports_contract(view.version)))

    def uninstall(self, module_id: str) -> None:
        module = self.module(module_id)
        if not module:
            return
        answer = QMessageBox.question(self, "SmileyyHub", t("sheet.uninstall.confirm", name=module.name))
        if answer != QMessageBox.Yes:
            return
        self.sheet.close_sheet()
        self.manager.uninstall(module)
        self.running.discard(module_id)
        self.toast.show_message(t("msg.uninstalled", name=module.name))
        if self.detail_id == module_id:
            self.detail_page.update_view(self.view(module))
        self.refresh()

    # ---------- settings ----------

    def _on_setting(self, name: str, value) -> None:
        setattr(self.settings, name, value)
        self.settings.save()
        if name == "language":
            i18n.set_language(value)
            self.retranslate()
        elif name == "launch_at_login":
            autostart.set_enabled(bool(value))
        elif name == "auto_update" and value:
            self._auto_update()

    def retranslate(self) -> None:
        self.sidebar.retranslate()
        self.list_page.retranslate()
        self.update_all.setText(t("updates.all"))
        self.settings_page.build()
        self.refresh()

    def _open_folder(self) -> None:
        self.manager.root.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.manager.root)))

    def _notify(self, message: str) -> None:
        if not self.settings.notifications or self.isActiveWindow() or not QSystemTrayIcon.isSystemTrayAvailable():
            return
        tray = getattr(self, "_tray", None)
        if tray is None:
            from ..catalog import ASSETS
            from PySide6.QtGui import QIcon
            tray = self._tray = QSystemTrayIcon(QIcon(str(ASSETS / "icon.png")), self)
        tray.show()
        tray.showMessage("SmileyyHub", message, QSystemTrayIcon.Information, 5000)
        QTimer.singleShot(8000, tray.hide)

    # ---------- hub updates ----------

    def check_hub_update(self, manual: bool = False) -> None:
        if manual:
            self.tasks.load_catalog()
            self.toast.show_message(t("update.checking"), seconds=10)
        updates.check_in_background(REPO, APP_NAME, __version__,
                                    lambda r, e: self.hub_checked.emit(r, e, manual))

    def _on_hub_update(self, release, error, manual: bool) -> None:
        if release:
            self._hub_release = release
            if not self._hub_busy:
                self.sidebar.hub_update.show_version(release.version)  # stays until the hub is updated
            if (not manual and self.settings.auto_update_hub and not self._hub_busy and not self.progress
                    and release.sha256 and release.download_url.endswith((".zip", ".exe"))
                    and selfupdate.target() is not None):
                self.install_hub_update()
                return
            if manual or release.version != self._hub_notified:
                self._hub_notified = release.version  # the background check tells about one version only once
                self.toast.show_message(t("update.banner", version=release.version), t("update.install"),
                                        self.install_hub_update, seconds=20)
        elif manual:
            self.toast.show_message(error or t("update.latest", version=__version__))

    def install_hub_update(self) -> None:
        """Downloads the new hub, checks it, swaps it in and restarts. Without a writable app: the browser."""
        release = self._hub_release
        if release is None or self._hub_busy:
            return
        if selfupdate.target() is None:
            QDesktopServices.openUrl(QUrl(release.download_url))
            return
        self._hub_busy = True
        self.sidebar.hub_update.set_busy(t("update.downloading", percent=0))
        self.tasks.prepare_hub(release)

    def _on_hub_progress(self, fraction: float) -> None:
        self.sidebar.hub_update.set_busy(t("update.downloading", percent=int(fraction * 100)))

    def _on_hub_ready(self, new, error: str) -> None:
        old = selfupdate.target()
        if new is None or old is None:
            self._hub_busy = False
            self.sidebar.hub_update.set_busy("")
            self.toast.show_message(t("update.failed", error=error or t("err.unpack")), seconds=8)
            return
        if self.progress:
            # A module install started while the hub was downloading. Retry on the next check.
            self._hub_busy = False
            self.sidebar.hub_update.set_busy("")
            return
        self.sidebar.hub_update.set_busy(t("update.restarting"))
        try:
            selfupdate.install_and_restart(new, old)
        except OSError as exc:
            self._hub_busy = False
            self.sidebar.hub_update.set_busy("")
            self.toast.show_message(t("update.failed", error=exc), seconds=8)
            return
        QTimer.singleShot(300, QApplication.quit)

    # ---------- painting ----------

    def _animate_accent(self, target: QColor) -> None:
        if target == self._accent:
            return
        self._accent_anim.stop()
        self._accent_anim.setStartValue(self._accent)
        self._accent_anim.setEndValue(target)
        self._accent_anim.start()

    def _set_accent(self, value) -> None:
        self._accent = QColor(value)
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        paint_backdrop(painter, self.rect(), self._accent.name())

    def resizeEvent(self, event) -> None:
        if self.sheet.isVisible():
            self.sheet.setGeometry(self.rect())
        if self.toast.isVisible():
            self.toast.reposition()
        super().resizeEvent(event)
