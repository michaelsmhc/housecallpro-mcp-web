#!/usr/bin/env python3
"""
Housecall Pro Employees MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Employees")

EMPLOYEES_ENDPOINT = "/employees"


@mcp.tool()
async def get_employees(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    location_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Retrieve employees with optional filtering.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10, max: 100).
        sort_by: Sort field (e.g. ``"first_name"``, ``"last_name"``,
            ``"email"``).
        sort_direction: ``"asc"`` or ``"desc"``.
        location_ids: Filter by location UUIDs.

    Returns:
        List of employees with their details.
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = min(page_size, 100)
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    if location_ids:
        params["location_ids"] = location_ids
    return await make_api_request(
        "GET", EMPLOYEES_ENDPOINT, params=params or None
    )


@mcp.tool()
async def get_employee_by_id(
    employee_id: str,
) -> Dict[str, Any]:
    """Get a specific employee by ID.

    Args:
        employee_id: The unique employee UUID.
    """
    return await make_api_request(
        "GET", f"{EMPLOYEES_ENDPOINT}/{employee_id}"
    )


if __name__ == "__main__":
    mcp.run()
