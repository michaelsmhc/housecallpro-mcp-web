#!/usr/bin/env python3
"""
Housecall Pro Events MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Events")


@mcp.tool()
async def get_events(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    location_ids: Optional[List[str]] = None,
    event_ids: Optional[List[str]] = None,
    last_polled_at: Optional[str] = None,
    event_names: Optional[List[str]] = None,
    resource_names: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Retrieve events with optional filtering.

    Args:
        page: Page number.
        page_size: Results per page (max 50).
        sort_by: Sort field (``"name"``, ``"note"``, ``"created_at"``,
            ``"updated_at"``, ``"street"``, etc.).
        sort_direction: ``"asc"`` or ``"desc"``.
        location_ids: Filter by location UUIDs.
        event_ids: Filter by specific event UUIDs.
        last_polled_at: ISO 8601 timestamp — return events since then.
        event_names: Filter by event name (e.g. ``["job.created"]``).
        resource_names: Filter by resource name (e.g. ``["customer"]``).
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
    if location_ids:
        params["location_ids"] = location_ids
    if event_ids:
        params["id"] = ",".join(event_ids)
    if last_polled_at is not None:
        params["last_polled_at"] = last_polled_at
    if event_names:
        params["event_name"] = ",".join(event_names)
    if resource_names:
        params["resource_name"] = ",".join(resource_names)

    return await make_api_request("GET", "/events", params=params or None)


@mcp.tool()
async def get_event_by_id(event_id: str) -> Dict[str, Any]:
    """Get a single event by ID.

    Args:
        event_id: The unique event identifier.
    """
    return await make_api_request("GET", f"/events/{event_id}")


if __name__ == "__main__":
    mcp.run()
