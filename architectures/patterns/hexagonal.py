"""Hexagonal (Ports & Adapters)

El núcleo define puertos; adaptadores de entrada y salida los implementan.

Cuándo usarla: Necesitas cambiar fácilmente de BD, proveedor externo o canal de entrada (API, CLI, colas).
Evitarla si:   La aplicación es pequeña y no tiene integraciones relevantes.
"""
KEY = "hexagonal"
TITLE = "Hexagonal (Ports & Adapters)"
SUMMARY = "El núcleo define puertos; adaptadores de entrada y salida los implementan."
WHEN_TO_USE = "Necesitas cambiar fácilmente de BD, proveedor externo o canal de entrada (API, CLI, colas)."
AVOID_WHEN = "La aplicación es pequeña y no tiene integraciones relevantes."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "domain": ["entities.py", "services.py", "exceptions.py"],
            "application": {
                "ports": ["inbound.py", "outbound.py"],
                ".": ["use_cases.py"],
            },
            "adapters": {
                "inbound": {"web": ["routes.py", "schemas.py"], "cli": ["commands.py"]},
                "outbound": {"persistence": ["repository.py", "db_connection.py"],
                             "external": ["payment_gateway.py"]},
            },
            "config": ["settings.py", "container.py"],
            "tests": ["test_use_cases.py"],
        }
    }
