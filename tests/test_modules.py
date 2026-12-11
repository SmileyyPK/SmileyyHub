import hashlib
import plistlib
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from smileyyhub import catalog, modules, net
from smileyyhub.catalog import Asset, Release
from smileyyhub.modules import InstallError, Manager, is_newer


@pytest.fixture
def schowek():
    return {m.id: m for m in catalog.load_bundled()}["schowek"]


def fake_app_zip(path: Path, version: str) -> bytes:
    """A release .zip with a tiny Schowek.app inside."""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("Schowek.app/Contents/Info.plist", plistlib.dumps({"CFBundleExecutable": "Schowek"}))
        archive.writestr("Schowek.app/Contents/MacOS/Schowek", f"#!/bin/sh\necho {version}\n")
    return path.read_bytes()


def make_release(module, tmp_path, version="1.4.0", good_hash=True):
    name = module.asset_name()
    source = tmp_path / f"src-{version}-{name}"
    if name.endswith(".exe"):
        source.write_bytes(b"MZ fake exe " + version.encode())
    else:
        fake_app_zip(source, version)
    data = source.read_bytes()
    sha = hashlib.sha256(data).hexdigest() if good_hash else "00" * 32
    release = Release(version=version, assets={name: Asset(name, "https://dl/" + name, len(data), sha)})

    def download(url, dest, on_progress=None, should_cancel=None, expected_size=0):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        if on_progress:
            on_progress(len(data), len(data))
        return hashlib.sha256(data).hexdigest()
    return release, download


def test_versions():
    assert is_newer("1.10.0", "1.9.9") and is_newer("v2", "1.9") and not is_newer("1.4.0", "1.4")
    assert not is_newer("", "1.0") and not is_newer("1.0", "abc")


def test_install_update_and_uninstall(tmp_path, schowek):
    manager = Manager(tmp_path / "Modules", process_lister=lambda: [])
    release, download = make_release(schowek, tmp_path, "1.4.0")
    progress = []
    info = manager.install(schowek, release, on_progress=progress.append, download=download)
    assert info.version == "1.4.0" and progress == [1.0]
    assert manager.installed(schowek).version == "1.4.0"
    assert manager.executable(schowek).exists()
    assert manager.disk_usage([schowek]) > 0

    newer, download2 = make_release(schowek, tmp_path, "1.5.0")
    assert manager.has_update(schowek, newer)
    manager.install(schowek, newer, download=download2)
    assert manager.installed(schowek).version == "1.5.0"
    assert sorted(p.name for p in (tmp_path / "Modules").iterdir()) == ["schowek"]  # no .new / .old left

    manager.uninstall(schowek)
    assert manager.installed(schowek) is None


def test_bad_checksum_keeps_the_installed_version(tmp_path, schowek):
    manager = Manager(tmp_path / "Modules", process_lister=lambda: [])
    release, download = make_release(schowek, tmp_path, "1.4.0")
    manager.install(schowek, release, download=download)
    broken, download2 = make_release(schowek, tmp_path, "1.5.0", good_hash=False)
    with pytest.raises(InstallError, match="damaged"):
        manager.install(schowek, broken, download=download2)
    assert manager.installed(schowek).version == "1.4.0"


def test_missing_asset_and_failed_download(tmp_path, schowek):
    manager = Manager(tmp_path / "Modules", process_lister=lambda: [])
    with pytest.raises(InstallError, match="no download"):
        manager.install(schowek, Release(version="1.0.0", assets={}))
    release, _ = make_release(schowek, tmp_path)

    def failing(*args, **kwargs):
        raise net.NetError("HTTP 500")
    with pytest.raises(InstallError, match="HTTP 500"):
        manager.install(schowek, release, download=failing)
    assert manager.installed(schowek) is None


def test_cleanup_removes_interrupted_installs(tmp_path):
    root = tmp_path / "Modules"
    (root / "schowek.new").mkdir(parents=True)
    (root / "fastqr.old").mkdir()
    (root / "fastqr").mkdir()
    Manager(root).cleanup()
    assert [p.name for p in root.iterdir()] == ["fastqr"]


def process(exe):
    return SimpleNamespace(info={"exe": exe, "name": Path(exe).name}, terminate=lambda: None, kill=lambda: None)


def test_running_detection(tmp_path, schowek):
    root = tmp_path / "Modules"
    listed = []
    manager = Manager(root, process_lister=lambda: listed)
    release, download = make_release(schowek, tmp_path)
    manager.install(schowek, release, download=download)
    assert not manager.is_running(schowek)
    listed.append(process(str(manager.executable(schowek))))
    assert manager.is_running(schowek)
    listed[:] = [process("/usr/bin/something-else")]
    assert not manager.is_running(schowek)
    if sys.platform == "darwin":  # the same app started from /Applications counts too
        listed[:] = [process("/Applications/Schowek.app/Contents/MacOS/Schowek")]
        assert manager.is_running(schowek)


def test_launch_passes_contract_arguments_only_when_supported(tmp_path, schowek):
    calls = []
    manager = Manager(tmp_path / "Modules", runner=lambda cmd, **kw: calls.append(cmd), process_lister=lambda: [])
    release, download = make_release(schowek, tmp_path)
    manager.install(schowek, release, download=download)
    manager.launch(schowek, settings=True, language="pl", contract=False)
    manager.launch(schowek, settings=True, language="pl", contract=True)
    old, new = calls
    assert "--settings" not in old and "--language" not in old
    assert new[-3:] == ["--language", "pl", "--settings"]
    if sys.platform == "darwin":
        assert new[:2] == ["open", "-a"] and "--args" in new


def test_launch_without_install_fails(tmp_path, schowek):
    with pytest.raises(InstallError):
        Manager(tmp_path / "Modules").launch(schowek)
