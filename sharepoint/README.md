# 🗂️ sharepoint

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![SharePoint](https://img.shields.io/badge/SharePoint-0078D4?style=flat-square&logo=microsoftsharepoint&logoColor=white)

Acceso a **sitios y bibliotecas de documentos de SharePoint Online**. Cada biblioteca devuelve un `DriveOperations` ([`microsoft365_core`](../microsoft365_core)) con todas las operaciones de archivos.

[🇬🇧 English version](#-english-version)

```python
from microsoft365_core import get_account
from sharepoint import SharePointSite

site = SharePointSite(get_account(), "/sites/Finanzas", host="empresa.sharepoint.com")
print(site.libraries())                     # ['Documentos', 'Reportes', ...]
reportes = site.library("Reportes")         # búsqueda sin distinguir mayúsculas
reportes.upload("cierre.xlsx", "2026/Diciembre/")
for item in reportes.list_items("2026/Diciembre"):
    print(item["name"], item["size"])
```

Variables opcionales: `M365_SHAREPOINT_HOST`, `M365_SHAREPOINT_SITE`. Permiso de Graph: `Sites.ReadWrite.All`.

---

## 🇬🇧 English version

Access to **SharePoint Online sites and document libraries**. Each library returns a `DriveOperations` object with the full set of file operations (upload, download, parse, list, move, copy, rename, delete).
