"""Reference adapter for REST messaging providers with token sessions.

Implements the pieces every provider integration ends up needing: login to
obtain a session token, automatic re-login on 401, retries with exponential
backoff on 5xx/timeouts, and logout on close. Endpoints and payload shapes are
configurable through :class:`HttpGatewayConfig` so the adapter can be pointed
at a specific provider without changing business code.
"""
from __future__ import annotations

import base64
import logging
import os
import time
from dataclasses import dataclass, field
from datetime import datetime

import requests

from .base import MessagingGateway, SendResult, build_bulk_file, format_date

logger = logging.getLogger(__name__)


@dataclass
class HttpGatewayConfig:
    base_url: str
    user: str
    password: str
    endpoints: dict[str, str] = field(default_factory=lambda: {
        "login": "/auth/token",
        "logout": "/auth/logout",
        "sms": "/sms/send",
        "template": "/whatsapp/template",
        "schedule": "/sms/schedule",
        "email": "/email/send",
        "bulk": "/campaigns/{campaign}/upload",
    })
    retries: int = 3
    backoff_seconds: float = 2.0
    timeout: float = 30.0

    @classmethod
    def from_env(cls) -> "HttpGatewayConfig":
        return cls(base_url=os.environ["MSG_GATEWAY_URL"], user=os.environ["MSG_GATEWAY_USER"],
                   password=os.environ["MSG_GATEWAY_PASSWORD"])


class HttpGateway(MessagingGateway):
    RETRY_STATUS = {500, 502, 503, 504}

    def __init__(self, config: HttpGatewayConfig | None = None, session: requests.Session | None = None,
                 sleep=time.sleep):
        self.config = config or HttpGatewayConfig.from_env()
        self.session = session or requests.Session()
        self.token: str | None = None
        self._sleep = sleep

    # -- session --------------------------------------------------------
    def _url(self, name: str, **params) -> str:
        return self.config.base_url.rstrip("/") + self.config.endpoints[name].format(**params)

    def login(self) -> None:
        basic = base64.b64encode(f"{self.config.user}:{self.config.password}".encode()).decode()
        response = self.session.post(self._url("login"), headers={"Authorization": f"Basic {basic}"},
                                     timeout=self.config.timeout)
        response.raise_for_status()
        self.token = response.json()["token"]

    def close(self) -> None:
        if self.token:
            try:
                self.session.post(self._url("logout"), headers=self._headers(), timeout=self.config.timeout)
            except requests.RequestException:
                logger.warning("Logout failed; the session will expire on its own")
            self.token = None

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.token}"}

    # -- transport ------------------------------------------------------
    def _post(self, name: str, payload: dict, **params) -> SendResult:
        if not self.token:
            self.login()
        relogged = False
        for attempt in range(1, self.config.retries + 1):
            try:
                response = self.session.post(self._url(name, **params), json=payload,
                                             headers=self._headers(), timeout=self.config.timeout)
            except (requests.ConnectionError, requests.Timeout) as exc:
                if attempt == self.config.retries:
                    return SendResult(False, detail=f"network error: {exc}")
                self._sleep(self.config.backoff_seconds ** attempt)
                continue
            if response.status_code == 401 and not relogged:
                relogged = True
                self.login()
                continue
            if response.status_code in self.RETRY_STATUS and attempt < self.config.retries:
                self._sleep(self.config.backoff_seconds ** attempt)
                continue
            data = response.json() if response.content else {}
            return SendResult(response.ok, provider_id=str(data.get("id")) if data.get("id") else None,
                              detail=data.get("message", response.reason or ""), raw=data)
        return SendResult(False, detail="retries exhausted")

    # -- MessagingGateway ----------------------------------------------
    def send_sms(self, phone: str, text: str) -> SendResult:
        return self._post("sms", {"to": phone, "text": text})

    def send_template(self, phone: str, template: str, variables: list[str],
                      header_url: str | None = None) -> SendResult:
        payload = {"to": phone, "template": template, "variables": [str(v).strip() for v in variables]}
        if header_url:
            payload["header"] = header_url
        return self._post("template", payload)

    def schedule_sms(self, phone: str, text: str, when: datetime | str) -> SendResult:
        return self._post("schedule", {"to": phone, "text": text, "send_at": format_date(when)})

    def send_email(self, to: str, subject: str, html: str) -> SendResult:
        return self._post("email", {"to": to, "subject": subject, "html": html})

    def upload_bulk(self, campaign: str, rows: list[dict]) -> SendResult:
        columns = list(rows[0]) if rows else ["phone", "message"]
        content = build_bulk_file(rows, columns)
        encoded = base64.b64encode(content.encode("utf-8")).decode("ascii")
        return self._post("bulk", {"file": encoded, "rows": len(rows)}, campaign=campaign)
