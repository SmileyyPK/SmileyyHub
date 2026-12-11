"""HTTPS requests: small GETs for the catalog and releases, and streamed downloads with progress.

Only GitHub is contacted (api.github.com, raw.githubusercontent.com and the release downloads it redirects to).
No data about the user is sent; the User-Agent only names the app.
"""

from __future__ import annotations

import hashlib
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Optional

USER_AGENT = "SmileyyHub"
CHUNK = 256 * 1024


class NetError(Exception):
    """A network problem: offline, HTTP error, cancelled or interrupted download."""

    def __init__(self, message: str, status: int = 0) -> None:
        super().__init__(message)
        self.status = status


class Cancelled(NetError):
    pass


def ssl_context() -> ssl.SSLContext:
    try:  # a packaged app does not always see the system certificates
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _open(url: str, headers: Optional[dict] = None, timeout: float = 15):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    try:
        return urllib.request.urlopen(request, timeout=timeout, context=ssl_context())
    except urllib.error.HTTPError as error:
        raise NetError(f"HTTP {error.code}", status=error.code) from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise NetError(str(getattr(error, "reason", error))) from error


def get_bytes(url: str, timeout: float = 10) -> bytes:
    with _open(url, timeout=timeout) as response:
        return response.read()


def get_json_bytes(url: str, timeout: float = 10) -> bytes:
    """A GitHub API request."""
    with _open(url, {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
               timeout) as response:
        return response.read()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def latest_tag(repo: str, owner: str = "SmileyyPK", timeout: float = 10) -> str:
    """The newest release tag, read from the redirect of github.com/<owner>/<repo>/releases/latest.

    Unlike api.github.com this page is not counted in the limit of 60 requests an hour. "" when unknown.
    """
    opener = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=ssl_context()))
    request = urllib.request.Request(f"https://github.com/{owner}/{repo}/releases/latest", method="HEAD",
                                     headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(request, timeout=timeout):
            return ""
    except urllib.error.HTTPError as error:
        location = error.headers.get("Location") or ""
        if error.code in (301, 302, 303, 307, 308) and "/releases/tag/" in location:
            return location.rsplit("/releases/tag/", 1)[1].split("?")[0]
        if error.code in (301, 302, 303, 307, 308) or error.code == 404:
            return ""
        raise NetError(f"HTTP {error.code}", status=error.code) from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise NetError(str(getattr(error, "reason", error))) from error


def download(url: str, dest: Path, on_progress: Optional[Callable[[int, int], None]] = None,
             should_cancel: Optional[Callable[[], bool]] = None, expected_size: int = 0,
             opener: Callable = _open) -> str:
    """Streams `url` to `dest` and returns its SHA-256 (hex). Writes to dest.part first.

    on_progress(done_bytes, total_bytes) is called from the calling thread. A cancel or an error removes the
    partial file.
    """
    dest = Path(dest)
    part = dest.with_name(dest.name + ".part")
    dest.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    done = 0
    try:
        with opener(url, None, 60) as response, open(part, "wb") as out:
            total = int(response.headers.get("Content-Length") or 0) or expected_size
            while True:
                if should_cancel and should_cancel():
                    raise Cancelled("cancelled")
                chunk = response.read(CHUNK)
                if not chunk:
                    break
                out.write(chunk)
                digest.update(chunk)
                done += len(chunk)
                if on_progress:
                    on_progress(done, total)
        if total and done != total:
            raise NetError(f"incomplete download ({done} of {total} bytes)")
        part.replace(dest)
        return digest.hexdigest()
    except NetError:
        part.unlink(missing_ok=True)
        raise
    except OSError as error:
        part.unlink(missing_ok=True)
        raise NetError(str(error)) from error
