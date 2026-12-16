"""Installing, updating, launching, stopping and removing modules.

Every module lives in its own folder, paths.modules_dir()/<id>/:
    macOS:   <App>.app            (unpacked from the release .zip with ditto, which keeps the app bundle intact)
    Windows: <Asset>.exe
    both:    module.json          (installed version, file name, checksum, date)

An install or update downloads into the cache, checks the SHA-256 that GitHub publishes for the file, unpacks
into <id>.new/ and only then swaps it in. An interrupted install never breaks the version already there.

Module contract (from the module version named in the catalog as `contract_since`):
    --settings          start normally and open the settings window right away
    --language en|pl    use this interface language (and save it)
Older module versions are started without arguments.
"""

from __future__ import annotations

import json
import os
import plistlib
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable, Optional

from . import legacy, net, paths
from .catalog import Module, Release
from .i18n import t

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")
MANIFEST = "module.json"


class InstallError(Exception):
    """An install, update or launch problem, with a message in the interface language."""


@dataclass
class Installed:
    version: str
    entry: str          # file name inside the module folder: Schowek.app or Schowek.exe
    asset: str
    sha256: str
    installed_at: float

    @classmethod
    def read(cls, folder: Path) -> Optional["Installed"]:
        try:
            data = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
            result = cls(version=str(data["version"]), entry=str(data["entry"]), asset=str(data.get("asset", "")),
                         sha256=str(data.get("sha256", "")), installed_at=float(data.get("installed_at", 0)))
        except (OSError, ValueError, KeyError, TypeError):
            return None
        return result if (folder / result.entry).exists() else None

    def write(self, folder: Path) -> None:
        (folder / MANIFEST).write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")


