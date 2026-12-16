"""The module catalog and the newest release of every module.

catalog.json (names, colours, shortcuts, how-to steps, requirements, screenshots) ships inside the app and is
refreshed from the main branch of github.com/SmileyyPK/SmileyyHub, so new modules and texts appear without a
hub update. Versions, download sizes and checksums come from each module's GitHub Releases.
"""

from __future__ import annotations

import json
import platform
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable, Optional

from . import net, paths
from .i18n import pick

ASSETS = Path(__file__).resolve().parent / "assets"
BUNDLED = ASSETS / "catalog.json"
REMOTE = "https://raw.githubusercontent.com/SmileyyPK/SmileyyHub/main/smileyyhub/assets/catalog.json"
RELEASE_API = "https://api.github.com/repos/SmileyyPK/{repo}/releases/latest"
FORMAT = 1
RELEASES_TTL = 5 * 60  # seconds a cached release list stays fresh (forced checks ignore it)


@dataclass(frozen=True)
class Shortcut:
    mac: str
    win: str
    what: dict

    def keys(self, system: Optional[str] = None) -> str:
        return self.win if (system or sys.platform).startswith("win") else self.mac

    def other_keys(self, system: Optional[str] = None) -> str:
        return self.mac if (system or sys.platform).startswith("win") else self.win


@dataclass(frozen=True)
class Module:
    id: str
    name: str
    repo: str
    asset: str
    hue: str
    tagline: dict
    steps: dict
    shortcuts: tuple[Shortcut, ...] = ()
    no_shortcut: Optional[dict] = None
    screenshots: tuple[dict, ...] = ()
    internet: Optional[dict] = None
    extra: Optional[dict] = None
    macos: Optional[dict] = None
    mac_universal: bool = False
    settings_args: tuple[str, ...] = ("--settings",)
    icon: str = ""
    contract_since: str = ""  # first module version that understands --settings / --language ("" = none yet)

    @property
    def icon_path(self) -> Path:
        return ASSETS / "modules" / self.icon

    def screenshot_path(self, shot: dict) -> Path:
        return ASSETS / "shots" / str(shot.get("file", ""))

    @property
    def github_url(self) -> str:
        return f"https://github.com/SmileyyPK/{self.repo}"

    def text_tagline(self) -> str:
        return pick(self.tagline)

    def text_steps(self) -> list[str]:
        return list(pick(self.steps, []))

    def asset_name(self, system: Optional[str] = None, machine: Optional[str] = None) -> str:
        """The file in Releases for this computer, e.g. 'Schowek-macOS-AppleSilicon.zip'."""
        system = system or sys.platform
        if system.startswith("win"):
            return f"{self.asset}-Windows.exe"
        if self.mac_universal:
            return f"{self.asset}-macOS.zip"
        machine = (machine or platform.machine()).lower()
        arch = "AppleSilicon" if machine in ("arm64", "aarch64") else "Intel"
        return f"{self.asset}-macOS-{arch}.zip"

    def supports_contract(self, version: str) -> bool:
        """Whether an installed version accepts --settings and --language."""
        from .modules import is_newer
        return bool(self.contract_since) and not is_newer(self.contract_since, version)

    def matches(self, query: str) -> bool:
        query = query.strip().lower()
        if not query:
            return True
        haystack = " ".join([self.name, self.id, *self.tagline.values(),
                             *(s.mac + " " + s.win for s in self.shortcuts)]).lower()
        return all(word in haystack for word in query.split())


@dataclass(frozen=True)
class Asset:
    name: str
    url: str
    size: int
    sha256: str = ""  # from GitHub's asset digest, empty when GitHub did not give one


@dataclass(frozen=True)
class Release:
    version: str
    assets: dict = field(default_factory=dict)  # name -> Asset
    page_url: str = ""
    published: str = ""


class CatalogError(Exception):
    pass


