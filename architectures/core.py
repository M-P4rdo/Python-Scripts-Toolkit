"""Generic engine that turns a nested dict into folders and files.

A *tree* is a dict whose keys are folder names and whose values are:
  - a ``dict``  -> sub-folders
  - a ``list``  -> entries inside the folder:
        "file.py"   creates a file
        "folder/"   creates an empty folder
        {...}       a nested tree
The special key ``"."`` places its entries directly in the parent folder.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Union

Tree = dict[str, Union["Tree", list]]

BASE_FILES = ["main.py", "README.md", "requirements.txt", ".env.example"]


@dataclass
class ScaffoldResult:
    root: Path
    folders: list[Path] = field(default_factory=list)
    files: list[Path] = field(default_factory=list)


def _header(path: Path, layer: str) -> str:
    comment = "//" if path.suffix in {".js", ".jsx", ".ts", ".tsx"} else "#"
    if path.suffix in {".json", ".md", ".html"}:
        return "" if path.suffix == ".json" else f"<!-- {path.name} ({layer}) -->\n"
    return f"{comment} {path.name}: {layer} layer\n"


def build(base: Path, tree: Tree, *, dry_run: bool = False, layer: str = "") -> ScaffoldResult:
    """Create ``tree`` under ``base``. Existing files are never overwritten."""
    result = ScaffoldResult(root=base)
    _build(base, tree, result, dry_run, layer)
    return result


def _build(base: Path, tree: Tree, result: ScaffoldResult, dry_run: bool, layer: str) -> None:
    for name, content in tree.items():
        current = base if name == "." else base / name
        current_layer = layer if name == "." else name
        _mkdir(current, result, dry_run)
        if isinstance(content, dict):
            _build(current, content, result, dry_run, current_layer)
        elif isinstance(content, list):
            for item in content:
                if isinstance(item, dict):
                    _build(current, item, result, dry_run, current_layer)
                elif item.endswith("/"):
                    _mkdir(current / item.rstrip("/"), result, dry_run)
                else:
                    _touch(current / item, result, dry_run, current_layer)
        else:
            raise TypeError(f"Unsupported node for '{name}': {type(content).__name__}")


def _mkdir(path: Path, result: ScaffoldResult, dry_run: bool) -> None:
    if path not in result.folders:
        result.folders.append(path)
        if not dry_run:
            path.mkdir(parents=True, exist_ok=True)


def _touch(path: Path, result: ScaffoldResult, dry_run: bool, layer: str) -> None:
    result.files.append(path)
    if not dry_run and not path.exists():
        path.write_text(_header(path, layer or "project"), encoding="utf-8")


def render(tree: Tree, indent: str = "") -> str:
    """Return an ASCII representation of ``tree`` (used by ``--dry-run``)."""
    lines: list[str] = []
    items = list(tree.items())
    for i, (name, content) in enumerate(items):
        last = i == len(items) - 1
        if name == ".":
            entries = content if isinstance(content, list) else [content]
            lines.extend(_render_entries(entries, indent))
            continue
        lines.append(f"{indent}{'└── ' if last else '├── '}{name}/")
        child_indent = indent + ("    " if last else "│   ")
        if isinstance(content, dict):
            sub = render(content, child_indent)
            if sub:
                lines.append(sub)
        else:
            lines.extend(_render_entries(content, child_indent))
    return "\n".join(lines)


def _render_entries(entries: list, indent: str) -> list[str]:
    lines = []
    for j, item in enumerate(entries):
        last = j == len(entries) - 1
        if isinstance(item, dict):
            lines.append(render(item, indent))
        else:
            lines.append(f"{indent}{'└── ' if last else '├── '}{item}")
    return lines
