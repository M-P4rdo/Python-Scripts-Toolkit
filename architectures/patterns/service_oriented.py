"""Service-Oriented (SOA)

Servicios de negocio reutilizables que se integran mediante contratos y una capa común.

Cuándo usarla: Integrar varios sistemas corporativos (ERP, CRM, contabilidad) bajo contratos estables.
Evitarla si:   Una sola aplicación sin integraciones: basta con Layered.
"""
KEY = "service-oriented"
TITLE = "Service-Oriented (SOA)"
SUMMARY = "Servicios de negocio reutilizables que se integran mediante contratos y una capa común."
WHEN_TO_USE = "Integrar varios sistemas corporativos (ERP, CRM, contabilidad) bajo contratos estables."
AVOID_WHEN = "Una sola aplicación sin integraciones: basta con Layered."


def structure(name: str, units: int = 2) -> dict:
    return {
        name: {
            "services": {
                f"module_{i + 1}": {
                    "api": ["controller.py", "schemas.py", "routes.py"],
                    "logic": ["service.py"],
                    "data": ["repository.py", "model.py"],
                }
                for i in range(units)
            },
            "commons": ["exceptions.py", "helpers.py", "constants.py", "dto.py", "config.py"],
            "integration": ["adapter.py", "provider.py", "connector.py"],
            "gateway": ["api_gateway.py", "auth_middleware.py", "rate_limiter.py", "routes/"],
        }
    }
