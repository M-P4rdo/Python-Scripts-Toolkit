"""Event-Driven

Los componentes se comunican publicando y consumiendo eventos de forma asíncrona.

Cuándo usarla: Procesos desacoplados, integraciones en tiempo real, flujos con picos de carga o reintentos.
Evitarla si:   Necesitas transacciones síncronas simples y trazabilidad directa paso a paso.
"""
KEY = "event-driven"
TITLE = "Event-Driven"
SUMMARY = "Los componentes se comunican publicando y consumiendo eventos de forma asíncrona."
WHEN_TO_USE = "Procesos desacoplados, integraciones en tiempo real, flujos con picos de carga o reintentos."
AVOID_WHEN = "Necesitas transacciones síncronas simples y trazabilidad directa paso a paso."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "events": ["base_event.py", "order_events.py"],
            "producers": ["order_producer.py"],
            "consumers": ["order_consumer.py"],
            "handlers": ["order_handlers.py"],
            "broker": ["connection.py", "topics.py"],
            "models": ["order.py"],
            "config": ["settings.py"],
            "tests": ["test_handlers.py"],
        }
    }
