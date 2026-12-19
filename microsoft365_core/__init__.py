"""Shared building blocks for the Microsoft 365 connectors."""
from .auth import get_account, token_needs_refresh

__all__ = ["get_account", "token_needs_refresh"]
