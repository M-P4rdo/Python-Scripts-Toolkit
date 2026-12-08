"""RESTful API

API organizada por recursos, con rutas, servicios, modelos y middlewares transversales.

Cuándo usarla: Backends que exponen datos y operaciones a otros clientes (web, móvil, integraciones).
Evitarla si:   El consumidor necesita consultas muy flexibles (considera GraphQL) o streaming.
"""
KEY = "restful-api"
TITLE = "RESTful API"
SUMMARY = "API organizada por recursos, con rutas, servicios, modelos y middlewares transversales."
WHEN_TO_USE = "Backends que exponen datos y operaciones a otros clientes (web, móvil, integraciones)."
AVOID_WHEN = "El consumidor necesita consultas muy flexibles (considera GraphQL) o streaming."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "routes": ["items.py", "users.py"],
            "controllers": ["items_controller.py"],
            "services": ["items_service.py"],
            "models": ["item.py"],
            "schemas": ["item_schema.py"],
            "middlewares": ["auth_middleware.py", "logging_middleware.py", "rate_limiter.py"],
            "config": ["settings.py", "database.py"],
            "tests": ["test_items.py"],
        }
    }
