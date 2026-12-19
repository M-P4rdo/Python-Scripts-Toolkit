import base64
from datetime import datetime

import pytest
import requests

from messaging_gateway import HttpGateway, HttpGatewayConfig, build_bulk_file, render_template, sanitize_field


def test_render_template_and_missing_variable():
    assert render_template("Hola {name}, tu pedido {order} está listo", {"name": " Ana ", "order": 12}) == \
        "Hola Ana, tu pedido 12 está listo"
    with pytest.raises(KeyError):
        render_template("Hola {name}", {})


def test_sanitize_field_removes_separators_and_newlines():
    assert sanitize_field("a;b\nc\r") == "a,b c"
    assert sanitize_field(None) == ""


def test_build_bulk_file():
    content = build_bulk_file([{"phone": "300", "message": "hola;\nmundo"}], ["phone", "message"])
    assert content == "phone;message\n300;hola, mundo\n"


class FakeResponse:
    def __init__(self, status, data=None):
        self.status_code, self._data = status, data or {}
        self.ok = 200 <= status < 300
        self.content = b"x"
        self.reason = "reason"

    def json(self):
        return self._data

    def raise_for_status(self):
        if not self.ok:
            raise requests.HTTPError(str(self.status_code))


class FakeSession:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), []

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def gateway(responses):
    cfg = HttpGatewayConfig(base_url="https://api.example.com/", user="u", password="p")
    return HttpGateway(cfg, session=FakeSession(responses), sleep=lambda s: None)


def test_login_then_send_sms():
    gw = gateway([FakeResponse(200, {"token": "t1"}), FakeResponse(200, {"id": 99, "message": "queued"})])
    result = gw.send_sms("3001234567", "Hola")
    assert result.ok and result.provider_id == "99"
    url, kwargs = gw.session.calls[1]
    assert url == "https://api.example.com/sms/send" and kwargs["headers"]["Authorization"] == "Bearer t1"


def test_relogin_on_401_and_retry_on_5xx_and_network_errors():
    gw = gateway([
        FakeResponse(200, {"token": "t1"}),
        FakeResponse(401),
        FakeResponse(200, {"token": "t2"}),
        requests.ConnectionError("boom"),
        FakeResponse(503),
        FakeResponse(200, {"id": 1}),
    ])
    gw.config.retries = 4
    assert gw.send_email("a@x.com", "Asunto", "<p>hola</p>").ok
    assert gw.token == "t2"


def test_upload_bulk_encodes_file_and_formats_campaign_url():
    gw = gateway([FakeResponse(200, {"token": "t"}), FakeResponse(200, {"id": 5})])
    gw.upload_bulk("promo", [{"phone": "300", "message": "hola"}])
    url, kwargs = gw.session.calls[1]
    assert url.endswith("/campaigns/promo/upload")
    assert base64.b64decode(kwargs["json"]["file"]).decode() == "phone;message\n300;hola\n"


def test_schedule_formats_datetime():
    gw = gateway([FakeResponse(200, {"token": "t"}), FakeResponse(200, {})])
    gw.schedule_sms("300", "hola", datetime(2026, 12, 24, 9, 30))
    assert gw.session.calls[1][1]["json"]["send_at"] == "2026-12-24 09:30:00"
