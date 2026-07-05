"""Shared async HTTP client for Housecall Pro API requests.

Every domain module imports :func:`make_api_request` and :func:`get_headers`
from here instead of defining its own copy.  The single :func:`make_api_request`
handles per-request auth resolution, consistent error reporting, and a uniform
async signature with :mod:`httpx`.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

import httpx

from housecallpro_auth import build_authorization_headers

API_BASE_URL = "https://api.housecallpro.com"


def get_headers() -> Dict[str, str]:
    """Return auth headers for the current request context.

    The API key is resolved per-request via the MCP auth middleware
    (:func:`housecallpro_auth.require_api_key`), making the shared
    helpers safe for multi-tenant deployments.
    """
    return dict(build_authorization_headers())


async def make_api_request(
    method: str,
    endpoint: str,
    *,
    params: Optional[Dict[str, Any]] = None,
    json: Optional[Any] = None,
    data: Optional[Any] = None,
    files: Optional[Any] = None,
    timeout: float = 30.0,
) -> Dict[str, Any]:
    """Make an authenticated request to the Housecall Pro API.

    Parameters
    ----------
    method:
        HTTP method (``"GET"``, ``"POST"``, ``"PUT"``, ``"PATCH"``, ``"DELETE"``).
    endpoint:
        API path starting with ``"/"``, e.g. ``"/customers"``.
    params:
        Optional query-string parameters.
    json:
        Optional JSON-serialisable body (sent with ``Content-Type: application/json``).
    data:
        Optional form-encoded or raw body (for ``multipart/form-data`` prefer *files*).
    files:
        Optional file-upload dict for ``multipart/form-data``.
    timeout:
        Request timeout in seconds.

    Returns
    -------
    The parsed JSON response body as a Python dict.

    Raises
    ------
    RuntimeError
        On any HTTP error (4xx, 5xx).  The exception message includes the
        status code, endpoint, and the error detail returned by the API.
    """
    url = f"{API_BASE_URL}{endpoint}"
    headers = get_headers()

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                params=params,
                json=json,
                data=data,
                files=files,
            )
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        error_detail: Any = None
        try:
            error_detail = exc.response.json()
        except Exception:  # noqa: BLE001
            error_detail = exc.response.text
        raise RuntimeError(
            f"Housecall Pro API {exc.response.status_code} "
            f"for {endpoint}: {error_detail}"
        ) from exc

    if not response.content:
        return {}

    content_type = response.headers.get("Content-Type", "")
    if "application/json" in content_type:
        return response.json()

    return {"raw_response": response.text}


__all__ = [
    "API_BASE_URL",
    "get_headers",
    "make_api_request",
]
