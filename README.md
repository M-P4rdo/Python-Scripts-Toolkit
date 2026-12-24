# 🧰 Python-Scripts-Toolkit

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

Módulos de Python reutilizables para **automatización de procesos (RPA), integraciones y arranque de proyectos**. Cada carpeta de la raíz es un módulo independiente con su propio README y `requirements.txt`. El tipo de cada módulo se indica con una **etiqueta**.

[🇬🇧 English version](#-english-version)

## 🏷️ Etiquetas

| Etiqueta | Significado |
|---|---|
| ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Integración con un servicio externo (correo, almacenamiento, mensajería) |
| ![util](https://img.shields.io/badge/util-1a7f37?style=flat-square) | Utilidad transversal (capturas, descargas, automatización web) |
| ![template](https://img.shields.io/badge/template-bf8700?style=flat-square) | Plantilla base para iniciar un proyecto |
| ![architecture](https://img.shields.io/badge/architecture-6f42c1?style=flat-square) | Generadores y guías de arquitectura de software |

## 📦 Módulos

| Módulo | Tipo | Descripción | Depende de |
|---|---|---|---|
| [architectures](./architectures) | ![architecture](https://img.shields.io/badge/architecture-6f42c1?style=flat-square) | Generador de estructuras para 12 arquitecturas, con guía de decisión | — |
| [microsoft365_core](./microsoft365_core) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Autenticación Graph con renovación proactiva del token, operaciones de *drive* y lectores de archivos | O365, pandas |
| [office365_mail](./office365_mail) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Leer, filtrar, enviar, responder y reenviar correo; plantilla HTML de notificación | microsoft365_core |
| [onedrive](./onedrive) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Archivos en el OneDrive de un usuario | microsoft365_core |
| [sharepoint](./sharepoint) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Sitios y bibliotecas de documentos de SharePoint | microsoft365_core |
| [smtp_mail](./smtp_mail) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | Clientes SMTP/IMAP genéricos (solo librería estándar) | — |
| [messaging_gateway](./messaging_gateway) | ![connector](https://img.shields.io/badge/connector-0969da?style=flat-square) | SMS, plantillas de WhatsApp y correo masivo, independiente del proveedor | requests |

## 🚀 Uso

```bash
git clone https://github.com/M-P4rdo/Python-Scripts-Toolkit.git
cd Python-Scripts-Toolkit
pip install -r office365_mail/requirements.txt   # solo lo que necesites
```

```python
from microsoft365_core import get_account
from office365_mail import Mailbox

mail = Mailbox(get_account(), resource="operaciones@empresa.com")
```

### Tests

```bash
pip install -e ".[dev]" -r microsoft365_core/requirements.txt -r messaging_gateway/requirements.txt
pytest
```

---

## 🇬🇧 English version

Reusable Python modules for **process automation (RPA), integrations and project bootstrapping**. Every root folder is a self-contained module with its own README and requirements, tagged by type:

- **connector:** `microsoft365_core`, `office365_mail`, `onedrive`, `sharepoint`, `smtp_mail`, `messaging_gateway`
- **architecture:** `architectures`

Run the test suite with `pytest` after installing the dev extras and the module requirements.

## 📄 Licencia · License

[MIT](./LICENSE) © Miguel A. Pardo Alvarez
