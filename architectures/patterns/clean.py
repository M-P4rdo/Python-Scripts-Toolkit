"""Clean Architecture

El dominio y los casos de uso están en el centro; frameworks y BD son detalles externos.

Cuándo usarla: Dominios con reglas complejas, sistemas de larga vida y alta necesidad de pruebas unitarias.
Evitarla si:   CRUD simples o prototipos: añade capas y código de más.
"""
KEY = "clean"
TITLE = "Clean Architecture"
SUMMARY = "El dominio y los casos de uso están en el centro; frameworks y BD son detalles externos."
WHEN_TO_USE = "Dominios con reglas complejas, sistemas de larga vida y alta necesidad de pruebas unitarias."
AVOID_WHEN = "CRUD simples o prototipos: añade capas y código de más."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "domain": ["entities.py", "value_objects.py", "exceptions.py"],
            "use_cases": ["create_entity.py", "get_entity.py", "ports.py"],
            "interfaces": {
                "controllers": ["entity_controller.py"],
                "presenters": ["entity_presenter.py"],
            },
            "infrastructure": {
                "persistence": ["entity_repository.py", "orm_setup.py"],
                "web": ["app.py"],
            },
            "config": ["settings.py", "container.py"],
            "tests": {"unit": ["test_use_cases.py"], "integration": ["test_repository.py"]},
        }
    }