def _parse_module(raw: dict) -> Module:
    required = ("id", "name", "repo", "asset", "hue", "tagline", "steps")
    if not isinstance(raw, dict) or any(not raw.get(k) for k in required):
        raise CatalogError("a module is missing required fields")
    return Module(
        id=str(raw["id"]), name=str(raw["name"]), repo=str(raw["repo"]), asset=str(raw["asset"]),
        hue=str(raw["hue"]), tagline=dict(raw["tagline"]), steps=dict(raw["steps"]),
        shortcuts=tuple(Shortcut(str(s["mac"]), str(s["win"]), dict(s["what"])) for s in raw.get("shortcuts") or []),
        no_shortcut=raw.get("no_shortcut"), screenshots=tuple(raw.get("screenshots") or []),
        internet=raw.get("internet"), extra=raw.get("extra"), macos=raw.get("macos"),
        mac_universal=bool(raw.get("mac_universal")),
        settings_args=tuple(raw.get("settings_args") or ("--settings",)),
        icon=str(raw.get("icon") or f"{raw['id']}.svg"),
        contract_since=str(raw.get("contract_since") or ""))


def parse(data: dict) -> list[Module]:
    if not isinstance(data, dict) or data.get("format") != FORMAT or not isinstance(data.get("modules"), list):
        raise CatalogError("unknown catalog format")
    # Entries with "legacy_of" repeat a module under its pre-rename id for SmileyyHub 1.1.6 and older.
    modules = [_parse_module(m) for m in data["modules"] if not (isinstance(m, dict) and m.get("legacy_of"))]
    if len({m.id for m in modules}) != len(modules):
        raise CatalogError("duplicate module ids")
    return modules


def load_bundled() -> list[Module]:
    return parse(json.loads(BUNDLED.read_text(encoding="utf-8")))


def _cached_catalog() -> Path:
    return paths.cache_dir() / "catalog.json"


def load(fetch: Optional[Callable[[str], bytes]] = None) -> tuple[list[Module], bool]:
    """(modules, online). Tries GitHub, then the last downloaded copy, then the copy inside the app.

    Remote entries are only trusted for modules whose icon ships with this version of the app; a module added
    later shows up after the hub itself is updated.
    """
    fetch = fetch or net.get_bytes
    bundled = load_bundled()
    try:
        data = json.loads(fetch(REMOTE).decode("utf-8"))
        modules = parse(data)
        try:
            _cached_catalog().parent.mkdir(parents=True, exist_ok=True)
            _cached_catalog().write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        online = True
    except Exception:
        online = False
        try:
            modules = parse(json.loads(_cached_catalog().read_text(encoding="utf-8")))
        except Exception:
            modules = bundled
    known = {m.id: m for m in bundled}
    modules = [m for m in modules if m.id in known and m.icon_path.exists()] or bundled
    # An older cache or CDN response must not remove modules shipped by a newer hub.
    present = {m.id for m in modules}
    modules.extend(m for m in bundled if m.id not in present)
    return [_shipped_screenshots(m, known[m.id]) for m in modules], online


def _shipped_screenshots(module: Module, bundled: Module) -> Module:
    """Screenshots are files inside the app: a newer catalog may name ones this version doesn't have.
    Keep the ones we have; with none left, use the list this version was built with."""
    shots = tuple(s for s in module.screenshots if module.screenshot_path(s).is_file())
    return replace(module, screenshots=shots or bundled.screenshots)


# ---------- releases ----------

def _parse_release(data: dict) -> Release:
    tag = str(data.get("tag_name") or "")
    assets = {}
    for raw in data.get("assets") or []:
        name, url = raw.get("name"), raw.get("browser_download_url")
        if not name or not url:
            continue
        digest = str(raw.get("digest") or "")
        assets[name] = Asset(name=name, url=url, size=int(raw.get("size") or 0),
                             sha256=digest.split(":", 1)[1] if digest.startswith("sha256:") else "")
    return Release(version=tag.lstrip("vV"), assets=assets, page_url=str(data.get("html_url") or ""),
                   published=str(data.get("published_at") or ""))


def _releases_cache() -> Path:
    return paths.cache_dir() / "releases.json"


def latest_release(module: Module, fetch: Optional[Callable[[str], bytes]] = None) -> Release:
    """The newest release of one module, straight from GitHub. Raises net.NetError when offline."""
    fetch = fetch or net.get_json_bytes
    return _parse_release(json.loads(fetch(RELEASE_API.format(repo=module.repo)).decode("utf-8")))


