"""Client-Server

Frontend (cliente) y backend (servidor) separados que se comunican por HTTP.

Cuándo usarla: Aplicaciones web con SPA y API propia; equipos frontend y backend separados.
Evitarla si:   Solo necesitas páginas renderizadas en servidor (mejor Monolithic).
"""
KEY = "client-server"
TITLE = "Client-Server"
SUMMARY = "Frontend (cliente) y backend (servidor) separados que se comunican por HTTP."
WHEN_TO_USE = "Aplicaciones web con SPA y API propia; equipos frontend y backend separados."
AVOID_WHEN = "Solo necesitas páginas renderizadas en servidor (mejor Monolithic)."


def structure(name: str, units: int = 2) -> dict:
    del units  # this pattern does not generate repeated units
    return {
        name: {
            "client": {
                "src": {
                    "components": ["Navbar.jsx", "Input.jsx"],
                    "pages": ["Home.jsx", "Login.jsx", "Dashboard.jsx"],
                    "services": ["api.js", "authService.js"],
                    "assets": ["styles/"],
                    ".": ["main.jsx"],
                },
                ".": ["package.json"],
            },
            "server": {
                "controllers": ["auth_controller.py", "items_controller.py"],
                "services": ["auth_service.py", "items_service.py"],
                "models": ["item.py"],
                "routes": ["items_routes.py"],
                "config": ["logger.py", "db_connection.py"],
                ".": ["server.py"],
            },
        }
    }
