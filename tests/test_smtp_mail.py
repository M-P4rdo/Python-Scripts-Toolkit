from email.message import EmailMessage

from smtp_mail import MailSettings, build_message, parse_message


def test_build_message_with_html_and_attachment(tmp_path):
    report = tmp_path / "report.csv"
    report.write_text("a,b\n1,2")
    msg = build_message("bot@example.com", ["a@x.com", "b@x.com"], "Reporte", "<b>Listo</b>",
                        cc="c@x.com", attachments=[report])
    assert msg["To"] == "a@x.com, b@x.com" and msg["Cc"] == "c@x.com"
    parts = [p.get_content_type() for p in msg.walk()]
    assert "text/html" in parts and "text/csv" in parts


def test_build_plain_text_message():
    msg = build_message("bot@example.com", "a@x.com", "Hola", "Texto plano")
    assert msg.get_content_type() == "text/plain"


def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_SSL", "true")
    monkeypatch.setenv("SMTP_USER", "bot@example.com")
    s = MailSettings.from_env()
    assert (s.host, s.port, s.use_ssl, s.starttls, s.sender) == ("smtp.example.com", 465, True, False, "bot@example.com")


def test_parse_message_extracts_text_and_attachments():
    src = EmailMessage()
    src["From"], src["Subject"] = "Ana <ana@x.com>", "=?utf-8?q?Facturaci=C3=B3n?="
    src.set_content("cuerpo")
    src.add_attachment(b"data", maintype="application", subtype="pdf", filename="f.pdf")
    mail = parse_message("7", src.as_bytes())
    assert mail.subject == "Facturación" and mail.text.strip() == "cuerpo"
    assert mail.attachments == [("f.pdf", b"data")]
