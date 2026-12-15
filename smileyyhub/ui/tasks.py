"""Background work for the window: catalog and releases, installs with progress, and the running-module poll.

Work runs in Python threads; results come back to the UI thread through Qt signals (queued connections).
"""

from __future__ import annotations

import threading
from typing import Callable, Optional

from PySide6.QtCore import QObject, Signal

from .. import catalog, net, selfupdate
from ..catalog import Module, Release
from ..modules import InstallError, Manager


class Tasks(QObject):
    catalog_loaded = Signal(list, bool)          # modules, online
    releases_loaded = Signal(dict)               # id -> Release
    install_progress = Signal(str, float)        # id, 0..1
    install_done = Signal(str, object, str)      # id, Installed or None, error ("" = ok, "cancel" = cancelled)
    running_changed = Signal(set)                # ids of running modules
    action_failed = Signal(str, str)             # id, message
    hub_progress = Signal(float)                 # 0..1 of the hub update download
    hub_ready = Signal(object, str)              # unpacked new hub (Path) or None, error

    def __init__(self, manager: Manager, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self.manager = manager
        self._cancel: dict[str, threading.Event] = {}
        self._poll_busy = False
        self._last_running: Optional[set] = None

    @staticmethod
    def _spawn(work: Callable[[], None], name: str) -> None:
        threading.Thread(target=work, name=name, daemon=True).start()

    def load_catalog(self) -> None:
        def work() -> None:
            modules, online = catalog.load()
            self.catalog_loaded.emit(modules, online)
        self._spawn(work, "catalog")

    def load_releases(self, modules: list[Module], force: bool = False) -> None:
        def work() -> None:
            self.releases_loaded.emit(catalog.releases(modules, force=force))
        self._spawn(work, "releases")

    def installing(self, module_id: str) -> bool:
        return module_id in self._cancel

    def install(self, module: Module, release: Release) -> None:
        if module.id in self._cancel:
            return
        cancel = threading.Event()
        self._cancel[module.id] = cancel

        def work() -> None:
            info, error = None, ""
            try:
                if self.manager.is_running(module) and self.manager.installed(module):
                    self.manager.stop(module)
                info = self.manager.install(module, release,
                                            on_progress=lambda p: self.install_progress.emit(module.id, p),
                                            should_cancel=cancel.is_set)
            except net.Cancelled:
                error = "cancel"
            except InstallError as exc:
                error = str(exc)
            except Exception as exc:  # an install must never take the window down
                error = exc.__class__.__name__
            finally:
                self._cancel.pop(module.id, None)
            self.install_done.emit(module.id, info, error)
        self._spawn(work, f"install-{module.id}")

    def prepare_hub(self, release) -> None:
        """Downloads and checks a new SmileyyHub (selfupdate.prepare) off the UI thread."""
        def work() -> None:
            new, error = None, ""
            try:
                new = selfupdate.prepare(release, on_progress=self.hub_progress.emit)
            except selfupdate.SelfUpdateError as exc:
                error = str(exc)
            except Exception as exc:  # the update must never take the window down
                error = exc.__class__.__name__
            self.hub_ready.emit(new, error)
        self._spawn(work, "hub-update")

    def cancel(self, module_id: str) -> None:
        event = self._cancel.get(module_id)
        if event:
            event.set()

    def run(self, module: Module, action: Callable[[], None]) -> None:
        """Launch/stop/settings off the UI thread (stopping waits for the module to quit)."""
        def work() -> None:
            try:
                action()
            except Exception as exc:
                self.action_failed.emit(module.id, str(exc))
            self.poll_running(self._modules_for_poll, force=True)
        self._spawn(work, f"action-{module.id}")

    _modules_for_poll: list[Module] = []

    def poll_running(self, modules: list[Module], force: bool = False) -> None:
        self._modules_for_poll = modules
        if self._poll_busy and not force:
            return
        self._poll_busy = True

        def work() -> None:
            try:
                running = {m.id for m in modules if self.manager.installed(m) and self.manager.is_running(m)}
            except Exception:
                running = set()
            finally:
                self._poll_busy = False
            if running != self._last_running:
                self._last_running = running
                self.running_changed.emit(running)
        self._spawn(work, "poll")
