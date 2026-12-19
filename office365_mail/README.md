# 📧 office365_mail

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![Microsoft Graph](https://img.shields.io/badge/Microsoft%20Graph-0078D4?style=flat-square&logo=microsoft&logoColor=white)

Conector de correo de Office 365 vía Microsoft Graph, pensado para procesos automáticos: leer bandejas (también compartidas), filtrar, descargar adjuntos, responder, reenviar, mover y enviar notificaciones HTML.

Depende de [`microsoft365_core`](../microsoft365_core) para la autenticación.

[🇬🇧 English version](#-english-version)

## ✨ Funcionalidades

| Método | Descripción |
|---|---|
| `messages(folder, unread_only, sender, subject_contains, limit)` | Lista mensajes con filtros OData |
| `save_attachments(message, folder, extensions, mark_as_read)` | Descarga adjuntos, opcionalmente filtrando extensiones |
| `send(to, subject, body, cc, bcc, attachments, attachments_folder)` | Envía correo; detecta HTML e **incrusta imágenes locales como CID** |
| `reply(message, body, reply_all)` / `forward(message, to, body)` | Responde o reenvía conservando el hilo |
| `move(message, folder)`, `list_folders()`, `create_folder()` | Organización de la bandeja |
| `notification_html(title, message, status, details)` | Plantilla HTML responsive (éxito, error o info), sin marca |

## ▶️ Uso

```python
from microsoft365_core import get_account
from office365_mail import Mailbox, notification_html

mail = Mailbox(get_account(), resource="operaciones@empresa.com")

for msg in mail.messages(unread_only=True, subject_contains="Reporte diario"):
    files = mail.save_attachments(msg, "input/", extensions=["xlsx"], mark_as_read=True)
    mail.move(msg, "Procesados")

mail.send(
    to=["equipo@empresa.com"],
    subject="Conciliación terminada",
    body=notification_html("Conciliación diaria", "Se procesaron todos los archivos.",
                           "success", details={"Archivos": len(files)}),
)
```

Variables de entorno: las de `microsoft365_core` y, opcionalmente, `M365_MAILBOX` (buzón por defecto). Permisos de Graph: `Mail.ReadWrite` y `Mail.Send`.

---

## 🇬🇧 English version

Office 365 mail connector over Microsoft Graph for automated processes: read (shared) mailboxes with OData filters, download attachments by extension, reply, forward, move, and send HTML emails with **local images embedded as CID**. Includes a brand-free responsive notification template (`success`, `error`, `info`). Uses `microsoft365_core` for authentication.
