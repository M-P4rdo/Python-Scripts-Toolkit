"""Layered (N-Tier)

Separa presentación, negocio y datos en capas que solo dependen de la inferior.

Cuándo usarla: Aplicaciones empresariales CRUD, equipos que empiezan, sistemas con reglas de negocio moderadas.
Evitarla si:   El dominio es muy complejo o necesitas cambiar de infraestructura con frecuencia (mejor Clean/Hexagonal).
"""
KEY = "layered"
TITLE = "Layered (N-Tier)"
SUMMARY = "Separa presentación, negocio y datos en capas que solo dependen de la inferior."
WHEN_TO_USE = "Aplicaciones empresariales CRUD, equipos que empiezan, sistemas con reglas de negocio moderadas."
AVOID_WHEN = "El dominio es muy complejo o necesitas cambiar de infraestructura con frecuencia (mejor Clean/Hexagonal)."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "presentation": ["api_routes.py", "cli.py", "controllers.py"],
            "business": ["services.py", "validators.py"],
            "data": ["repositories.py", "models.py"],
            "domain": ["entities.py", "exceptions.py"],
            "infrastructure": ["db_connection.py", "api_client.py", "settings.py"],
            "tests": ["test_services.py"],
        }
    }
