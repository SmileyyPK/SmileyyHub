"""The window without network: catalog and releases are provided directly, the module manager is real (temp dir)."""

from unittest import mock

import pytest

from smileyyhub import catalog, i18n
from smileyyhub.catalog import Asset, Release
from smileyyhub.settings import Settings


@pytest.fixture
def window(qapp, tmp_path):
    from smileyyhub.modules import Manager
    from smileyyhub.ui import tasks
    from smileyyhub.ui.window import MainWindow
    with mock.patch.object(tasks.Tasks, "load_catalog"), mock.patch.object(tasks.Tasks, "poll_running"), \
            mock.patch.object(Settings, "save"):
        win = MainWindow(Settings(), Manager(tmp_path / "Modules", process_lister=lambda: []))
        win.releases = {m.id: Release("1.0.0", {m.asset_name(): Asset(m.asset_name(), "https://dl", 20 * 1048576)})
                        for m in win.modules}
        win.refresh()
        yield win
        win.close()


def visible_rows(win):
    return sorted(k for k, row in win.list_page.rows.items() if not row.isHidden())


def test_sections(window):
    assert visible_rows(window) == []  # nothing installed yet
    assert window.list_page.empty.isVisibleTo(window.list_page)
    window.show_section("discover")
    assert len(visible_rows(window)) == 10
    assert window.list_page.rows["schowek"].action.text() == "Install · 20 MB"
    window.show_section("updates")
    assert visible_rows(window) == []
    window.show_section("settings")
    assert window.stack.currentWidget() is window.settings_page


def test_search_filters_and_reports(window):
    window.show_section("discover")
    window.list_page.search.setText("clipboard")
    assert visible_rows(window) == ["schowek"]
    assert "clipboard" in window.list_page.subtitle.text()
    window.list_page.search.setText("zzzz")
    assert visible_rows(window) == []
    assert "zzzz" in window.list_page.empty_title.text()


def test_details_page_shows_shortcut_steps_and_requirements(window):
    window.open_details("schowek")
    assert window.stack.currentWidget() is window.detail_page
    texts = [w.text() for w in window.detail_page.findChildren(type(window.list_page.title))]
    assert "KEYBOARD SHORTCUT" in texts and "Show / hide the history" in texts
    assert any(t.startswith("Press Enter") for t in texts)
    assert "System requirements" in texts
    window.close_details()
    assert window.stack.currentWidget() is window.list_page


def test_progress_and_installed_state(window):
    module = window.module("fastqr")
    window.progress["fastqr"] = 0.42
    window.show_section("discover")
    assert window.list_page.rows["fastqr"].action.text() == "Installing 42%"
    window.progress.pop("fastqr")
    with mock.patch.object(window.manager, "installed", side_effect=lambda m: (
            mock.Mock(version="0.9.0") if m.id == "fastqr" else None)):
        window.refresh()
        assert window.view(module).has_update
        assert window.sidebar.buttons["updates"].badge == "1"
        window.show_section("updates")
        assert visible_rows(window) == ["fastqr"]


def test_language_switch_retranslates(window):
    window._on_setting("language", "pl")
    assert i18n.language() == "pl"
    assert window.sidebar.buttons["library"].text() == "Biblioteka"
    window.show_section("discover")
    assert window.list_page.title.text() == "Odkrywaj"
    assert window.list_page.rows["schowek"].action.text() == "Zainstaluj · 20 MB"
