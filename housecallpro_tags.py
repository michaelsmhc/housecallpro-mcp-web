#!/usr/bin/env python3
"""
Housecall Pro Tags MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Tags")


@mcp.tool()
async def get_tags(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve tags with optional pagination.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        sort_by: Sort field (``"created_at"``, ``"name"``).
        sort_direction: ``"asc"`` or ``"desc"``.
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
    return await make_api_request("GET", "/tags", params=params or None)


@mcp.tool()
async def create_tag(name: str) -> Dict[str, Any]:
    """Create a new tag.

    Args:
        name: Tag name (required).
    """
    return await make_api_request("POST", "/tags", json={"name": name})


@mcp.tool()
async def update_tag(
    tag_id: str,
    name: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a tag.

    Args:
        tag_id: The tag UUID.
        name: New name for the tag.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    return await make_api_request("PUT", f"/tags/{tag_id}", json=data)


if __name__ == "__main__":
    mcp.run()
