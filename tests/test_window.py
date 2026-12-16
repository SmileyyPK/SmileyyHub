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
    assert visible_rows(window) == sorted(m.id for m in catalog.load_bundled())
    assert window.list_page.rows["clipzy"].action.text() == "Install · 20 MB"
    window.show_section("updates")
    assert visible_rows(window) == []
    window.show_section("settings")
    assert window.stack.currentWidget() is window.settings_page


def test_search_filters_and_reports(window):
    window.show_section("discover")
    window.list_page.search.setText("clipboard")
    assert visible_rows(window) == ["clipzy"]
    assert "clipboard" in window.list_page.subtitle.text()
    window.list_page.search.setText("zzzz")
    assert visible_rows(window) == []
    assert "zzzz" in window.list_page.empty_title.text()


def test_details_page_shows_shortcut_steps_and_requirements(window):
    window.open_details("clipzy")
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
    assert window.list_page.rows["clipzy"].action.text() == "Zainstaluj · 20 MB"


def fake_install(window, module_id):
    from smileyyhub.modules import Installed
    folder = window.manager.folder(window.module(module_id))
    (folder / "App.app").mkdir(parents=True)
    Installed("1.0.0", "App.app", "App.zip", "", 0).write(folder)


def test_library_teaser_points_to_discover(window):
    fake_install(window, "repopolis")
    window.show_section("library")
    assert visible_rows(window) == ["repopolis"]
    page = window.list_page
    assert page.teaser.isVisibleTo(page) and page.teaser_title.text().endswith(f": {len(window.modules) - 1}")
    assert page.teaser_icons.count() == 5
    page.teaser_button.click()
    assert window.section == "discover" and not page.teaser.isVisibleTo(page)


def test_module_without_shortcut_shows_a_quiet_badge(window):
    row = window.list_page.rows["repopolis"]
    assert row.key.text() == "no shortcut" and "menu bar" in row.key.toolTip()
    i18n.set_language("pl")
    try:
        row.retranslate()
        assert row.key.text() == "bez skrótu"
    finally:
        i18n.set_language("en")


def test_update_says_updated_not_installed(window):
    from smileyyhub.modules import Installed
    fake_install(window, "repopolis")
    window._updating.add("repopolis")
    window.progress["repopolis"] = 1.0
    window._on_installed("repopolis", Installed("1.4.0", "App.app", "App.zip", "", 0), "")
    assert window.toast.text.text() == "Repopolis updated to 1.4.0"
    window._on_installed("repopolis", Installed("1.4.0", "App.app", "App.zip", "", 0), "")
    assert window.toast.text.text() == "Repopolis is installed"


def test_sheet_shows_version_and_links(window):
    fake_install(window, "repopolis")
    window.open_sheet("repopolis")
    texts = [w.text() for w in window.sheet.panel.findChildren(type(window.list_page.title))]
    buttons = [b.text() for b in window.sheet.panel.findChildren(type(window.list_page.teaser_button))]
    assert "Version" in texts and "v1.0.0" in texts
    assert "What's new" in buttons and "Show folder" in buttons
    window.sheet.close_sheet()


def test_number_shortcuts_switch_sections(window):
    from PySide6.QtGui import QShortcut
    keys = {s.key().toString(): s for s in window.findChildren(QShortcut)}
    keys["Ctrl+2"].activated.emit()
    assert window.section == "discover"
    keys["Ctrl+,"].activated.emit()
    assert window.stack.currentWidget() is window.settings_page
    with mock.patch.object(window.tasks, "load_releases") as load:
        keys["Ctrl+R"].activated.emit()
        load.assert_called_once()


def test_releases_rechecked_on_timer_and_focus(window):
    from smileyyhub.ui import window as window_module
    assert window._release_timer.isActive() and window._release_timer.interval() == window_module.RELEASES_EVERY_MS
    with mock.patch.object(window.tasks, "load_releases") as load:
        window._periodic_check()
        assert load.call_args.kwargs == {"force": True}
        load.reset_mock()
        window._last_release_check -= window_module.RECHECK_ON_FOCUS_S + 1
        with mock.patch.object(window, "isActiveWindow", return_value=True):
            window.changeEvent(window_module.QEvent(window_module.QEvent.ActivationChange))
        assert load.call_count == 1
        window.changeEvent(window_module.QEvent(window_module.QEvent.ActivationChange))  # just checked: no repeat
        assert load.call_count == 1