def fallback_release(module: Module, tag: str) -> Release:
    """A release known only by its tag (from the free /releases/latest redirect), for when the API refuses.

    GitHub allows 60 API requests an hour per address; a first start of a fresh install asks once per module,
    so the limit can run out. The download link of a release follows a fixed pattern, so installing still works,
    just without the file size and checksum the API would give.
    """
    name = module.asset_name()
    url = f"https://github.com/SmileyyPK/{module.repo}/releases/download/{tag}/{name}"
    return Release(version=tag.lstrip("vV"), assets={name: Asset(name=name, url=url, size=0)},
                   page_url=f"https://github.com/SmileyyPK/{module.repo}/releases/tag/{tag}")


def _release_unchanged(module: Module, raw: dict, tag: str, now: float) -> bool:
    """True when the cached release is still the newest one and complete for this computer.

    `tag` comes from github.com's /releases/latest redirect, which is not counted in the API limit. A release
    still missing this computer's file (assets are uploaded one by one) is asked for again, at most every
    RELEASES_TTL seconds.
    """
    if not tag or tag != raw.get("tag_name"):
        return False
    if module.asset_name() in {a.get("name") for a in raw.get("assets") or []}:
        return True
    return now - float(raw.get("fetched") or 0) < RELEASES_TTL


def _latest_tags(modules: list[Module], latest_tag: Callable[[str], str]) -> dict:
    """Every module's newest tag at once (in parallel); a failed request keeps its exception."""
    def one(module: Module):
        try:
            return module.id, latest_tag(module.repo)
        except Exception as exc:
            return module.id, exc
    if not modules:
        return {}
    with ThreadPoolExecutor(max_workers=min(10, len(modules))) as pool:
        return dict(pool.map(one, modules))


def releases(modules: list[Module], fetch: Optional[Callable[[str], bytes]] = None, force: bool = False,
             now: Optional[float] = None, latest_tag: Optional[Callable[[str], str]] = None
             ) -> dict[str, Release]:
    """Newest release of every module. Uses a cache younger than RELEASES_TTL unless `force`.

    A forced check first reads each module's newest tag from github.com (free) and asks the API only for
    modules whose version changed, so checking every few minutes stays far below GitHub's limit.

    A module whose request fails keeps its last known release, so the list never goes empty while offline.
    """
    now = time.time() if now is None else now
    try:
        cached = json.loads(_releases_cache().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cached = {}
    fresh = not force and now - float(cached.get("time", 0)) < RELEASES_TTL
    stored: dict = cached.get("releases", {}) if isinstance(cached.get("releases"), dict) else {}
    result: dict[str, Release] = {}
    changed = False
    # Tags are free to read: every module when checking, and when the cache is fresh only those never fetched.
    wanted = [m for m in modules if not fresh or not stored.get(m.id)]
    tags = {} if fetch else _latest_tags(wanted, latest_tag or net.latest_tag)
    for module in modules:
        raw = stored.get(module.id)
        if fresh and raw:
            result[module.id] = _parse_release(raw)
            continue
        try:
            tag = tags.get(module.id)
            if isinstance(tag, Exception):
                raise tag
            if raw and not fetch and _release_unchanged(module, raw, tag or "", now):
                changed = True  # same version: no API request, nothing taken from GitHub's 60-an-hour limit
            else:
                data = json.loads((fetch or net.get_json_bytes)(RELEASE_API.format(repo=module.repo)).decode("utf-8"))
                stored[module.id] = {k: data.get(k) for k in ("tag_name", "html_url", "published_at")}
                stored[module.id]["assets"] = [{k: a.get(k) for k in ("name", "browser_download_url", "size",
                                                                      "digest")}
                                               for a in data.get("assets") or []]
                stored[module.id]["fetched"] = now
                changed = True
        except Exception:
            pass
        if stored.get(module.id):
            result[module.id] = _parse_release(stored[module.id])
        elif isinstance(tags.get(module.id), str) and tags[module.id]:
            result[module.id] = fallback_release(module, tags[module.id])  # not cached: the API is asked again later
    if changed:
        try:
            _releases_cache().parent.mkdir(parents=True, exist_ok=True)
            _releases_cache().write_text(json.dumps({"time": now, "releases": stored}), encoding="utf-8")
        except OSError:
            pass
    return result
