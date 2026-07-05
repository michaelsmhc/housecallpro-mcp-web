#!/usr/bin/env python3
"""
Housecall Pro Routes MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Routes")


@mcp.tool()
async def get_routes(
    date: Optional[str] = None,
    page: Optional[int] = None,
    per_page: Optional[int] = None,
) -> Dict[str, Any]:
    """Retrieve routes for the company.

    A route groups employees and their scheduled job appointments,
    events, and estimates for a given date.

    Args:
        date: Filter by date (``"YYYY-MM-DD"`` format). Defaults to today.
        page: Page number (default: 1).
        per_page: Results per page (default: 10).

    Returns:
        Dict with a ``routes`` key and pagination info.
    """
    params: Dict[str, Any] = {}
    if date is not None:
        params["date"] = date
    if page is not None:
        params["page"] = page
    if per_page is not None:
        params["per_page"] = per_page
    return await make_api_request(
        "GET", "/routes", params=params or None
    )


if __name__ == "__main__":
    mcp.run()
