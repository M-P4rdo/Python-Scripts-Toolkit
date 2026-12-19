"""Turn downloaded file bytes into Python objects based on the file extension.

| Extension     | Result                          |
|---------------|---------------------------------|
| .txt          | list[str] (non-empty lines)     |
| .docx         | list[str] (non-empty paragraphs)|
| .pdf          | list[str] (text per page)       |
| .csv          | pandas.DataFrame                |
| .xlsx / .xls  | pandas.DataFrame                |

Heavy dependencies (pandas, python-docx, pypdf) are imported only when needed.
"""
from __future__ import annotations

import io
from pathlib import PurePosixPath

SUPPORTED = {".txt", ".docx", ".pdf", ".csv", ".xlsx", ".xls"}


def parse_bytes(name: str, data: bytes, encoding: str = "utf-8"):
    ext = PurePosixPath(name).suffix.lower()
    if ext not in SUPPORTED:
        raise ValueError(f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(SUPPORTED))}")

    if ext == ".txt":
        text = data.decode(encoding, errors="replace").replace("\x00", "")
        return [line.strip() for line in text.splitlines() if line.strip()]

    buffer = io.BytesIO(data)
    if ext == ".docx":
        from docx import Document

        return [p.text.strip() for p in Document(buffer).paragraphs if p.text.strip()]
    if ext == ".pdf":
        from pypdf import PdfReader

        return [page.extract_text() or "" for page in PdfReader(buffer).pages]

    import pandas as pd

    if ext == ".csv":
        return pd.read_csv(buffer, encoding=encoding)
    return pd.read_excel(buffer)
