#!/usr/bin/env python3
"""
Housecall Pro Lead Sources MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Lead Sources")


@mcp.tool()
async def get_lead_sources(
    q: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve lead sources with optional filtering.

    Args:
        q: Search query — matches by name.
        page: Page number (default: 1).
        page_size: Results per page (default: 10, max: 200).
        sort_direction: ``"asc"`` or ``"desc"``.

    Returns:
        Paginated list of lead sources.
    """
    params: Dict[str, Any] = {}
    if q is not None:
        params["q"] = q
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = min(page_size, 200)
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    return await make_api_request(
        "GET", "/lead_sources", params=params or None
    )


@mcp.tool()
async def create_lead_source(name: str) -> Dict[str, Any]:
    """Create a new lead source.

    Args:
        name: Name of the lead source (required).
    """
    return await make_api_request(
        "POST", "/lead_sources", json={"name": name}
    )


@mcp.tool()
async def update_lead_source(
    lead_source_id: str,
    name: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a lead source.

    Only lead sources marked as editable can be updated.

    Args:
        lead_source_id: UUID of the lead source.
        name: New name.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    return await make_api_request(
        "PUT", f"/lead_sources/{lead_source_id}", json=data
    )


if __name__ == "__main__":
    mcp.run()
