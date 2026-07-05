#!/usr/bin/env python3
"""
Housecall Pro Service Zones MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Service Zones")


@mcp.tool()
async def get_service_zones(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    zip_code: Optional[str] = None,
    address: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve service zones.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        zip_code: Filter by zip code.
        address: Filter by address.

    Returns:
        Paginated list of service zones.
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if zip_code is not None:
        params["zip_code"] = zip_code
    if address is not None:
        params["address"] = address
    return await make_api_request(
        "GET", "/service_zones", params=params or None
    )


if __name__ == "__main__":
    mcp.run()
