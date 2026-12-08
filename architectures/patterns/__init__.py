"""Pattern registry.

Each module in this package describes one architecture and exposes:

    KEY: str            CLI identifier (e.g. "clean")
    TITLE: str          Human readable name
    SUMMARY: str        One-line description
    WHEN_TO_USE: str    Typical use cases
    AVOID_WHEN: str     When another pattern is a better fit
    structure(name: str, units: int) -> Tree
"""
from __future__ import annotations

import importlib
import pkgutil
from types import ModuleType


def load_patterns() -> dict[str, ModuleType]:
    patterns: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{info.name}")
        if hasattr(module, "KEY") and hasattr(module, "structure"):
            patterns[module.KEY] = module
    return dict(sorted(patterns.items()))
