"""User settings saved as JSON in paths.config_dir()/settings.json.

Hub-wide choices (language, launch at login, automatic updates, notifications) and per-module choices
(start with the hub, automatic updates). A missing or broken file gives the defaults.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from . import i18n, legacy, paths


def settings_path() -> Path:
    return paths.config_dir() / "settings.json"


@dataclass
class ModulePrefs:
    autostart: bool = False
    auto_update: bool = True


@dataclass
class Settings:
    language: str = i18n.DEFAULT_LANGUAGE
    launch_at_login: bool = False
    auto_update: bool = True
    notifications: bool = True
    auto_update_hub: bool = True
    modules: dict[str, ModulePrefs] = field(default_factory=dict)

    def prefs(self, module_id: str) -> ModulePrefs:
        return self.modules.setdefault(module_id, ModulePrefs())

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Settings":
        path = path or settings_path()
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        result = cls()
        if data.get("language") in i18n.LANGUAGES:
            result.language = data["language"]
        for name in ("launch_at_login", "auto_update", "auto_update_hub", "notifications"):
            if isinstance(data.get(name), bool):
                setattr(result, name, data[name])
        if "auto_update_hub" not in data:
            result.auto_update_hub = result.auto_update
        modules = data.get("modules")
        if isinstance(modules, dict):
            for module_id, prefs in modules.items():
                if isinstance(module_id, str) and isinstance(prefs, dict):
                    if module_id in legacy.RENAMED:  # pre-rename id; a saved entry under the new id wins
                        module_id = legacy.new_id(module_id)
                        if module_id in modules:
                            continue
                    result.modules[module_id] = ModulePrefs(
                        autostart=bool(prefs.get("autostart", False)),
                        auto_update=bool(prefs.get("auto_update", True)))
        return result

    def save(self, path: Optional[Path] = None) -> None:
        path = Path(path or settings_path())
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)  # atomic: a crash never leaves half a file
        except OSError:
            pass  # an unwritable settings folder must not break the app
