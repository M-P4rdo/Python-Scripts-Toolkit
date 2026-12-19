"""OneDrive for Business connector (a user's personal drive)."""
from __future__ import annotations

import os

from microsoft365_core import DriveOperations


class OneDrive(DriveOperations):
    """File operations on the OneDrive of ``user`` (UPN or id).

    With application permissions there is no "me", so the user is required;
    it defaults to the ``M365_ONEDRIVE_USER`` environment variable.
    """

    def __init__(self, account, user: str | None = None):
        user = user or os.getenv("M365_ONEDRIVE_USER")
        if not user:
            raise ValueError("A OneDrive user is required (argument or M365_ONEDRIVE_USER)")
        storage = account.storage(resource=user)
        super().__init__(storage.get_default_drive(request_drive=True))
        self.user = user
