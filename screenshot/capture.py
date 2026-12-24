"""Save PNG screenshots of the desktop or of a browser page (useful as process evidence)."""
from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional, Tuple, Union

logger = logging.getLogger(__name__)

PathLike = Union[str, Path]
Result = Tuple[bool, Optional[str]]
Grabber = Callable[[str], None]


def build_output_path(directory: PathLike, name: Optional[str] = None, prefix: str = "capture") -> Path:
    """Return the target PNG path, creating the folder. Without ``name`` a timestamp is used."""
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    if name:
        filename = name if name.lower().endswith(".png") else f"{name}.png"
    else:
        filename = f"{prefix}_{datetime.now():%Y%m%d_%H%M%S}.png"
    return folder / filename


def _mss_grabber(path: str) -> None:
    """Default desktop backend: grab all monitors with ``mss`` (imported lazily)."""
    try:
        import mss
    except ImportError as exc:
        raise RuntimeError("The 'mss' package is required: pip install mss") from exc
    with mss.mss() as sct:
        sct.shot(mon=-1, output=path)


def _finish(path: Path) -> Result:
    return (True, str(path)) if path.exists() else (False, None)


def capture_screen(directory: PathLike, name: Optional[str] = None, grabber: Optional[Grabber] = None) -> Result:
    """Capture the whole desktop. Returns ``(success, path_or_None)``; never raises.

    ``grabber`` is a callable receiving the output path; it defaults to an ``mss`` backend.
    """
    try:
        path = build_output_path(directory, name, prefix="screen")
        (grabber or _mss_grabber)(str(path))
    except Exception as exc:
        logger.error("Could not capture the desktop: %s", exc)
        return False, None
    return _finish(path)


def capture_page(page, directory: PathLike, name: Optional[str] = None, full_page: bool = True) -> Result:
    """Capture an open browser page (any object with ``screenshot(path=, full_page=)``, e.g. Playwright)."""
    if page is None:
        logger.error("A page object is required.")
        return False, None
    try:
        path = build_output_path(directory, name, prefix="page")
        page.screenshot(path=str(path), full_page=full_page)
    except Exception as exc:
        logger.error("Could not capture the page: %s", exc)
        return False, None
    return _finish(path)
