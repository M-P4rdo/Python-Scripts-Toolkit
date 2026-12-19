from office365_mail import Mailbox, as_list, embed_local_images, looks_like_html, notification_html
from office365_mail.mailbox import build_filter


def test_as_list_normalizes_inputs():
    assert as_list(None) == []
    assert as_list("a@x.com") == ["a@x.com"]
    assert as_list(["a@x.com", "", None, "b@x.com"]) == ["a@x.com", "b@x.com"]


def test_looks_like_html():
    assert looks_like_html("<p>Hola</p>")
    assert not looks_like_html("2 < 3 and 4 > 1")


def test_build_filter_combines_and_escapes():
    assert build_filter() is None
    f = build_filter(unread_only=True, sender="ops@example.com", subject_contains="O'Brien report")
    assert f == ("isRead eq false and from/emailAddress/address eq 'ops@example.com' "
                 "and contains(subject, 'O''Brien report')")


class FakeAttachment:
    def __init__(self, path):
        self.path, self.is_inline, self.content_id = path, False, None


class FakeAttachments(list):
    def add(self, items):
        for item in [items] if isinstance(items, str) else items:
            self.append(FakeAttachment(item))


def test_embed_local_images_only_replaces_existing_local_files(tmp_path):
    logo = tmp_path / "logo.png"
    logo.write_bytes(b"png")
    body = f'<img src="{logo}"><img src="https://cdn/x.png"><img src="missing.png"><img src="{logo}">'
    attachments = FakeAttachments()
    result = embed_local_images(body, attachments)
    assert len(attachments) == 1 and attachments[0].is_inline
    assert result.count(f"cid:{attachments[0].content_id}") == 2
    assert "https://cdn/x.png" in result and 'src="missing.png"' in result


class FakeRecipients(list):
    def add(self, items):
        self.extend(items)


class FakeMessage:
    def __init__(self):
        self.to, self.cc, self.bcc = FakeRecipients(), FakeRecipients(), FakeRecipients()
        self.attachments = FakeAttachments()
        self.subject = self.body = self.body_type = None
        self.sent = False

    def send(self):
        self.sent = True


class FakeAccount:
    def __init__(self):
        self.created = []

    def mailbox(self, resource=None):
        account = self

        class _MB:
            def new_message(self):
                msg = FakeMessage()
                account.created.append(msg)
                return msg
        return _MB()


def test_send_builds_html_message_with_attachments(tmp_path):
    report = tmp_path / "report.csv"
    report.write_text("a,b")
    account = FakeAccount()
    Mailbox(account).send(["a@x.com"], "Reporte", "<b>Listo</b>", cc="c@x.com", attachments=[str(report)])
    msg = account.created[0]
    assert msg.sent and msg.to == ["a@x.com"] and msg.cc == ["c@x.com"]
    assert msg.body_type == "HTML" and len(msg.attachments) == 1


def test_notification_html_escapes_details():
    html = notification_html("Cierre diario", "Terminó", "error", details={"Filas": "<script>"})
    assert "Proceso con errores" in html and "&lt;script&gt;" in html and "<script>" not in html
