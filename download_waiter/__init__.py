"""Download completion waiter."""
from .waiter import PARTIAL_EXTENSIONS, DownloadResult, wait_for_download

__all__ = ["DownloadResult", "PARTIAL_EXTENSIONS", "wait_for_download"]