def test_background_hub_update_toast_only_once(window):
    from smileyyhub.updates import Release as HubRelease
    release = HubRelease("9.9.9", "https://page", "https://dl")
    with mock.patch.object(window.toast, "show_message") as toast:
        window._on_hub_update(release, "", False)
        window._on_hub_update(release, "", False)
        assert toast.call_count == 1
        window._on_hub_update(release, "", True)  # asked by hand: always answer
        assert toast.call_count == 2


def test_hub_update_card_stays_and_installs(window, tmp_path):
    from smileyyhub.ui import window as window_module
    from smileyyhub.updates import Release as HubRelease
    release = HubRelease("9.9.9", "https://page", "https://dl/SmileyyHub-macOS-AppleSilicon.zip")
    card = window.sidebar.hub_update
    assert card.isHidden()
    window._on_hub_update(release, "", False)
    assert not card.isHidden() and "9.9.9" in card.title.text()

    # Running from source (no writable app): the button opens the download, as before.
    with mock.patch.object(window_module.QDesktopServices, "openUrl") as opened:
        card.action.click()
        assert opened.call_count == 1

    # Packaged app: download in the background, then swap and quit.
    old = tmp_path / "SmileyyHub.app"
    with mock.patch.object(window_module.selfupdate, "target", return_value=old), \
            mock.patch.object(window.tasks, "prepare_hub") as prepare:
        card.action.click()
        prepare.assert_called_once_with(release)
        assert card.action.isHidden() and "0%" in card.detail.text()
        window._on_hub_progress(0.5)
        assert "50%" in card.detail.text()
        with mock.patch.object(window_module.selfupdate, "install_and_restart") as restart, \
                mock.patch.object(window_module.QTimer, "singleShot") as later:
            window._on_hub_ready(tmp_path / "new" / "SmileyyHub.app", "")
            restart.assert_called_once_with(tmp_path / "new" / "SmileyyHub.app", old)
            assert later.call_args[0][1] is window_module.QApplication.quit
        window._hub_busy = False
        window._on_hub_ready(None, "the downloaded file is damaged")  # failed: the button comes back
        assert not card.action.isHidden()


def test_pocketdeck_screenshots(window, qapp):
    from smileyyhub.widgets import RoundedImage
    window.open_details("pocketdeck")
    qapp.processEvents()
    images = window.detail_page.findChildren(RoundedImage)
    assert len(images) == 2 and all(not image._pixmap.isNull() for image in images)


def test_manual_check_from_worker_reaches_gui(window, qapp):
    from smileyyhub import updates
    from PySide6.QtTest import QTest
    release = updates.Release("9.9.9", "page", "download")
    with mock.patch.object(updates, "check", return_value=release), mock.patch.object(window.tasks, "load_catalog"):
        window.settings_page.check_updates.emit()
        for _ in range(50):
            QTest.qWait(10)
            if window._hub_release:
                break
        assert window._hub_release == release
        assert not window.sidebar.hub_update.isHidden()


def test_automatic_hub_update_requires_idle_verified_target(window):
    from smileyyhub import updates, selfupdate
    release = updates.Release("9.9.9", "page", "https://dl/hub.zip", sha256="a"*64)
    with mock.patch.object(selfupdate, "target", return_value=None) as target, \
            mock.patch.object(window.tasks, "prepare_hub") as prepare:
        window._on_hub_update(release, "", False)
        target.return_value = "hub.app"
        window.settings.auto_update_hub = False
        window._on_hub_update(release, "", False)
        window.settings.auto_update_hub = True
        window.progress["clipzy"] = 0.3
        window._on_hub_update(release, "", False)
        window.progress.clear()
        window._on_hub_update(updates.Release("9.9.9", "page", "https://dl/hub.zip"), "", False)
        prepare.assert_not_called()
        window._on_hub_update(release, "", False)
        window._on_hub_update(release, "", False)
        prepare.assert_called_once_with(release)
