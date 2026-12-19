"""Microsoft 365 authentication (client credentials) with proactive token refresh.

The O365 library refreshes tokens only after a request fails. For unattended
processes (RPA, scheduled jobs) that is too late: a long run can hit an expired
token mid-way. This module renews the token *before* each request when it is
about to expire.
"""
from __future__ import annotations

import datetime as dt
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

TOKEN_REFRESH_MARGIN = dt.timedelta(minutes=1)
DEFAULT_CACHE_DIR = Path.home() / ".cache" / "microsoft365"


def token_needs_refresh(token_backend, margin: dt.timedelta = TOKEN_REFRESH_MARGIN) -> bool:
    """True when the token is missing, expired or expires within ``margin``."""
    expiration = token_backend.token_expiration_datetime()
    if expiration is None:
        return True
    now = dt.datetime.now(expiration.tzinfo) if expiration.tzinfo else dt.datetime.now()
    return now >= expiration - margin


def _install_refresh_hooks(account) -> None:
    connection = account.connection
    protocol = account.protocol

    def refresh_client_credentials() -> bool:
        if connection.session is None:
            connection.session = connection.get_session(load_token=True)
        result = connection.msal_client.acquire_token_for_client(
            scopes=[protocol.prefix_scope(".default")], force_refresh=True
        )
        if "access_token" not in result:
            logger.error("Token refresh failed: %s", result.get("error_description") or result.get("error"))
            return False
        connection.update_session_auth_header(access_token=result["access_token"])
        if connection.store_token_after_refresh:
            connection.token_backend.save_token(force=True)
        logger.info("Microsoft 365 token refreshed")
        return True

    original_request = connection.oauth_request

    def oauth_request_with_refresh(url: str, method: str, **kwargs):
        if token_needs_refresh(connection.token_backend):
            logger.info("Token expired or about to expire, refreshing before the request")
            connection.refresh_token()
        return original_request(url, method, **kwargs)

    connection.refresh_token = refresh_client_credentials
    connection.oauth_request = oauth_request_with_refresh


def get_account(
    client_id: str | None = None,
    client_secret: str | None = None,
    tenant_id: str | None = None,
    cache_dir: str | os.PathLike | None = None,
):
    """Return an authenticated ``O365.Account`` using the client credentials flow.

    Missing arguments are read from ``M365_CLIENT_ID``, ``M365_CLIENT_SECRET``
    and ``M365_TENANT_ID``. The token is cached on disk in ``cache_dir``.
    """
    from O365 import Account, FileSystemTokenBackend

    client_id = client_id or os.getenv("M365_CLIENT_ID")
    client_secret = client_secret or os.getenv("M365_CLIENT_SECRET")
    tenant_id = tenant_id or os.getenv("M365_TENANT_ID")
    if not all((client_id, client_secret, tenant_id)):
        raise ValueError("Missing credentials: set M365_CLIENT_ID, M365_CLIENT_SECRET and M365_TENANT_ID")

    cache = Path(cache_dir or os.getenv("M365_TOKEN_CACHE", DEFAULT_CACHE_DIR))
    cache.mkdir(parents=True, exist_ok=True)
    backend = FileSystemTokenBackend(token_path=str(cache), token_filename="o365_token.json")

    account = Account(
        (client_id, client_secret),
        auth_flow_type="credentials",
        tenant_id=tenant_id,
        token_backend=backend,
    )
    if not backend.load_token() or token_needs_refresh(backend):
        logger.info("Requesting a new Microsoft 365 token")
        if not account.authenticate():
            raise RuntimeError("Microsoft 365 authentication failed")

    _install_refresh_hooks(account)
    return account
