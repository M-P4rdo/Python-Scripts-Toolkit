"""Monolithic (MVC)

Una sola aplicación desplegable organizada en modelos, vistas y controladores.

Cuándo usarla: MVPs, productos pequeños o medianos y equipos reducidos que priorizan velocidad de entrega.
Evitarla si:   Varios equipos deben desplegar de forma independiente o hay partes con cargas muy distintas.
"""
KEY = "monolithic"
TITLE = "Monolithic (MVC)"
SUMMARY = "Una sola aplicación desplegable organizada en modelos, vistas y controladores."
WHEN_TO_USE = "MVPs, productos pequeños o medianos y equipos reducidos que priorizan velocidad de entrega."
AVOID_WHEN = "Varios equipos deben desplegar de forma independiente o hay partes con cargas muy distintas."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "controllers": ["auth_controller.py", "dashboard_controller.py"],
            "models": ["user.py", "base.py"],
            "views": ["views.py"],
            "templates": ["base.html", "login.html", "dashboard.html"],
            "static": ["css/", "js/", "images/"],
            "config": ["settings.py", "database.py"],
            "utils": ["validators.py", "formatters.py", "auth_helpers.py"],
            "tests": ["test_controllers.py"],
        }
    }
