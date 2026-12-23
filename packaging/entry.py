"""Start point of the downloadable app (PyInstaller)."""
import os
import sys

if os.environ.get("SMOKE_TEST"):  # CI: does the packaged app have its modules, assets, fonts and certificates?
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from pathlib import Path
    from tempfile import TemporaryDirectory
    import certifi
    import psutil
    from PySide6.QtNetwork import QLocalServer  # noqa: F401
    from PySide6.QtWidgets import QApplication

    from smileyyhub import __version__, catalog, theme
    from smileyyhub.modules import Manager
    from smileyyhub.ui.window import MainWindow  # noqa: F401
    from smileyyhub.widgets import SvgIcon

    if not os.path.exists(certifi.where()):
        sys.exit("certifi certificates missing")
    modules = catalog.load_bundled()
    missing = [m.id for m in modules if not m.icon_path.exists()]
    deck = next((m for m in modules if m.id == "pocketdeck"), None)
    if not deck or len(deck.screenshots) != 2 or not all(deck.screenshot_path(s).is_file() for s in deck.screenshots):
        sys.exit("PocketDeck screenshots missing")
    missing += [s["file"] for m in modules for s in m.screenshots if not m.screenshot_path(s).is_file()]
    if len(modules) < 16 or missing:
        sys.exit(f"catalog incomplete: {len(modules)} modules, missing pictures {missing}")
    app = QApplication([])
    theme.apply(app)
    if theme.FONT_SANS != "Space Grotesk":
        sys.exit("site fonts missing")
    icon = SvgIcon(modules[0].icon_path, 64)
    if icon.grab().isNull():
        sys.exit("SVG rendering missing")
    with TemporaryDirectory() as tmp:
        Manager(Path(tmp)).cleanup()
    print("SmileyyHub", __version__, len(modules), "modules,", psutil.Process().pid, "PID, OK")
    sys.exit(0)

from smileyyhub.__main__ import main  # noqa: E402

sys.exit(main())
