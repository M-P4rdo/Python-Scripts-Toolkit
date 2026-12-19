"""Standard-library SMTP (send) and IMAP (read) clients for any mail provider.

Use it when Microsoft Graph is not available: Outlook.com/Office 365 SMTP AUTH,
Gmail with app passwords, or an internal mail relay.
"""
from __future__ import annotations

import email
import imaplib
import mimetypes
import os
import smtplib
import ssl
from dataclasses import dataclass, field
from email.header import decode_header, make_header
from email.message import EmailMessage
from pathlib import Path


@dataclass
class MailSettings:
    host: str
    port: int = 587
    user: str | None = None
    password: str | None = None
    use_ssl: bool = False          # implicit TLS (465 / 993)
    starttls: bool = True          # upgrade a plain connection (587)
    sender: str | None = None

    @classmethod
    def from_env(cls, prefix: str = "SMTP") -> "MailSettings":
        """Read ``<PREFIX>_HOST``, ``_PORT``, ``_USER``, ``_PASSWORD``, ``_SSL``, ``_SENDER``."""
        env = lambda k, d=None: os.getenv(f"{prefix}_{k}", d)  # noqa: E731
        use_ssl = env("SSL", "false").lower() == "true"
        return cls(host=env("HOST", ""), port=int(env("PORT", "465" if use_ssl else "587")),
                   user=env("USER"), password=env("PASSWORD"), use_ssl=use_ssl,
                   starttls=not use_ssl, sender=env("SENDER") or env("USER"))


def build_message(sender: str, to, subject: str, body: str, *, html: bool | None = None,
                  cc=None, bcc=None, attachments=None) -> EmailMessage:
    """Create an ``EmailMessage`` with optional HTML body and file attachments."""
    listify = lambda v: [v] if isinstance(v, str) else list(v or [])  # noqa: E731
    msg = EmailMessage()
    msg["From"], msg["Subject"] = sender, subject
    msg["To"] = ", ".join(listify(to))
    if cc:
        msg["Cc"] = ", ".join(listify(cc))
    if bcc:
        msg["Bcc"] = ", ".join(listify(bcc))
    is_html = html if html is not None else ("<" in body and ">" in body)
    if is_html:
        msg.set_content("Este mensaje requiere un cliente compatible con HTML.")
        msg.add_alternative(body, subtype="html")
    else:
        msg.set_content(body)
    for path in map(Path, listify(attachments)):
        ctype, _ = mimetypes.guess_type(path.name)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        msg.add_attachment(path.read_bytes(), maintype=maintype, subtype=subtype, filename=path.name)
    return msg


class SmtpClient:
    def __init__(self, settings: MailSettings | None = None):
        self.settings = settings or MailSettings.from_env("SMTP")

    def send(self, to, subject: str, body: str, **kwargs) -> None:
        s = self.settings
        msg = build_message(s.sender or s.user or "", to, subject, body, **kwargs)
        context = ssl.create_default_context()
        if s.use_ssl:
            server = smtplib.SMTP_SSL(s.host, s.port, context=context, timeout=30)
        else:
            server = smtplib.SMTP(s.host, s.port, timeout=30)
        with server:
            if s.starttls and not s.use_ssl:
                server.starttls(context=context)
            if s.user and s.password:
                server.login(s.user, s.password)
            server.send_message(msg)


@dataclass
class ReceivedMail:
    uid: str
    sender: str
    subject: str
    date: str
    text: str
    attachments: list[tuple[str, bytes]] = field(default_factory=list)


def _decode(value: str | None) -> str:
    return str(make_header(decode_header(value))) if value else ""


def parse_message(uid: str, raw: bytes) -> ReceivedMail:
    msg = email.message_from_bytes(raw)
    text, attachments = "", []
    for part in msg.walk():
        if part.get_content_maintype() == "multipart":
            continue
        filename = part.get_filename()
        if filename:
            attachments.append((_decode(filename), part.get_payload(decode=True) or b""))
        elif part.get_content_type() == "text/plain" and not text:
            text = (part.get_payload(decode=True) or b"").decode(part.get_content_charset() or "utf-8", "replace")
    return ReceivedMail(uid, _decode(msg["From"]), _decode(msg["Subject"]), msg["Date"] or "", text, attachments)


class ImapClient:
    def __init__(self, settings: MailSettings | None = None):
        self.settings = settings or MailSettings.from_env("IMAP")

    def fetch(self, folder: str = "INBOX", criteria: str = "UNSEEN", mark_seen: bool = False,
              limit: int | None = None) -> list[ReceivedMail]:
        """Fetch messages matching an IMAP search ``criteria`` (e.g. ``'UNSEEN FROM "a@b.com"'``)."""
        s = self.settings
        conn = imaplib.IMAP4_SSL(s.host, s.port) if s.use_ssl else imaplib.IMAP4(s.host, s.port)
        try:
            if not s.use_ssl and s.starttls:
                conn.starttls(ssl.create_default_context())
            conn.login(s.user or "", s.password or "")
            conn.select(folder, readonly=not mark_seen)
            _, data = conn.uid("search", None, criteria)
            uids = data[0].split()[::-1][:limit] if limit else data[0].split()[::-1]
            result = []
            for uid in uids:
                _, msg_data = conn.uid("fetch", uid, "(RFC822)")
                result.append(parse_message(uid.decode(), msg_data[0][1]))
            return result
        finally:
            conn.logout()
