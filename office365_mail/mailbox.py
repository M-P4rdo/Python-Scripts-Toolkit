"""Read, search, send, reply, forward and organize Office 365 mail via Microsoft Graph."""
from __future__ import annotations

import logging
import os
import re
from email.utils import make_msgid
from pathlib import Path
from typing import Iterable

logger = logging.getLogger(__name__)

_SRC = re.compile(r"""src=(["'])([^"']+)\1""", re.IGNORECASE)
_HTML_TAG = re.compile(r"<[a-zA-Z][^>]*>")


def as_list(value) -> list[str]:
    """Accept a string, an iterable or None and return a clean list of strings."""
    if not value:
        return []
    if isinstance(value, (str, os.PathLike)):
        return [str(value)]
    return [str(v) for v in value if v]


def looks_like_html(body: str) -> bool:
    return bool(_HTML_TAG.search(body or ""))


def _odata_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_filter(*, unread_only: bool = False, sender: str | None = None,
                 subject_contains: str | None = None) -> str | None:
    """Build an OData ``$filter`` for Graph messages (None when no filter applies)."""
    conditions = []
    if unread_only:
        conditions.append("isRead eq false")
    if sender:
        conditions.append(f"from/emailAddress/address eq {_odata_str(sender)}")
    if subject_contains:
        conditions.append(f"contains(subject, {_odata_str(subject_contains)})")
    return " and ".join(conditions) or None


def embed_local_images(body: str, attachments) -> str:
    """Attach local images referenced by ``src="path"`` as inline (CID) images.

    Remote URLs, ``cid:`` and ``data:`` sources are left untouched.
    """
    cids: dict[str, str] = {}

    def replace(match: re.Match) -> str:
        quote, path = match.group(1), match.group(2).strip()
        if path.lower().startswith(("http://", "https://", "cid:", "data:")) or not os.path.isfile(path):
            return match.group(0)
        if path not in cids:
            cid = make_msgid()[1:-1]
            attachments.add(path)
            attachment = attachments[-1]
            attachment.is_inline = True
            attachment.content_id = cid
            cids[path] = cid
        return f"src={quote}cid:{cids[path]}{quote}"

    return _SRC.sub(replace, body or "")


class Mailbox:
    """High level wrapper around an O365 mailbox.

    ``resource`` is the mailbox address to act on (shared mailboxes included).
    """

    def __init__(self, account, resource: str | None = None):
        self.mailbox = account.mailbox(resource=resource or os.getenv("M365_MAILBOX"))

    # -- folders --------------------------------------------------------
    def folder(self, name_or_id: str = "Inbox"):
        if name_or_id.lower() in {"inbox", "bandeja de entrada"}:
            return self.mailbox.inbox_folder()
        return (self.mailbox.get_folder(folder_name=name_or_id)
                or self.mailbox.get_folder(folder_id=name_or_id))

    def list_folders(self, parent: str | None = None) -> list[dict]:
        root = self.folder(parent) if parent else self.mailbox
        return [{"id": f.folder_id, "name": f.name, "unread": f.unread_items_count}
                for f in root.get_folders()]

    def create_folder(self, name: str, parent: str | None = None):
        root = self.folder(parent) if parent else self.mailbox
        return root.create_child_folder(name)

    # -- reading --------------------------------------------------------
    def messages(self, folder: str = "Inbox", *, unread_only: bool = False,
                 subject_contains: str | None = None, sender: str | None = None,
                 limit: int = 25, with_attachments: bool = False):
        """Return messages (Graph default order: newest first), optionally filtered."""
        query = build_filter(unread_only=unread_only, sender=sender, subject_contains=subject_contains)
        return list(self.folder(folder).get_messages(limit=limit, query=query,
                                                      download_attachments=with_attachments))

    def save_attachments(self, message, folder: str | os.PathLike,
                         extensions: Iterable[str] | None = None, mark_as_read: bool = False) -> list[Path]:
        """Download attachments (optionally only some extensions) to ``folder``."""
        target = Path(folder)
        target.mkdir(parents=True, exist_ok=True)
        allowed = {e.lower().lstrip(".") for e in extensions} if extensions else None
        message.attachments.download_attachments()
        saved = []
        for attachment in message.attachments:
            if attachment.is_inline:
                continue
            if allowed and Path(attachment.name).suffix.lower().lstrip(".") not in allowed:
                continue
            attachment.save(location=str(target))
            saved.append(target / attachment.name)
        if mark_as_read:
            message.mark_as_read()
        return saved

    # -- sending --------------------------------------------------------
    def send(self, to, subject: str, body: str = "", *, cc=None, bcc=None,
             attachments=None, attachments_folder: str | None = None) -> None:
        """Send an email. HTML is detected automatically; local images are embedded."""
        recipients = as_list(to)
        if not recipients:
            raise ValueError("At least one recipient is required")
        message = self.mailbox.new_message()
        message.to.add(recipients)
        message.cc.add(as_list(cc))
        message.bcc.add(as_list(bcc))
        message.subject = subject or ""
        self._set_body(message, body)
        self._attach(message, attachments, attachments_folder)
        message.send()
        logger.info("Email sent to %s", ", ".join(recipients))

    def reply(self, message, body: str, *, reply_all: bool = True, attachments=None) -> None:
        response = message.reply(to_all=reply_all)
        self._set_body(response, body, prepend=True)
        self._attach(response, attachments)
        response.send()

    def forward(self, message, to, body: str = "", *, attachments=None) -> None:
        response = message.forward()
        response.to.add(as_list(to))
        self._set_body(response, body, prepend=True)
        self._attach(response, attachments)
        response.send()

    def move(self, message, folder: str) -> None:
        message.move(self.folder(folder))

    # -- helpers --------------------------------------------------------
    @staticmethod
    def _set_body(message, body: str, prepend: bool = False) -> None:
        html = embed_local_images(body, message.attachments)
        is_html = looks_like_html(html) or "cid:" in html
        if prepend and message.body:
            html = f"{html}<br><hr>{message.body}" if is_html else f"{html}\n\n{message.body}"
        message.body = html
        message.body_type = "HTML" if is_html else "Text"

    @staticmethod
    def _attach(message, files=None, folder: str | None = None) -> None:
        paths = [p for p in as_list(files) if os.path.isfile(p)]
        if folder and os.path.isdir(folder):
            paths += [str(p) for p in Path(folder).iterdir() if p.is_file()]
        if paths:
            message.attachments.add(paths)
