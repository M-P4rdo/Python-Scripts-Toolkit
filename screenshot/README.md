# 📸 screenshot

![tipo](https://img.shields.io/badge/tipo-util-8250df?style=flat-square)
![deps](https://img.shields.io/badge/dependencias-opcional%3A%20mss-lightgrey?style=flat-square)

Guarda capturas **PNG** del escritorio o de una página de navegador, pensadas como **evidencia** de un proceso (adjuntarla a un correo de confirmación, dejarla en una ruta compartida). El módulo solo genera el archivo y devuelve su ruta.

[🇬🇧 English version](#-english)

```python
from screenshot import capture_screen, capture_page

ok, path = capture_screen("evidencias")                       # escritorio completo (requiere mss)
ok, path = capture_page(page, "evidencias", "confirmacion")   # página Playwright, sirve en headless
```

| Función | Descripción | Retorno |
|---|---|---|
| `capture_screen(directory, name=None, grabber=None)` | Escritorio completo | `(bool, str \| None)` |
| `capture_page(page, directory, name=None, full_page=True)` | Cualquier objeto con `screenshot(path=, full_page=)` | `(bool, str \| None)` |
| `build_output_path(directory, name=None, prefix="capture")` | Ruta destino; crea la carpeta | `Path` |

- Sin `name` se usa una marca de tiempo (`page_20250101_120000.png`).
- Nunca lanza excepciones: ante un fallo devuelve `(False, None)` y registra el error con `logging`.
- `grabber` permite inyectar otro backend (también útil en pruebas).
- Dependencia opcional: `pip install -r requirements.txt` (`mss`) solo para `capture_screen`.

---

## 🇬🇧 English

Saves **PNG screenshots** of the desktop or of a browser page, meant as **evidence** of a finished process (attach it to a confirmation email, drop it on a shared path). The module only creates the file and returns its path.

```python
from screenshot import capture_screen, capture_page

ok, path = capture_screen("evidence")                    # full desktop (needs mss)
ok, path = capture_page(page, "evidence", "confirmed")   # Playwright page, works headless
```

- Both functions return `(success, path_or_None)` and never raise; failures are logged.
- Without `name`, a timestamped file name is generated.
- `grabber` lets you inject a custom desktop backend (handy for tests).
- Optional dependency: `mss`, only for `capture_screen`.
