import json

import pytest

from smileyyhub import catalog, net
from smileyyhub.catalog import CatalogError


@pytest.fixture
def modules():
    return catalog.load_bundled()


def test_bundled_catalog_has_all_apps(modules):
    expected = ["downloadly", "seethemusic", "repopolis", "macfriend", "usefulbar", "fastqr",
                                       "clipzy", "translateit", "classping", "sweepit", "whatsrunning",
                "netlens", "retrohubby", "windowhop", "stickyy"]
    if all((catalog.ASSETS / "shots" / f"pocketdeck-{i}.jpg").is_file() for i in [1,2]):
        expected.append("pocketdeck")
    assert [m.id for m in modules] == expected


def test_every_module_is_complete_in_both_languages(modules):
    for m in modules:
        assert m.icon_path.exists(), m.id
        assert m.hue.startswith("#") and len(m.hue) == 7
        assert m.tagline["en"] and m.tagline["pl"], m.id
        assert len(m.steps["en"]) == len(m.steps["pl"]) >= 3, m.id
        assert m.shortcuts or m.no_shortcut, m.id
        for shortcut in m.shortcuts:
            assert shortcut.mac and shortcut.win and shortcut.what["en"] and shortcut.what["pl"]
        if m.no_shortcut:
            assert m.no_shortcut["en"] and m.no_shortcut["pl"]
        for shot in m.screenshots:
            assert m.screenshot_path(shot).exists(), shot
            assert shot["alt"]["en"] and shot["alt"]["pl"]
        assert m.internet["en"] and m.internet["pl"]


def test_asset_names(modules):
    by_id = {m.id: m for m in modules}
    assert by_id["clipzy"].asset_name("darwin", "arm64") == "Clipzy-macOS-AppleSilicon.zip"
    assert by_id["clipzy"].asset_name("darwin", "x86_64") == "Clipzy-macOS-Intel.zip"
    assert by_id["clipzy"].asset_name("win32") == "Clipzy-Windows.exe"
    assert by_id["fastqr"].asset_name("darwin", "x86_64") == "FastQR-macOS.zip"
    assert by_id["translateit"].asset_name("win32") == "TranslateIT-Windows.exe"


def test_search_matches_name_tagline_and_shortcut(modules):
    by_id = {m.id: m for m in modules}
    assert by_id["clipzy"].matches("clipboard")
    assert by_id["clipzy"].matches("CLIPZY")
    assert by_id["clipzy"].matches("historią")
    assert by_id["usefulbar"].matches("alt+space")
    assert not by_id["clipzy"].matches("youtube")
    assert by_id["clipzy"].matches("  ")


def test_shortcut_keys_follow_the_system(modules):
    shortcut = {m.id: m for m in modules}["clipzy"].shortcuts[0]
    assert shortcut.keys("darwin") == "⌃⌘V" and shortcut.keys("win32") == "Ctrl+Alt+V"
    assert shortcut.other_keys("darwin") == "Ctrl+Alt+V"


def test_contract_support():
    modules = catalog.load_bundled()
    assert all(m.contract_since for m in modules)  # every module understands --settings / --language
    from dataclasses import replace
    module = replace(modules[0], contract_since="1.4.0")
    assert module.supports_contract("1.4.0") and module.supports_contract("1.10.0")
    assert not module.supports_contract("1.3.9")
    assert not replace(module, contract_since="").supports_contract("9.9.9")  # no contract: no arguments


def test_parse_rejects_bad_catalogs():
    with pytest.raises(CatalogError):
        catalog.parse({"format": 99, "modules": []})
    with pytest.raises(CatalogError):
        catalog.parse({"format": 1, "modules": [{"id": "x"}]})
    good = json.loads(catalog.BUNDLED.read_text(encoding="utf-8"))
    good["modules"].append(good["modules"][0])
    with pytest.raises(CatalogError):
        catalog.parse(good)


def test_load_prefers_remote_and_falls_back_offline():
    data = json.loads(catalog.BUNDLED.read_text(encoding="utf-8"))
    data["modules"][0]["tagline"]["en"] = "Fresh text from GitHub"
    data["modules"].append(dict(data["modules"][1], id="unknown-new-app"))
    modules, online = catalog.load(fetch=lambda url: json.dumps(data).encode())
    assert online and modules[0].tagline["en"] == "Fresh text from GitHub"
    assert "unknown-new-app" not in [m.id for m in modules]  # no icon in this version of the app

    def offline(url):
        raise net.NetError("offline")
    modules, online = catalog.load(fetch=offline)
    assert not online and modules[0].tagline["en"] == "Fresh text from GitHub"  # last downloaded copy



def test_remote_screenshots_must_ship_with_the_app():
    data = json.loads(catalog.BUNDLED.read_text(encoding="utf-8"))
    bundled = catalog.load_bundled()
    data["modules"][0]["screenshots"] = [{"file": "made-later.jpg", "alt": {"en": "x", "pl": "x"}}]
    data["modules"][1]["screenshots"] = data["modules"][1]["screenshots"] + [{"file": "made-later.jpg", "alt": {"en": "x", "pl": "x"}}]
    modules, _ = catalog.load(fetch=lambda url: json.dumps(data).encode())
    assert modules[0].screenshots == bundled[0].screenshots  # none of the remote files ship: keep our own
    assert modules[1].screenshots == bundled[1].screenshots  # unknown file dropped
    assert all(m.screenshot_path(s).is_file() for m in modules for s in m.screenshots)