def parse_version(text: str) -> tuple[int, ...]:
    parts = []
    for piece in (text or "").lstrip("vV").split("."):
        digits = "".join(ch for ch in piece if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def is_newer(latest: str, current: str) -> bool:
    new, old = parse_version(latest.lower().partition("-rc.")[0]), parse_version(current.lower().partition("-rc.")[0])
    if not new or not old:
        return False
    width = max(len(new), len(old))
    new += (0,) * (width - len(new))
    old += (0,) * (width - len(old))
    if new != old:
        return new > old

    def stage(version):
        _, marker, number = version.lower().partition("-rc.")
        return (0, int(number)) if marker and number.isdigit() else (1, 0)

    return stage(latest) > stage(current)


def folder_size(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


class Manager:
    """Keeps track of installed modules. Long operations (install, update) are meant to run off the UI thread."""

    def __init__(self, root: Optional[Path] = None, runner: Callable = subprocess.Popen,
                 process_lister: Optional[Callable[[], Iterable]] = None) -> None:
        self.root = Path(root) if root else paths.modules_dir()
        self._runner = runner
        self._process_lister = process_lister

    # ---------- state ----------

    def folder(self, module: Module) -> Path:
        target = self.root / module.id
        old = legacy.OLD_IDS.get(module.id)
        if old and not target.exists() and (self.root / old).is_dir():
            return self.root / old  # not moved yet (the app was running): keep using the old folder
        return target

    def installed(self, module: Module) -> Optional[Installed]:
        return Installed.read(self.folder(module))

    def entry_path(self, module: Module) -> Optional[Path]:
        info = self.installed(module)
        return self.folder(module) / info.entry if info else None

    def has_update(self, module: Module, release: Optional[Release]) -> bool:
        info = self.installed(module)
        return bool(info and release and is_newer(release.version, info.version))

    def disk_usage(self, modules: Iterable[Module]) -> int:
        return sum(folder_size(self.folder(m)) for m in modules if self.installed(m))

    # ---------- install / update / uninstall ----------

    def install(self, module: Module, release: Release, on_progress: Optional[Callable[[float], None]] = None,
                should_cancel: Optional[Callable[[], bool]] = None, download: Callable = net.download) -> Installed:
        """Downloads and installs (or updates to) `release`. Raises InstallError or net.Cancelled."""
        asset = release.assets.get(module.asset_name())
        if not asset:
            raise InstallError(t("err.no_asset"))
        self.root.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(self.root).free
        if asset.size and free < asset.size * 3:
            raise InstallError(t("err.disk"))

        downloads = paths.cache_dir() / "downloads"
        archive = downloads / asset.name
        progress = (lambda done, total: on_progress(done / total if total else 0.0)) if on_progress else None
        try:
            sha = download(asset.url, archive, on_progress=progress, should_cancel=should_cancel,
                           expected_size=asset.size)
        except net.Cancelled:
            raise
        except net.NetError as error:
            raise InstallError(t("err.download", error=error)) from error
        try:
            if asset.sha256 and sha.lower() != asset.sha256.lower():
                raise InstallError(t("err.checksum"))
            stage = self.root / f"{module.id}.new"
            shutil.rmtree(stage, ignore_errors=True)
            stage.mkdir(parents=True)
            entry = self._unpack(archive, stage, module)
            info = Installed(version=release.version, entry=entry, asset=asset.name, sha256=sha,
                             installed_at=time.time())
            info.write(stage)
            self._swap(stage, self.folder(module))
            return info
        finally:
            archive.unlink(missing_ok=True)

    def _unpack(self, archive: Path, stage: Path, module: Module) -> str:
        if archive.suffix.lower() == ".exe":
            target = stage / f"{module.asset}.exe"
            shutil.copy2(archive, target)
            return target.name
        try:
            if IS_MAC:  # ditto keeps symlinks, permissions and code signatures inside the .app
                subprocess.run(["ditto", "-x", "-k", str(archive), str(stage)], check=True, capture_output=True)
            else:
                shutil.unpack_archive(str(archive), str(stage), "zip")
        except (subprocess.CalledProcessError, OSError, shutil.ReadError) as error:
            raise InstallError(t("err.unpack")) from error
        apps = sorted(p.name for p in stage.iterdir() if p.suffix == ".app")
        if not apps:
            raise InstallError(t("err.unpack"))
        if IS_MAC:  # files we download ourselves carry no quarantine flag, but make sure of it
            subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(stage / apps[0])], capture_output=True)
        return apps[0]

    def _swap(self, stage: Path, target: Path) -> None:
        old = target.with_name(target.name + ".old")
        shutil.rmtree(old, ignore_errors=True)
        if target.exists():
            target.rename(old)
        try:
            stage.rename(target)
        except OSError:
            if old.exists():
                old.rename(target)
            raise
        shutil.rmtree(old, ignore_errors=True)

    def uninstall(self, module: Module) -> None:
        if self.is_running(module):
            self.stop(module)
        shutil.rmtree(self.folder(module), ignore_errors=True)

    def cleanup(self) -> None:
        """Moves folders with pre-rename ids and removes leftovers of interrupted installs (<id>.new, <id>.old)."""
        if not self.root.exists():
            return
        legacy.migrate_modules(self.root)
        for leftover in self.root.iterdir():
            if leftover.suffix in (".new", ".old"):
                shutil.rmtree(leftover, ignore_errors=True)

    # ---------- processes ----------

    def executable(self, module: Module) -> Optional[Path]:
        """The program file itself: <App>.app/Contents/MacOS/<name> or <Asset>.exe."""
        entry = self.entry_path(module)
        if not entry:
            return None
        if entry.suffix == ".app":
            try:
                info = plistlib.loads((entry / "Contents" / "Info.plist").read_bytes())
                name = info.get("CFBundleExecutable") or entry.stem
            except (OSError, ValueError):
                name = entry.stem
            return entry / "Contents" / "MacOS" / name
        return entry

    def _processes(self) -> Iterable:
        if self._process_lister:
            return self._process_lister()
        import psutil
        return psutil.process_iter(["exe", "name"])

    def _matches(self, module: Module, process) -> bool:
        try:
            exe = (process.info.get("exe") if hasattr(process, "info") else process.exe()) or ""
        except Exception:
            return False
        if not exe:
            return False
        exe_path = os.path.normcase(os.path.abspath(exe))
        own = os.path.normcase(os.path.abspath(self.folder(module))) + os.sep
        if exe_path.startswith(own):
            return True
        # The same app started from elsewhere (e.g. a copy in /Applications) counts as running too.
        program = self.executable(module)
        if program and IS_MAC:
            bundle_tail = os.sep.join(Path(program).parts[-4:])  # Schowek.app/Contents/MacOS/Schowek
            return exe_path.endswith(os.path.normcase(os.sep + bundle_tail))
        return False

    def running_processes(self, module: Module) -> list:
        return [p for p in self._processes() if self._matches(module, p)]

    def is_running(self, module: Module) -> bool:
        return bool(self.running_processes(module))

    def launch(self, module: Module, settings: bool = False, language: Optional[str] = None,
               contract: bool = False) -> None:
        """Starts the module. With `contract`, passes --settings / --language (newer module versions)."""
        entry = self.entry_path(module)
        if not entry:
            raise InstallError(t("err.no_asset"))
        args: list[str] = []
        if contract:
            if language:
                args += ["--language", language]
            if settings:
                args += list(module.settings_args)
        try:
            if IS_MAC:
                command = ["open", "-a", str(entry)] + (["--args", *args] if args else [])
                self._runner(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif IS_WIN:
                flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                self._runner([str(entry), *args], creationflags=flags, cwd=str(entry.parent),
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                self._runner([str(entry), *args], start_new_session=True)
        except OSError as error:
            raise InstallError(str(error)) from error

    def stop(self, module: Module, timeout: float = 5.0) -> None:
        """Asks the module to quit, then forces it after `timeout` seconds."""
        processes = self.running_processes(module)
        for process in processes:
            try:
                process.terminate()
            except Exception:
                pass
        try:
            import psutil
            _gone, alive = psutil.wait_procs(processes, timeout=timeout)
        except Exception:
            alive = []
        for process in alive:
            try:
                process.kill()
            except Exception:
                pass

    def restart_with_settings(self, module: Module, language: Optional[str], contract: bool) -> None:
        """Opens the module's own settings window. A running module is restarted with --settings."""
        if contract and self.is_running(module):
            self.stop(module)
        self.launch(module, settings=True, language=language, contract=contract)
