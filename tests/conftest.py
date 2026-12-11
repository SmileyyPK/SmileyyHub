import os
import sys
import tempfile

import pytest

if sys.platform != "darwin":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # CI: windows without a screen
# Tests never read or overwrite the user's real settings or modules.
os.environ["SMILEYYHUB_CONFIG_DIR"] = tempfile.mkdtemp(prefix="smileyyhub-config-")
os.environ["SMILEYYHUB_DATA_DIR"] = tempfile.mkdtemp(prefix="smileyyhub-data-")
os.environ["SMILEYY_NO_UPDATE_CHECK"] = "1"

from smileyyhub import i18n  # noqa: E402


@pytest.fixture(autouse=True)
def default_language():
    """Every test starts in English (the default) and leaves no other language behind."""
    i18n.set_language("en")
    yield
    i18n.set_language("en")


@pytest.fixture(scope="session")
def qapp():
    from PySide6.QtWidgets import QApplication

    from smileyyhub import theme
    app = QApplication.instance() or QApplication([])
    theme.apply(app)
    return app
