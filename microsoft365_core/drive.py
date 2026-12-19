"""File operations shared by OneDrive and SharePoint document libraries.

Both services expose the same Microsoft Graph *drive* API, so a single class
covers upload, download, parsing, listing and file management.
Paths are always relative to the drive root and use forward slashes.
"""
from __future__ import annotations

import io
import logging
import os
from pathlib import Path, PurePosixPath

from .readers import parse_bytes

logger = logging.getLogger(__name__)

CHUNKED_UPLOAD_THRESHOLD = 4 * 1024 * 1024  # Graph requires upload sessions above 4 MB


def _clean(path: str) -> str:
    return str(PurePosixPath("/" + path.replace("\\", "/"))).strip("/")


class DriveOperations:
    def __init__(self, drive):
        self.drive = drive

    # -- lookup ---------------------------------------------------------
    def get_item(self, path: str):
        path = _clean(path)
        if not path:
            return self.drive.get_root_folder()
        try:
            return self.drive.get_item_by_path(path)
        except Exception:  # Graph returns 404 as an exception
            return None

    def exists(self, path: str) -> bool:
        return self.get_item(path) is not None

    def list_items(self, folder: str = "", *, order_by: str | None = None,
                   query: str | None = None, limit: int | None = None) -> list[dict]:
        item = self.get_item(folder)
        if item is None:
            raise FileNotFoundError(folder)
        children = item.get_items(limit=limit, order_by=order_by, query=query)
        return [
            {
                "name": child.name,
                "is_folder": child.is_folder,
                "size": child.size,
                "modified": child.modified,
                "url": child.web_url,
            }
            for child in children
        ]

    # -- folders --------------------------------------------------------
    def ensure_folder(self, folder: str):
        """Create every missing folder in ``folder`` and return the last one."""
        current = self.drive.get_root_folder()
        built = ""
        for part in filter(None, _clean(folder).split("/")):
            built = f"{built}/{part}".strip("/")
            existing = self.get_item(built)
            current = existing if existing is not None else current.create_child_folder(part)
        return current

    # -- upload / download ---------------------------------------------
    def upload(self, local_path: str | os.PathLike, remote_path: str, *, overwrite: bool = True):
        """Upload a file. If ``remote_path`` ends with '/', the local name is kept."""
        local_path = Path(local_path)
        if remote_path.endswith("/"):
            folder, name = remote_path, local_path.name
        else:
            folder, name = str(PurePosixPath(_clean(remote_path)).parent), PurePosixPath(remote_path).name
        target = self.ensure_folder("" if folder == "." else folder)
        size = local_path.stat().st_size
        uploaded = target.upload_file(
            str(local_path),
            item_name=name,
            upload_in_chunks=size > CHUNKED_UPLOAD_THRESHOLD,
            conflict_handling="replace" if overwrite else "fail",
        )
        if not uploaded:
            raise RuntimeError(f"Upload failed: {remote_path}")
        logger.info("Uploaded %s -> %s (%d bytes)", local_path.name, remote_path, size)
        return uploaded

    def download(self, remote_path: str, local_dir: str | os.PathLike = ".") -> Path:
        item = self._require(remote_path)
        Path(local_dir).mkdir(parents=True, exist_ok=True)
        item.download(to_path=str(local_dir))
        return Path(local_dir) / item.name

    def read_bytes(self, remote_path: str) -> bytes:
        buffer = io.BytesIO()
        self._require(remote_path).download(output=buffer)
        return buffer.getvalue()

    def load(self, remote_path: str, encoding: str = "utf-8"):
        """Download a file in memory and parse it (txt, docx, pdf, csv, xlsx)."""
        return parse_bytes(remote_path, self.read_bytes(remote_path), encoding)

    # -- management -----------------------------------------------------
    def delete(self, remote_path: str) -> None:
        self._require(remote_path).delete()

    def move(self, remote_path: str, destination_folder: str) -> None:
        self._require(remote_path).move(self.ensure_folder(destination_folder))

    def rename(self, remote_path: str, new_name: str) -> None:
        self._require(remote_path).update(name=new_name)

    def copy(self, remote_path: str, destination_folder: str, new_name: str | None = None) -> None:
        self._require(remote_path).copy(target=self.ensure_folder(destination_folder), name=new_name)

    def _require(self, path: str):
        item = self.get_item(path)
        if item is None:
            raise FileNotFoundError(path)
        return item
