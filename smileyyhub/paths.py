"""Where SmileyyHub keeps its settings and the installed modules.

Settings (small, roams with the user profile):
    macOS:   ~/Library/Application Support/SmileyyHub/
    Windows: %APPDATA%\\SmileyyHub\\
Modules (the downloaded apps, can be a few hundred MB):
    macOS:   ~/Library/Application Support/SmileyyHub/Modules/<id>/
    Windows: %LOCALAPPDATA%\\SmileyyHub\\Modules\\<id>\\
Tests and portable setups override both with SMILEYYHUB_CONFIG_DIR and SMILEYYHUB_DATA_DIR.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

CONFIG_ENV = "SMILEYYHUB_CONFIG_DIR"
DATA_ENV = "SMILEYYHUB_DATA_DIR"
NAME = "SmileyyHub"


def config_dir() -> Path:
    override = os.environ.get(CONFIG_ENV)
    if override:
        return Path(override)
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / NAME
    if sys.platform.startswith("win"):
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / NAME
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / NAME.lower()


def data_dir() -> Path:
    override = os.environ.get(DATA_ENV)
    if override:
        return Path(override)
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / NAME
    if sys.platform.startswith("win"):
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / NAME
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / NAME.lower()


def modules_dir() -> Path:
    return data_dir() / "Modules"


def cache_dir() -> Path:
    return data_dir() / "Cache"
