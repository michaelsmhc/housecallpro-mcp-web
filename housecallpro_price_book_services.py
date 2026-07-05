#!/usr/bin/env python3
"""
Housecall Pro Price Book Services MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Price Book Services")


@mcp.tool()
async def get_price_book_services(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    q: Optional[str] = None,
    expand: Optional[List[str]] = None,
    filters: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Retrieve price-book services.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        sort_by: Sort field (default: ``"created_at"``).
        sort_direction: ``"asc"`` or ``"desc"``.
        q: Search query — matches name, description, and task number.
        expand: Extra data — ``"service_materials"``,
            ``"service_labor_rates"``.
        filters: Deep-object filters. Each entry is
            ``{"property": …, "operator": "eq", "value": …}``.
            Supported properties: ``online_booking_enabled``,
            ``managed_by``, ``flat_rate_enabled``, ``taxable``,
            ``category``, ``organization_industry``.

    Returns:
        Paginated list of services with optional expanded data.
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    if q is not None:
        params["q"] = q
    if expand:
        params["expand[]"] = expand

    # Deep-object filters are sent as filters[][property], filters[][operator],
    # filters[][value] — httpx handles this with the 'params' dict using
    # the right encoding when we pass a list of tuples or use a dict with
    # list values.
    if filters:
        for i, f in enumerate(filters):
            params[f"filters[{i}][property]"] = f.get("property")
            params[f"filters[{i}][operator]"] = f.get("operator", "eq")
            params[f"filters[{i}][value]"] = f.get("value")

    return await make_api_request(
        "GET", "/api/price_book/services", params=params or None
    )


if __name__ == "__main__":
    mcp.run()
