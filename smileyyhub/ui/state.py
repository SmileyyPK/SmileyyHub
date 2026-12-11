"""What the window knows about one module at a given moment, and how it is shown (status, button, sizes)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .. import theme
from ..catalog import Module, Release
from ..i18n import t
from ..modules import Installed, is_newer


@dataclass(frozen=True)
class ModuleView:
    module: Module
    installed: Optional[Installed] = None
    release: Optional[Release] = None
    running: bool = False
    progress: Optional[float] = None   # 0..1 while installing or updating

    @property
    def is_installed(self) -> bool:
        return self.installed is not None

    @property
    def has_update(self) -> bool:
        return bool(self.installed and self.release and is_newer(self.release.version, self.installed.version))

    @property
    def download_size(self) -> int:
        if not self.release:
            return 0
        asset = self.release.assets.get(self.module.asset_name())
        return asset.size if asset else 0

    @property
    def available(self) -> bool:
        """False only when we know the release and it has no file for this system."""
        return self.release is None or self.module.asset_name() in self.release.assets

    @property
    def version(self) -> str:
        if self.installed:
            return self.installed.version
        return self.release.version if self.release else ""

    def size_text(self) -> str:
        size = self.download_size
        if not size:
            return ""
        mb = size / 1048576
        return t("size.mb", size=f"{mb:.0f}" if mb >= 1 else f"{mb:.1f}")

    def meta(self) -> str:
        parts = []
        if self.has_update:
            parts.append(f"v{self.installed.version} → {self.release.version}")
        elif self.version:
            parts.append(f"v{self.version}")
        if self.size_text():
            parts.append(self.size_text())
        return " · ".join(parts)

    def status(self) -> tuple[str, str]:
        """(text, colour) of the status pill."""
        if self.progress is not None:
            return t("state.installing"), theme.RED
        if not self.is_installed:
            return (t("state.get"), theme.MUTED) if self.available else (t("state.unavailable"), theme.DIM)
        if self.has_update:
            return t("state.update"), theme.RED
        if self.running:
            return t("state.running"), theme.SUCCESS
        return t("state.ready"), theme.MUTED
