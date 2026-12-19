# ✉️ smtp_mail

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![stdlib](https://img.shields.io/badge/dependencias-solo%20stdlib-brightgreen?style=flat-square)

Clientes **SMTP** (envío) e **IMAP** (lectura) usando solo la librería estándar. Sirve para cualquier proveedor cuando Microsoft Graph no está disponible: Office 365 con SMTP AUTH, Gmail con contraseña de aplicación o un relay interno.

[🇬🇧 English version](#-english-version)

```python
from smtp_mail import SmtpClient, ImapClient

SmtpClient().send(["equipo@empresa.com"], "Reporte listo", "<h3>Adjunto el reporte</h3>",
                  attachments=["salida/reporte.xlsx"])

for mail in ImapClient().fetch(criteria='UNSEEN SUBJECT "Factura"', mark_seen=True):
    for name, content in mail.attachments:
        open(f"input/{name}", "wb").write(content)
```

```env
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=bot@empresa.com
SMTP_PASSWORD=<contraseña>
IMAP_HOST=outlook.office365.com
IMAP_PORT=993
IMAP_SSL=true
IMAP_USER=bot@empresa.com
IMAP_PASSWORD=<contraseña>
```

---

## 🇬🇧 English version

Standard-library **SMTP** (send, HTML + attachments) and **IMAP** (search, read, extract attachments) clients for any mail provider. Configured with `SMTP_*` / `IMAP_*` environment variables or a `MailSettings` object.
