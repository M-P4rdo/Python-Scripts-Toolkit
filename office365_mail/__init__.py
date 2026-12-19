"""Office 365 mail connector built on Microsoft Graph."""
from .mailbox import Mailbox, as_list, embed_local_images, looks_like_html
from .templates import notification_html

__all__ = ["Mailbox", "as_list", "embed_local_images", "looks_like_html", "notification_html"]
