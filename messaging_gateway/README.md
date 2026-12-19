# 💬 messaging_gateway

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![requests](https://img.shields.io/badge/requests-2.31%2B-blue?style=flat-square)

Capa de mensajería **independiente del proveedor** para SMS, plantillas de WhatsApp, correo de campañas y cargas masivas a marcadores. El código de negocio depende de la interfaz `MessagingGateway`, y cada proveedor (contact center, gateway de SMS, etc.) es un adaptador.

[🇬🇧 English version](#-english-version)

## 🧱 Diseño

```mermaid
classDiagram
    class MessagingGateway {
        <<abstract>>
        send_sms(phone, text)
        send_template(phone, template, variables, header_url)
        schedule_sms(phone, text, when)
        send_email(to, subject, html)
        upload_bulk(campaign, rows)
    }
    MessagingGateway <|-- HttpGateway
    MessagingGateway <|-- TuProveedor
```

`HttpGateway` es un adaptador de referencia para APIs REST:
- Login con token de sesión y logout automático (`with HttpGateway() as gw:`).
- Nuevo login automático ante un `401`.
- Reintentos con *backoff* exponencial ante `5xx` y errores de red.
- Endpoints configurables para adaptarlo a cualquier proveedor.

Utilidades incluidas: `render_template()` (variables `{nombre}` que fallan si falta alguna), `sanitize_field()` y `build_bulk_file()` para archivos delimitados seguros.

## ▶️ Uso

```python
from messaging_gateway import HttpGateway, render_template

with HttpGateway() as gw:   # MSG_GATEWAY_URL, MSG_GATEWAY_USER, MSG_GATEWAY_PASSWORD
    text = render_template("Hola {nombre}, tu pedido {pedido} fue despachado.", {"nombre": "Ana", "pedido": 1043})
    gw.send_sms("573001234567", text)
    gw.send_template("573001234567", "recordatorio_pago", ["Ana", "15/12/2026"])
    gw.upload_bulk("campana-diciembre", [{"phone": "573001234567", "message": text}])
```

---

## 🇬🇧 English version

**Provider-agnostic** messaging layer for SMS, WhatsApp templates, campaign emails and bulk dialer uploads. Business code depends on the `MessagingGateway` interface; `HttpGateway` is a reference REST adapter with session tokens, automatic re-login on 401, exponential-backoff retries and configurable endpoints. Includes safe template rendering and bulk-file builders.
