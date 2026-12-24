# ⏳ download_waiter

![tipo](https://img.shields.io/badge/tipo-util-8250df?style=flat-square)
![stdlib](https://img.shields.io/badge/dependencias-solo%20stdlib-brightgreen?style=flat-square)

Espera a que **termine una descarga** en una carpeta: detecta archivos nuevos, ignora los temporales (`.crdownload`, `.part`, `.tmp`...) y confirma que el tamaño se haya **estabilizado** antes de devolver la ruta.

[🇬🇧 English version](#-english)

```python
from download_waiter import wait_for_download

result = wait_for_download("descargas", timeout=60)
if result.success:
    print(result.path, result.elapsed)
else:
    print("falló:", result.reason)   # timeout | directory_not_found | io_error
```

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `timeout` | `30` | Segundos máximos de espera |
| `poll_interval` | `0.5` | Segundos entre revisiones |
| `stable_for` | `1.0` | Segundos sin cambios de tamaño/fecha para dar el archivo por completo |
| `ignore_extensions` | `PARTIAL_EXTENSIONS` | Extensiones de archivos parciales a ignorar |

- Solo cuenta archivos **nuevos** (los que ya existían al llamar se ignoran).
- Si hay varios candidatos estables devuelve el más reciente.
- **Límites:** una descarga que *sobrescribe* un archivo con el mismo nombre no se detecta (solo cuentan nombres nuevos); la primera revisión ocurre tras un `poll_interval`, y `stable_for` debe ser bastante menor que `timeout`.
- Devuelve un `DownloadResult(success, path, elapsed, reason)`; no lanza excepciones por errores de E/S.

---

## 🇬🇧 English

Waits for a **download to finish** in a folder: detects new files, ignores partial ones (`.crdownload`, `.part`, `.tmp`...) and checks that the size has been **stable** before returning the path.

```python
from download_waiter import wait_for_download

result = wait_for_download("downloads", timeout=60)
print(result.success, result.path, result.reason)
```

- Only files that appear *after* the call count; pre-existing files are ignored.
- A file is complete once its size and mtime stay unchanged for `stable_for` seconds.
- **Limits:** a download that *overwrites* an existing file name is not detected (only new names count); the first check happens after one `poll_interval`, and `stable_for` must be well below `timeout`.
- Returns a `DownloadResult(success, path, elapsed, reason)` where `reason` is `ok`, `timeout`, `directory_not_found` or `io_error`.
