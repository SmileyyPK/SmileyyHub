"""Hub self-update: where it may update, download checks, unpacking and the swap script (no network)."""

import hashlib
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from smileyyhub import net, selfupdate
from smileyyhub.updates import Release


def release(url="https://github.com/SmileyyPK/SmileyyHub/releases/download/v9.0.0/SmileyyHub-macOS-AppleSilicon.zip",
            sha256=""):
    return Release(version="9.0.0", page_url="https://github.com/x", download_url=url, sha256=sha256, size=4)


def fake_download(content=b"data"):
    def download(url, dest, on_progress=None, should_cancel=None, expected_size=0):
        Path(dest).write_bytes(content)
        if on_progress:
            on_progress(len(content), len(content))
        return hashlib.sha256(content).hexdigest()
    return download


class TargetTest(unittest.TestCase):
    def test_not_from_source(self):
        self.assertIsNone(selfupdate.target(sys.executable, frozen=False))

    @unittest.skipUnless(sys.platform == "darwin", "macOS app bundle")
    def test_mac_app_bundle_in_writable_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "SmileyyHub.app" / "Contents" / "MacOS" / "SmileyyHub"
            exe.parent.mkdir(parents=True)
            exe.write_text("")
            self.assertEqual(selfupdate.target(str(exe), frozen=True), (Path(tmp) / "SmileyyHub.app").resolve())
            os.chmod(tmp, 0o500)
            try:
                self.assertIsNone(selfupdate.target(str(exe), frozen=True))  # read-only folder: browser instead
            finally:
                os.chmod(tmp, 0o700)

    @unittest.skipUnless(sys.platform == "darwin", "macOS app bundle")
    def test_mac_translocated_or_bare_binary(self):
        self.assertIsNone(selfupdate.target("/private/var/folders/x/AppTranslocation/ABC/d/SmileyyHub.app/"
                                            "Contents/MacOS/SmileyyHub", frozen=True))
        self.assertIsNone(selfupdate.target("/usr/bin/true", frozen=True))


class PrepareTest(unittest.TestCase):
    def test_bad_checksum_is_refused(self):
        with self.assertRaisesRegex(selfupdate.SelfUpdateError, "damaged"):
            selfupdate.prepare(release(sha256="0" * 64), download=fake_download())

    def test_download_error_is_readable(self):
        def broken(*args, **kwargs):
            raise net.NetError("HTTP 500")
        with self.assertRaisesRegex(selfupdate.SelfUpdateError, "HTTP 500"):
            selfupdate.prepare(release(), download=broken)

    def test_windows_exe_needs_no_unpacking(self):
        url = "https://github.com/SmileyyPK/SmileyyHub/releases/download/v9.0.0/SmileyyHub-Windows.exe"
        progress = []
        new = selfupdate.prepare(release(url, hashlib.sha256(b"data").hexdigest()), on_progress=progress.append,
                                 download=fake_download())
        self.assertEqual(new.name, "SmileyyHub-Windows.exe")
        self.assertEqual(new.read_bytes(), b"data")
        self.assertEqual(progress, [1.0])

    def test_zip_gives_the_app_bundle(self):
        def unpack(archive, out):
            (out / "SmileyyHub.app" / "Contents").mkdir(parents=True)
        new = selfupdate.prepare(release(), download=fake_download(), unpack=unpack)
        self.assertEqual(new.name, "SmileyyHub.app")
        self.assertFalse((new.parent.parent / "SmileyyHub-macOS-AppleSilicon.zip").exists())  # zip removed

    def test_zip_without_app_is_refused(self):
        with self.assertRaisesRegex(selfupdate.SelfUpdateError, "unpacked"):
            selfupdate.prepare(release(), download=fake_download(), unpack=lambda archive, out: None)

    def test_release_page_without_file_is_refused(self):
        with self.assertRaisesRegex(selfupdate.SelfUpdateError, "no download"):
            selfupdate.prepare(release("https://github.com/SmileyyPK/SmileyyHub/releases/tag/v9.0.0"),
                               download=fake_download())


class ScriptTest(unittest.TestCase):
    def test_windows_script_retries_and_starts_new_exe(self):
        script = selfupdate.windows_script(Path(r"C:\c\new.exe"), Path(r"C:\Apps\SmileyyHub.exe"))
        self.assertIn(r'move /Y "C:\c\new.exe" "C:\Apps\SmileyyHub.exe"', script)
        self.assertIn(r'start "" "C:\Apps\SmileyyHub.exe"', script)
        self.assertIn("goto retry", script)

    def test_restart_starts_detached_helper_without_pyinstaller_variables(self):
        calls = []
        with mock.patch.dict(os.environ, {"_PYI_APPLICATION_HOME_DIR": "x", "_MEIPASS2": "y"}):
            selfupdate.install_and_restart(Path("/tmp/new.app"), Path("/tmp/old.app"), pid=1,
                                           runner=lambda args, **kw: calls.append((args, kw)))
        args, kwargs = calls[0]
        self.assertTrue(Path(args[-1]).exists())
        self.assertNotIn("_PYI_APPLICATION_HOME_DIR", kwargs["env"])
        self.assertNotIn("_MEIPASS2", kwargs["env"])
        Path(args[-1]).unlink()

    @unittest.skipIf(sys.platform.startswith("win"), "POSIX shell")
    def test_mac_script_swaps_after_the_old_process_quits(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            old, new = tmp / "Apps" / "Smiley's Hub.app", tmp / "cache" / "SmileyyHub.app"
            for app, text in ((old, "old"), (new, "new")):
                app.mkdir(parents=True)
                (app / "v").write_text(text)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            (bin_dir / "open").write_text(f'#!/bin/sh\necho "$1" > "{tmp}/opened"\n')
            (bin_dir / "open").chmod(0o755)
            waiting = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.6)"])
            threading.Thread(target=waiting.wait, daemon=True).start()  # reaped like launchd does, no zombie
            script = tmp / "update.sh"
            script.write_text(selfupdate.mac_script(new, old, waiting.pid))
            env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}")
            done = subprocess.run(["/bin/sh", str(script)], env=env, timeout=30)
            self.assertEqual(done.returncode, 0)
            self.assertEqual((old / "v").read_text(), "new")
            self.assertFalse(new.exists())
            self.assertFalse(old.with_name(old.name + ".old").exists())
            self.assertEqual((tmp / "opened").read_text().strip(), str(old))
            self.assertFalse(script.exists())
