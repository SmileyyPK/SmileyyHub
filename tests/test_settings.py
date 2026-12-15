import json

from smileyyhub.settings import ModulePrefs, Settings


def test_defaults_when_missing(tmp_path):
    s = Settings.load(tmp_path / "none.json")
    assert (s.language, s.launch_at_login, s.auto_update, s.notifications) == ("en", False, True, True)
    assert s.prefs("clipzy") == ModulePrefs(autostart=False, auto_update=True)


def test_round_trip(tmp_path):
    path = tmp_path / "settings.json"
    s = Settings(language="pl", launch_at_login=True, notifications=False)
    s.prefs("fastqr").autostart = True
    s.save(path)
    loaded = Settings.load(path)
    assert loaded.language == "pl" and loaded.launch_at_login and not loaded.notifications
    assert loaded.prefs("fastqr").autostart and loaded.prefs("fastqr").auto_update
    assert not (tmp_path / "settings.tmp").exists()


def test_broken_or_wrong_values_give_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{not json", encoding="utf-8")
    assert Settings.load(path) == Settings()
    path.write_text(json.dumps({"language": "xx", "auto_update": "yes", "modules": {"a": "b", "c": {"autostart": 1}}}),
                    encoding="utf-8")
    s = Settings.load(path)
    assert s.language == "en" and s.auto_update is True
    assert "a" not in s.modules and s.modules["c"].autostart is True


def test_pre_rename_module_ids_are_read_under_the_new_ones(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"modules": {
        "schowek": {"autostart": True, "auto_update": False},
        "tlumacz": {"autostart": True}, "translateit": {"autostart": False},
    }}))
    s = Settings.load(path)
    assert s.modules["clipzy"] == ModulePrefs(autostart=True, auto_update=False)
    assert s.modules["translateit"] == ModulePrefs(autostart=False)  # the entry under the new id wins
    assert "schowek" not in s.modules and "tlumacz" not in s.modules
