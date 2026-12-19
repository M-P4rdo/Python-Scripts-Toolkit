"""Provider-agnostic messaging (SMS, WhatsApp templates, email campaigns).

Contact-center and messaging providers expose similar operations with
different payloads. Business code depends on :class:`MessagingGateway`; each
provider is an adapter that implements it.
"""
from __future__ import annotations

import csv
import io
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

_PLACEHOLDER = re.compile(r"\{(\w+)\}")
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def render_template(template: str, values: dict[str, object]) -> str:
    """Replace ``{name}`` placeholders. Missing values raise ``KeyError`` (fail fast)."""
    def replace(match: re.Match) -> str:
        key = match.group(1)
        if key not in values:
            raise KeyError(f"Missing template variable: {key}")
        return str(values[key] if values[key] is not None else "").strip()
    return _PLACEHOLDER.sub(replace, template)


def sanitize_field(value: object, separator: str = ";") -> str:
    """Make a value safe for delimited bulk files: no line breaks, no separators."""
    text = str(value if value is not None else "").replace("\r", " ").replace("\n", " ")
    return text.replace(separator, ",").strip()


def format_date(value: str | datetime) -> str:
    return value.strftime(DATE_FORMAT) if isinstance(value, datetime) else str(value).strip()


def build_bulk_file(rows: list[dict], columns: list[str], separator: str = ";") -> str:
    """Build a delimited file (header + rows) with every field sanitized."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=separator, lineterminator="\n", quoting=csv.QUOTE_NONE,
                        escapechar="\\")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([sanitize_field(row.get(col), separator) for col in columns])
    return buffer.getvalue()


@dataclass
class SendResult:
    ok: bool
    provider_id: str | None = None
    detail: str = ""
    raw: dict = field(default_factory=dict)


class MessagingGateway(ABC):
    """Operations a business process typically needs from a messaging provider."""

    @abstractmethod
    def send_sms(self, phone: str, text: str) -> SendResult: ...

    @abstractmethod
    def send_template(self, phone: str, template: str, variables: list[str],
                      header_url: str | None = None) -> SendResult:
        """Send a pre-approved template message (e.g. WhatsApp)."""

    @abstractmethod
    def schedule_sms(self, phone: str, text: str, when: datetime | str) -> SendResult: ...

    @abstractmethod
    def send_email(self, to: str, subject: str, html: str) -> SendResult: ...

    @abstractmethod
    def upload_bulk(self, campaign: str, rows: list[dict]) -> SendResult:
        """Load a list of recipients/messages into a provider campaign or dialer."""

    def close(self) -> None:  # optional hook for session based providers
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()
