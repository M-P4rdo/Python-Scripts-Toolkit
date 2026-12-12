"""Microservices

Servicios pequeños e independientes, cada uno con su propia base de datos y despliegue.

Cuándo usarla: Varios equipos, partes del sistema con escalado distinto y necesidad de despliegues independientes.
Evitarla si:   Equipo pequeño o dominio aún poco claro: la complejidad operativa no compensa.
"""
KEY = "microservices"
TITLE = "Microservices"
SUMMARY = "Servicios pequeños e independientes, cada uno con su propia base de datos y despliegue."
WHEN_TO_USE = "Varios equipos, partes del sistema con escalado distinto y necesidad de despliegues independientes."
AVOID_WHEN = "Equipo pequeño o dominio aún poco claro: la complejidad operativa no compensa."


def structure(name: str, units: int = 2) -> dict:
    return {
        name: {
            **{
                f"service_{i + 1}": {
                    "app": {
                        "api": ["routes.py", "schemas.py"],
                        "use_cases": ["create_entity.py", "get_entity.py"],
                        "models": ["model.py"],
                        "repository": ["repository.py", "db_connection.py"],
                        ".": ["main.py", "settings.py"],
                    },
                    ".": ["Dockerfile", "requirements.txt"],
                }
                for i in range(units)
            },
            "gateway": ["routes.py", "auth_middleware.py"],
            ".": ["docker-compose.yml"],
        }
    }
