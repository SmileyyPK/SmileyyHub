import hashlib
import io

import pytest

from smileyyhub import net


class FakeResponse(io.BytesIO):
    def __init__(self, data, length=None):
        super().__init__(data)
        self.headers = {"Content-Length": str(len(data) if length is None else length)}


def opener_for(data, length=None):
    return lambda url, headers, timeout: FakeResponse(data, length)


def test_download_writes_file_reports_progress_and_hash(tmp_path, monkeypatch):
    monkeypatch.setattr(net, "CHUNK", 1000)
    data = bytes(range(256)) * 20
    progress = []
    sha = net.download("https://x", tmp_path / "a.zip", on_progress=lambda d, t: progress.append((d, t)),
                       opener=opener_for(data))
    assert (tmp_path / "a.zip").read_bytes() == data
    assert sha == hashlib.sha256(data).hexdigest()
    assert progress[-1] == (len(data), len(data)) and len(progress) == 6
    assert not (tmp_path / "a.zip.part").exists()


def test_cancel_removes_partial_file(tmp_path, monkeypatch):
    monkeypatch.setattr(net, "CHUNK", 10)
    with pytest.raises(net.Cancelled):
        net.download("https://x", tmp_path / "a.zip", should_cancel=lambda: True, opener=opener_for(b"x" * 100))
    assert not list(tmp_path.iterdir())


def test_incomplete_download_is_an_error(tmp_path):
    with pytest.raises(net.NetError):
        net.download("https://x", tmp_path / "a.zip", opener=opener_for(b"x" * 10, length=50))
    assert not list(tmp_path.iterdir())
