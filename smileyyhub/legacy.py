"""Module ids from before the apps got English names (SmileyyHub 1.1.6 and older).

The ids name the module folders and the per-module settings, so the hub moves both over once.
A folder whose app is still running stays where it is: Manager.folder() keeps using it and the
move is retried at the next start.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Iterable, Optional

RENAMED = {
    "tlumacz": "translateit",
    "schowek": "clipzy",
    "sprzatacz": "sweepit",
    "zastepstwa": "classping",
    "kodopolis": "repopolis",
}
OLD_IDS = {new: old for old, new in RENAMED.items()}


def new_id(module_id: str) -> str:
    return RENAMED.get(module_id, module_id)


def _running_exes() -> list[str]:
    try:
        import psutil
    except ImportError:
        return []
    exes = []
    for process in psutil.process_iter(["exe"]):
        try:
            exe = process.info.get("exe")
        except Exception:
            continue
        if exe:
            exes.append(os.path.normcase(os.path.abspath(exe)))
    return exes


def migrate_modules(root: Path, running: Optional[Callable[[], Iterable[str]]] = None) -> list[str]:
    """Renames <root>/<old id> to <root>/<new id>. Returns the new ids that were moved."""
    moved = []
    if not root.is_dir():
        return moved
    exes: Optional[list[str]] = None
    for old, new in RENAMED.items():
        source, target = root / old, root / new
        if not source.is_dir() or target.exists():
            continue
        if exes is None:
            exes = list((running or _running_exes)())
        prefix = os.path.normcase(os.path.abspath(source)) + os.sep
        if any(exe.startswith(prefix) for exe in exes):
            continue  # in use: try again next time
        try:
            source.rename(target)
        except OSError:
            continue
        moved.append(new)
    return moved
