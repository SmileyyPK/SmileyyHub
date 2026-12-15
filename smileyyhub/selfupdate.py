"""SmileyyHub updating itself: download the new version, check it, swap it in and start it again.

1. `prepare` downloads the release file for this computer into the cache, checks the SHA-256 that GitHub
   publishes for it and unpacks it next to the download (macOS: SmileyyHub.app with ditto, Windows: the .exe).
2. `install_and_restart` starts a small helper script and the hub quits. The script waits until the old hub
   has exited, puts the new version where the old one was (the old one is kept until the swap succeeds) and
   opens it.

Only a packaged hub in a folder it can write to updates itself. Otherwise (running from source, a read-only
copy, a quarantined app macOS started from a temporary location) `target()` is None and the hub opens the
download in the browser instead, as before.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable, Optional

from . import net, paths
from .i18n import t
from .updates import Release

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")
STAGE = "hub-update"


class SelfUpdateError(Exception):
    """A problem with the hub update, with a message in the interface language."""


def target(executable: Optional[str] = None, frozen: Optional[bool] = None) -> Optional[Path]:
    """The file the update replaces (SmileyyHub.app or SmileyyHub.exe), or None when the hub can't do it."""
    if not (getattr(sys, "frozen", False) if frozen is None else frozen):
        return None
    exe = Path(executable or sys.executable).resolve()
    if IS_MAC:
        app = next((p for p in exe.parents if p.suffix == ".app"), None)
        if app is None or "/AppTranslocation/" in str(app):
            return None
        found = app
    elif IS_WIN:
        found = exe
    else:
        return None
    return found if os.access(found.parent, os.W_OK) and os.access(found, os.W_OK) else None


def prepare(release: Release, on_progress: Optional[Callable[[float], None]] = None,
            should_cancel: Optional[Callable[[], bool]] = None, download: Callable = net.download,
            unpack: Optional[Callable[[Path, Path], None]] = None) -> Path:
    """Downloads and checks the new version; returns the unpacked SmileyyHub.app or SmileyyHub.exe."""
    if not release.download_url.endswith((".zip", ".exe")):
        raise SelfUpdateError(t("err.no_asset"))
    stage = paths.cache_dir() / STAGE
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    archive = stage / release.download_url.rsplit("/", 1)[1]
    progress = (lambda done, total: on_progress(done / total if total else 0.0)) if on_progress else None
    try:
        sha = download(release.download_url, archive, on_progress=progress, should_cancel=should_cancel,
                       expected_size=release.size)
    except net.Cancelled:
        raise
    except net.NetError as error:
        raise SelfUpdateError(t("err.download", error=error)) from error
    if release.sha256 and sha.lower() != release.sha256.lower():
        archive.unlink(missing_ok=True)
        raise SelfUpdateError(t("err.checksum"))
    if archive.suffix.lower() == ".exe":
        return archive
    out = stage / "new"
    out.mkdir()
    try:
        (unpack or _unpack)(archive, out)
    except (subprocess.CalledProcessError, OSError, shutil.ReadError) as error:
        raise SelfUpdateError(t("err.unpack")) from error
    finally:
        archive.unlink(missing_ok=True)
    apps = sorted(p for p in out.iterdir() if p.suffix == ".app")
    if not apps:
        raise SelfUpdateError(t("err.unpack"))
    return apps[0]


def _unpack(archive: Path, out: Path) -> None:
    if IS_MAC:  # ditto keeps symlinks, permissions and the code signature inside the .app
        subprocess.run(["ditto", "-x", "-k", str(archive), str(out)], check=True, capture_output=True)
        subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(out)], capture_output=True)
    else:
        shutil.unpack_archive(str(archive), str(out), "zip")


def mac_script(new: Path, old: Path, pid: int) -> str:
    q = lambda p: "'" + str(p).replace("'", "'\\''") + "'"  # noqa: E731
    backup = old.with_name(old.name + ".old")
    return f"""#!/bin/sh
# SmileyyHub update: wait for the old hub to quit, swap in the new one, open it.
n=0
while kill -0 {pid} 2>/dev/null; do
  n=$((n+1)); [ $n -gt 300 ] && exit 1
  sleep 0.2
done
rm -rf {q(backup)}
if mv {q(old)} {q(backup)}; then
  if mv {q(new)} {q(old)}; then rm -rf {q(backup)}; else mv {q(backup)} {q(old)}; fi
fi
open {q(old)}
rm -f "$0"
"""


def windows_script(new: Path, old: Path) -> str:
    # The old .exe stays locked until every hub process has exited, so the move is retried for a while.
    # ping waits a second: timeout needs an interactive console, which this hidden helper doesn't have.
    return f"""@echo off
set n=0
:retry
move /Y "{new}" "{old}" >nul 2>&1
if not errorlevel 1 goto done
set /a n+=1
if %n% geq 90 goto done
ping -n 2 127.0.0.1 >nul
goto retry
:done
start "" "{old}"
(goto) 2>nul & del "%~f0"
"""


def _clean_env() -> dict:
    """Environment for the new hub without the old PyInstaller process's own variables."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("_PYI", "_MEIPASS"))}


def install_and_restart(new: Path, old: Path, pid: Optional[int] = None,
                        runner: Callable = subprocess.Popen) -> None:
    """Starts the helper that swaps `new` in for `old` after this process quits. The caller then quits."""
    pid = pid or os.getpid()
    folder = Path(tempfile.mkdtemp(prefix="smileyyhub-update-"))
    if IS_WIN:
        script = folder / "update.cmd"
        script.write_text(windows_script(new, old), encoding="utf-8")
        flags = 0x00000200 | 0x08000000  # CREATE_NEW_PROCESS_GROUP, CREATE_NO_WINDOW (hidden console)
        runner(["cmd.exe", "/c", str(script)], creationflags=flags, close_fds=True, env=_clean_env())
    else:
        script = folder / "update.sh"
        script.write_text(mac_script(new, old, pid), encoding="utf-8")
        script.chmod(0o700)
        runner(["/bin/sh", str(script)], start_new_session=True, close_fds=True, env=_clean_env(),
               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
