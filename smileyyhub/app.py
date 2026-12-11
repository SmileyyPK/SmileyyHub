"""Starting SmileyyHub: one window per user (a second start brings the first one forward) or background mode.

    SmileyyHub                 the window
    SmileyyHub --settings      the window, on the Settings page
    SmileyyHub --background    start modules marked "Start with SmileyyHub", install pending module updates, quit
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys
from typing import Optional, Sequence

from . import __version__, catalog, i18n, theme
from .modules import Manager
from .settings import Settings

SERVER = "SmileyyHub-" + "".join(ch for ch in getpass.getuser() if ch.isalnum())


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="SmileyyHub", description="One library for all Smileyy apps.")
    parser.add_argument("--background", action="store_true", help="start autostart modules, update, quit")
    parser.add_argument("--settings", action="store_true", help="open the Settings page")
    parser.add_argument("--language", choices=sorted(i18n.LANGUAGES), help="interface language (saved)")
    parser.add_argument("--version", action="version", version=f"SmileyyHub {__version__}")
    # macOS may add -psn_… when started from Finder; ignore anything unknown.
    args, _unknown = parser.parse_known_args(list(argv) if argv is not None else sys.argv[1:])
    return args


def run_background(settings: Settings, manager: Optional[Manager] = None) -> int:
    """Login-time work without a window."""
    manager = manager or Manager()
    manager.cleanup()
    modules, _online = catalog.load()
    installed = [m for m in modules if manager.installed(m)]
    if settings.auto_update and installed:
        releases = catalog.releases(installed)
        for module in installed:
            release = releases.get(module.id)
            if (release and manager.has_update(module, release) and settings.prefs(module.id).auto_update
                    and not manager.is_running(module)):
                try:
                    manager.install(module, release)
                except Exception:
                    pass  # the window shows the update again next time
    for module in installed:
        if settings.prefs(module.id).autostart and not manager.is_running(module):
            info = manager.installed(module)
            try:
                manager.launch(module, language=settings.language,
                               contract=bool(info and module.supports_contract(info.version)))
            except Exception:
                pass
    return 0


def run(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    settings = Settings.load()
    if args.language:
        settings.language = args.language
        settings.save()
    i18n.set_language(settings.language)
    if args.background:
        return run_background(settings)

    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QIcon
    from PySide6.QtNetwork import QLocalServer, QLocalSocket
    from PySide6.QtWidgets import QApplication

    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName("SmileyyHub")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("Smileyy")

    socket = QLocalSocket()
    socket.connectToServer(SERVER)
    if socket.waitForConnected(300):  # already open: bring that window forward instead
        socket.write(b"settings" if args.settings else b"show")
        socket.waitForBytesWritten(300)
        socket.disconnectFromServer()
        return 0

    theme.apply(app)
    app.setWindowIcon(QIcon(str(catalog.ASSETS / "icon.png")))
    from .ui.window import MainWindow
    window = MainWindow(settings)

    def bring_forward(command: bytes = b"show") -> None:
        if command.startswith(b"settings"):
            window.show_section("settings")
        window.showNormal()
        window.raise_()
        window.activateWindow()

    server = QLocalServer()
    QLocalServer.removeServer(SERVER)
    if server.listen(SERVER):
        def on_connection() -> None:
            client = server.nextPendingConnection()
            client.waitForReadyRead(300)
            bring_forward(bytes(client.readAll()))
            client.disconnectFromServer()
        server.newConnection.connect(on_connection)
    window._server = server  # keep alive with the window

    if args.settings:
        window.show_section("settings")
    window.show()
    QTimer.singleShot(0, window.raise_)
    return app.exec()
