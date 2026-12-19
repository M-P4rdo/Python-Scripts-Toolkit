# 🔐 microsoft365_core

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![Microsoft Graph](https://img.shields.io/badge/Microsoft%20Graph-0078D4?style=flat-square&logo=microsoft&logoColor=white)

Base compartida por los conectores de Microsoft 365 (`office365_mail`, `onedrive`, `sharepoint`):

- **`get_account()`**: autenticación *client credentials* (app registrada en Entra ID) con **renovación proactiva del token**. El token se renueva antes de cada petición si vence en menos de 1 minuto, algo clave en procesos desatendidos largos.
- **`DriveOperations`**: subir (con carga por partes automática a partir de 4 MB y creación de carpetas), descargar, listar, mover, copiar, renombrar y eliminar archivos en cualquier *drive* de Graph.
- **`parse_bytes()`**: convierte archivos descargados en objetos Python: `.txt`, `.docx` y `.pdf` en listas de texto; `.csv` y `.xlsx` en `DataFrame`.

[🇬🇧 English version](#-english-version)

## ⚙️ Configuración

Variables de entorno (o argumentos de `get_account`):

```env
M365_CLIENT_ID=00000000-0000-0000-0000-000000000000
M365_CLIENT_SECRET=<secreto de la app>
M365_TENANT_ID=00000000-0000-0000-0000-000000000000
M365_TOKEN_CACHE=~/.cache/microsoft365   # opcional
```

La app necesita permisos de aplicación de Graph según el uso: `Mail.ReadWrite` y `Mail.Send`, `Files.ReadWrite.All` y `Sites.ReadWrite.All`.

## ▶️ Uso

```python
from microsoft365_core import get_account, DriveOperations

account = get_account()
drive = DriveOperations(account.storage().get_drive("<drive-id>"))
drive.upload("reporte.xlsx", "Reportes/2026/")
df = drive.load("Reportes/2026/reporte.xlsx")
```

```bash
pip install -r microsoft365_core/requirements.txt
```

---

## 🇬🇧 English version

Shared foundation for the Microsoft 365 connectors: client-credentials authentication with **proactive token refresh** (renewed before each request when it expires in under a minute), a `DriveOperations` class for any Graph drive (chunked uploads above 4 MB, folder creation, download, list, move, copy, rename, delete) and `parse_bytes()` to turn downloaded files into Python objects (text lists or pandas DataFrames).
