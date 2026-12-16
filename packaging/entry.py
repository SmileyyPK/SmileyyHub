"""Start point of the downloadable app (PyInstaller)."""
import os
import sys

if os.environ.get("SMOKE_TEST"):  # CI: does the packaged app have its modules, assets, fonts and certificates?
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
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
    if len(modules) != 13 or missing:
        sys.exit(f"catalog incomplete: {len(modules)} modules, missing icons {missing}")
    app = QApplication([])
    theme.apply(app)
    if theme.FONT_SANS != "Space Grotesk":
        sys.exit("site fonts missing")
    icon = SvgIcon(modules[0].icon_path, 64)
    if icon.grab().isNull():
        sys.exit("SVG rendering missing")
    Manager().cleanup()
    print("SmileyyHub", __version__, len(modules), "modules,", len(list(psutil.process_iter())), "processes, OK")
    sys.exit(0)

from smileyyhub.__main__ import main  # noqa: E402

sys.exit(main())
