#!/usr/bin/env python3
"""
Housecall Pro Company MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Company")


@mcp.tool()
async def get_company() -> Dict[str, Any]:
    """Retrieve company information."""
    return await make_api_request("GET", "/company")


@mcp.tool()
async def update_franchise_info(
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Update franchise information for the company.

    Args:
        metadata: Dict with optional keys ``territory_management``,
            ``franchisee_identifier``, and ``external``.

    Returns:
        Updated company object.
    """
    data: Dict[str, Any] = {}
    if metadata is not None:
        data["metadata"] = metadata
    return await make_api_request(
        "PATCH", "/company/franchise_info", json=data
    )


if __name__ == "__main__":
    mcp.run()
