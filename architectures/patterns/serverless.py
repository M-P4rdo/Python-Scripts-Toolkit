"""Serverless

Funciones independientes que se ejecutan bajo demanda en la nube, sin servidores que administrar.

Cuándo usarla: Cargas intermitentes, tareas programadas, webhooks y automatizaciones con bajo costo en reposo.
Evitarla si:   Procesos largos o con estado, o latencias muy bajas y constantes.
"""
KEY = "serverless"
TITLE = "Serverless"
SUMMARY = "Funciones independientes que se ejecutan bajo demanda en la nube, sin servidores que administrar."
WHEN_TO_USE = "Cargas intermitentes, tareas programadas, webhooks y automatizaciones con bajo costo en reposo."
AVOID_WHEN = "Procesos largos o con estado, o latencias muy bajas y constantes."


def structure(name: str, units: int = 2) -> dict:
    return {
        name: {
            "functions": {f"function_{i + 1}": ["handler.py", "function.json"] for i in range(units)},
            "shared": ["db_connection.py", "utils.py", "auth.py", "exceptions.py"],
            "infra": ["main.bicep", "parameters.json"],
            "tests": ["test_handlers.py"],
            ".": ["host.json", "local.settings.example.json"],
        }
    }
