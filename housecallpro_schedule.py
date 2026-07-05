#!/usr/bin/env python3
"""
Housecall Pro Schedule MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Schedule")


@mcp.tool()
async def get_schedule_windows() -> Dict[str, Any]:
    """Retrieve the organisation's schedule availability."""
    return await make_api_request("GET", "/company/schedule_availability")


@mcp.tool()
async def update_schedule_windows(
    availability_buffer_in_days: int,
    daily_schedule_windows: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Update the company's schedule availability.

    Args:
        availability_buffer_in_days: Buffer before the earliest
            bookable date.
        daily_schedule_windows: List of day definitions, each with
            ``day_name`` and ``schedule_windows`` (list of
            ``{"start_time": …, "end_time": …}``).
    """
    data = {
        "availability_buffer_in_days": availability_buffer_in_days,
        "daily_schedule_windows": daily_schedule_windows,
    }
    return await make_api_request(
        "PUT", "/company/schedule_availability", json=data
    )


@mcp.tool()
async def get_booking_windows(
    start_date: Optional[str] = None,
    show_for_days: Optional[int] = None,
    service_id: Optional[str] = None,
    service_duration: Optional[int] = None,
    price_form_id: Optional[str] = None,
    employee_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Get available online-booking windows.

    Args:
        start_date: Start date (``"YYYY-MM-DDTHH:MM:SS"`` format).
            Defaults to the next day with an available window.
        show_for_days: Number of days to include (default: 7).
        service_id: Filter by pros assigned to this service and use
            its configured duration for window size.
        service_duration: Override window duration in minutes
            (positive integer).
        price_form_id: Look up availability for a specific price form.
        employee_ids: Filter by specific pro UUIDs.
    """
    params: Dict[str, Any] = {}
    if start_date is not None:
        params["start_date"] = start_date
    if show_for_days is not None:
        params["show_for_days"] = show_for_days
    if service_id is not None:
        params["service_id"] = service_id
    if service_duration is not None:
        params["service_duration"] = service_duration
    if price_form_id is not None:
        params["price_form_id"] = price_form_id
    if employee_ids:
        params["employee_ids"] = employee_ids
    return await make_api_request(
        "GET",
        "/company/schedule_availability/booking_windows",
        params=params or None,
    )


if __name__ == "__main__":
    mcp.run()
