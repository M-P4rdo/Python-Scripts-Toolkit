# ☁️ onedrive

![tipo](https://img.shields.io/badge/tipo-connector-0969da?style=flat-square)
![OneDrive](https://img.shields.io/badge/OneDrive-0078D4?style=flat-square&logo=microsoftonedrive&logoColor=white)

Operaciones de archivos sobre el **OneDrive de un usuario** (OneDrive for Business) con permisos de aplicación. Hereda todo de `DriveOperations` ([`microsoft365_core`](../microsoft365_core)): subir, descargar, leer como `DataFrame` o texto, listar, mover, copiar, renombrar y eliminar.

[🇬🇧 English version](#-english-version)

```python
from microsoft365_core import get_account
from onedrive import OneDrive

od = OneDrive(get_account(), user="ana@empresa.com")   # o variable M365_ONEDRIVE_USER
od.upload("salida/resumen.xlsx", "Automatizaciones/Resumen/")
df = od.load("Automatizaciones/Entrada/ventas.csv")
od.move("Automatizaciones/Entrada/ventas.csv", "Automatizaciones/Procesados")
```

Permiso de Graph: `Files.ReadWrite.All`.

---

## 🇬🇧 English version

File operations on a **user's OneDrive for Business** with application permissions. Inherits everything from `DriveOperations`: upload, download, parse into DataFrames or text, list, move, copy, rename and delete.
