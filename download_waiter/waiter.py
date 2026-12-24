"""Wait until a file finishes downloading into a folder."""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple, Union

PARTIAL_EXTENSIONS: Tuple[str, ...] = (".crdownload", ".part", ".tmp", ".download", ".partial")


@dataclass(frozen=True)
class DownloadResult:
    success: bool
    path: Optional[str]
    elapsed: float
    reason: str  # "ok" | "timeout" | "directory_not_found" | "io_error"


def _snapshot(folder: Path, ignore: Tuple[str, ...]) -> dict:
    """Map of completed-looking files to (size, mtime_ns); partial files excluded."""
    files = {}
    for entry in folder.iterdir():
        if entry.is_file() and not entry.name.lower().endswith(ignore):
            stat = entry.stat()
            files[entry.name] = (stat.st_size, stat.st_mtime_ns)
    return files


def wait_for_download(directory: Union[str, Path], timeout: float = 30, poll_interval: float = 0.5,
                      stable_for: float = 1.0,
                      ignore_extensions: Tuple[str, ...] = PARTIAL_EXTENSIONS) -> DownloadResult:
    """Wait for a *new* file to appear in ``directory`` and stop changing.

    Files present when the call starts are ignored, as are partial files (``ignore_extensions``).
    A candidate counts as finished when its size and mtime have not changed for ``stable_for`` seconds.
    The newest finished file is returned. Never raises on I/O problems.
    """
    folder = Path(directory)
    start = time.monotonic()
    ignore = tuple(ext.lower() for ext in ignore_extensions)

    def result(path, reason):
        return DownloadResult(path is not None, path, round(time.monotonic() - start, 3), reason)

    if not folder.is_dir():
        return result(None, "directory_not_found")
    try:
        baseline = {entry.name for entry in folder.iterdir()}
    except OSError:
        return result(None, "io_error")

    seen: dict = {}  # name -> (signature, first time the signature was observed)
    while time.monotonic() - start < timeout:
        time.sleep(poll_interval)
        try:
            current = {n: sig for n, sig in _snapshot(folder, ignore).items() if n not in baseline}
        except OSError:
            continue  # file vanished mid-scan (e.g. rename); retry
        now = time.monotonic()
        seen = {n: (sig, seen[n][1] if n in seen and seen[n][0] == sig else now) for n, sig in current.items()}
        stable = [n for n, (_, since) in seen.items() if now - since >= stable_for]
        if stable:
            newest = max(stable, key=lambda n: seen[n][0][1])
            return result(str(folder / newest), "ok")
    return result(None, "timeout")
