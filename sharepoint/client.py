"""SharePoint Online connector (sites and document libraries)."""
from __future__ import annotations

import os

from microsoft365_core import DriveOperations


class SharePointSite:
    """A SharePoint site. Get a :class:`DriveOperations` per document library.

    ``host`` is the tenant host (``contoso.sharepoint.com``) and ``site_path``
    the server-relative path (``/sites/Finance``). Both default to
    ``M365_SHAREPOINT_HOST`` / ``M365_SHAREPOINT_SITE``.
    """

    def __init__(self, account, site_path: str | None = None, host: str | None = None):
        host = host or os.getenv("M365_SHAREPOINT_HOST")
        site_path = site_path or os.getenv("M365_SHAREPOINT_SITE")
        if not host or not site_path:
            raise ValueError("SharePoint host and site path are required")
        self.site = account.sharepoint().get_site(host, site_path)

    def libraries(self) -> list[str]:
        return [lib.name for lib in self.site.list_document_libraries()]

    def library(self, name: str | None = None) -> DriveOperations:
        """Return the named document library (the default one when ``name`` is None)."""
        if name is None:
            return DriveOperations(self.site.get_default_document_library(request_drive=True))
        for lib in self.site.list_document_libraries():
            if lib.name.lower() == name.lower():
                return DriveOperations(lib)
        raise LookupError(f"Document library '{name}' not found. Available: {', '.join(self.libraries())}")
