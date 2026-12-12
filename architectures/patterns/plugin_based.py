"""Plugin-Based

Un núcleo mínimo que descubre y carga extensiones (plugins) con una interfaz común.

Cuándo usarla: Herramientas extensibles, procesadores con múltiples formatos, RPAs con pasos intercambiables.
Evitarla si:   El conjunto de funcionalidades es fijo y no lo extenderán terceros.
"""
KEY = "plugin-based"
TITLE = "Plugin-Based"
SUMMARY = "Un núcleo mínimo que descubre y carga extensiones (plugins) con una interfaz común."
WHEN_TO_USE = "Herramientas extensibles, procesadores con múltiples formatos, RPAs con pasos intercambiables."
AVOID_WHEN = "El conjunto de funcionalidades es fijo y no lo extenderán terceros."


def structure(name: str, units: int = 2) -> dict:
    return {
        name: {
            "core": ["app.py", "plugin_loader.py", "exceptions.py"],
            "interfaces": ["base_plugin.py"],
            "plugins": {f"plugin_{i + 1}": ["plugin.py", "config.json"] for i in range(units)},
            "config": ["settings.py", "plugins.yaml", "logging_config.py"],
        }
    }