def release_json(tag, name="Schowek-Windows.exe", size=100):
    return json.dumps({"tag_name": tag, "html_url": "https://github.com/x", "assets": [
        {"name": name, "browser_download_url": "https://dl/" + name, "size": size,
         "digest": "sha256:" + "ab" * 32}]}).encode()


def test_releases_parse_cache_and_survive_errors(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog.paths, "cache_dir", lambda: tmp_path)
    modules = [m for m in catalog.load_bundled() if m.id in ("clipzy", "fastqr")]
    calls = []

    def fetch(url):
        calls.append(url)
        if "FastQR" in url:
            raise net.NetError("offline")
        return release_json("v1.4.0")
    result = catalog.releases(modules, fetch=fetch, now=1000)
    assert set(result) == {"clipzy"}
    asset = result["clipzy"].assets["Schowek-Windows.exe"]
    assert result["clipzy"].version == "1.4.0" and asset.size == 100 and asset.sha256 == "ab" * 32

    calls.clear()
    result = catalog.releases(modules, fetch=fetch, now=1000 + 60)  # fresh cache: only the missing one is asked
    assert result["clipzy"].version == "1.4.0" and len(calls) == 1 and "FastQR" in calls[0]

    result = catalog.releases(modules, fetch=lambda url: (_ for _ in ()).throw(net.NetError("x")), force=True,
                              now=99999)
    assert result["clipzy"].version == "1.4.0"  # offline: the last known release stays


def test_forced_check_asks_api_only_when_version_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog.paths, "cache_dir", lambda: tmp_path)
    module = next(m for m in catalog.load_bundled() if m.id == "clipzy")
    name = module.asset_name()
    api = []

    def fetch_api(url, tag):
        api.append(tag)
        return release_json(tag, name=name)
    monkeypatch.setattr(catalog.net, "get_json_bytes", lambda url: fetch_api(url, current["tag"]))
    current = {"tag": "v1.4.0"}
    tag = lambda repo: current["tag"]
    assert catalog.releases([module], force=True, now=1000, latest_tag=tag)["clipzy"].version == "1.4.0"
    assert catalog.releases([module], force=True, now=1001, latest_tag=tag)["clipzy"].version == "1.4.0"
    assert api == ["v1.4.0"]  # same tag on github.com: no second API request
    current["tag"] = "v1.5.0"
    assert catalog.releases([module], force=True, now=1002, latest_tag=tag)["clipzy"].version == "1.5.0"
    assert api == ["v1.4.0", "v1.5.0"]


def test_release_missing_this_computers_file_is_asked_again(tmp_path):
    module = next(m for m in catalog.load_bundled() if m.id == "clipzy")
    raw = {"tag_name": "v1.4.0", "assets": [{"name": "Other.zip"}], "fetched": 1000}
    assert catalog._release_unchanged(module, raw, "v1.4.0", now=1000 + 60)  # just asked: wait a little
    assert not catalog._release_unchanged(module, raw, "v1.4.0", now=1000 + catalog.RELEASES_TTL + 1)
    assert not catalog._release_unchanged(module, raw, "", now=1001)  # tag unknown: use the API


def test_pre_rename_aliases_serve_old_hubs_and_are_skipped_here():
    from smileyyhub import legacy
    data = json.loads(catalog.BUNDLED.read_text(encoding="utf-8"))
    aliases = {m["id"]: m for m in data["modules"] if m.get("legacy_of")}
    assert {old: m["legacy_of"] for old, m in aliases.items()} == legacy.RENAMED
    for old, entry in aliases.items():
        assert entry["icon"] == f"{old}.svg"  # files that SmileyyHub 1.1.6 and older ship with
        assert all(s["file"].startswith(f"{old}-") for s in entry["screenshots"])
    ids = {m.id for m in catalog.parse(data)}
    assert not ids & set(aliases) and set(legacy.RENAMED.values()) <= ids


def test_rate_limited_api_still_gives_an_installable_release(tmp_path, monkeypatch):
    """A fresh install whose address used up GitHub's 60 API requests an hour can still install modules."""
    monkeypatch.setattr(catalog.paths, "cache_dir", lambda: tmp_path)
    module = next(m for m in catalog.load_bundled() if m.id == "retrohubby")

    def refused(url):
        raise net.NetError("HTTP 403", status=403)
    monkeypatch.setattr(catalog.net, "get_json_bytes", refused)
    result = catalog.releases([module], force=True, now=1000, latest_tag=lambda repo: "v0.3.1")
    release = result["retrohubby"]
    asset = release.assets[module.asset_name()]
    assert release.version == "0.3.1"
    assert asset.url == f"https://github.com/SmileyyPK/RetroHubby/releases/download/v0.3.1/{module.asset_name()}"
    assert not (tmp_path / "releases.json").exists()  # not cached: the API is asked again next time

    # once the API answers again, the full release (size and checksum) replaces the guess
    monkeypatch.setattr(catalog.net, "get_json_bytes", lambda url: release_json("v0.3.1", name=module.asset_name()))
    full = catalog.releases([module], force=True, now=2000, latest_tag=lambda repo: "v0.3.1")["retrohubby"]
    assert full.assets[module.asset_name()].size == 100


def test_old_cache_cannot_hide_new_bundled_module(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog.paths, "cache_dir", lambda: tmp_path)
    data = json.loads(catalog.BUNDLED.read_text(encoding="utf-8"))
    data["modules"] = [m for m in data["modules"] if m["id"] != "pocketdeck"]
    (tmp_path / "catalog.json").write_text(json.dumps(data), encoding="utf-8")
    modules, online = catalog.load(fetch=lambda url: b"")
    assert not online and "pocketdeck" in {m.id for m in modules}
