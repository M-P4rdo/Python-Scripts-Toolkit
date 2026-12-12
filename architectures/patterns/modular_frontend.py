"""Modular Frontend

Frontend dividido en módulos por funcionalidad con estado, servicios y rutas propios.

Cuándo usarla: SPAs medianas o grandes donde varios desarrolladores trabajan en funcionalidades distintas.
Evitarla si:   Sitios estáticos o landing pages simples.
"""
KEY = "modular-frontend"
TITLE = "Modular Frontend"
SUMMARY = "Frontend dividido en módulos por funcionalidad con estado, servicios y rutas propios."
WHEN_TO_USE = "SPAs medianas o grandes donde varios desarrolladores trabajan en funcionalidades distintas."
AVOID_WHEN = "Sitios estáticos o landing pages simples."


def structure(name: str, units: int = 2) -> dict:
    return {
        name: {
            "src": {
                "modules": {
                    f"feature_{i + 1}": ["components/", "pages/", "store.js", "service.js", "routes.js"]
                    for i in range(units)
                },
                "shared": ["components/", "hooks/", "utils/"],
                "core": ["router.js", "httpClient.js", "store.js"],
                "assets": ["fonts/", "icons/"],
                ".": ["main.jsx", "App.jsx"],
            },
            ".": ["package.json"],
        }
    }
