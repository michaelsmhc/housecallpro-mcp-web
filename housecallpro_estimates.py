#!/usr/bin/env python3
"""
Housecall Pro Estimates MCP Server

Provides estimate CRUD, option management, scheduling, and approval tools.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Estimates")


# ---------------------------------------------------------------------------
# Estimates
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_estimates(
    customer_id: Optional[str] = None,
    employee_ids: Optional[List[str]] = None,
    work_status: Optional[List[str]] = None,
    scheduled_start_min: Optional[str] = None,
    scheduled_start_max: Optional[str] = None,
    scheduled_end_min: Optional[str] = None,
    scheduled_end_max: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    location_ids: Optional[List[str]] = None,
    expand: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Retrieve estimates with optional filters.

    Args:
        customer_id: Filter by customer UUID.
        employee_ids: Filter by assigned pro UUIDs.
        work_status: Work status filter
            (``"unscheduled"``, ``"scheduled"``, ``"in_progress"``,
            ``"completed"``, ``"canceled"``).
        scheduled_start_min: Earliest scheduled start (ISO 8601).
        scheduled_start_max: Latest scheduled start (ISO 8601).
        scheduled_end_min: Earliest scheduled end (ISO 8601).
        scheduled_end_max: Latest scheduled end (ISO 8601).
        page: Page number (default: 1).
        page_size: Results per page (default: 10, max: 200).
        sort_by: Sort field (``"created_at"``, ``"updated_at"``, ``"id"``).
        sort_direction: ``"asc"`` or ``"desc"`` (default: ``"desc"``).
        location_ids: Filter by location UUIDs.
        expand: Extra data — ``"attachments"``.

    Returns:
        Paginated list of estimates.
    """
    params: Dict[str, Any] = {}
    if customer_id is not None:
        params["customer_id"] = customer_id
    if employee_ids:
        params["employee_ids"] = employee_ids
    if work_status:
        params["work_status[]"] = work_status
    if scheduled_start_min is not None:
        params["scheduled_start_min"] = scheduled_start_min
    if scheduled_start_max is not None:
        params["scheduled_start_max"] = scheduled_start_max
    if scheduled_end_min is not None:
        params["scheduled_end_min"] = scheduled_end_min
    if scheduled_end_max is not None:
        params["scheduled_end_max"] = scheduled_end_max
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = min(page_size, 200)
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    if location_ids:
        params["location_ids"] = location_ids
    if expand:
        params["expand"] = expand

    return await make_api_request("GET", "/estimates", params=params or None)


@mcp.tool()
async def get_estimate_by_id(
    estimate_id: str,
    expand: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Get a single estimate by ID.

    Args:
        estimate_id: The estimate UUID.
        expand: Extra data — ``"attachments"``.
    """
    params: Dict[str, Any] = {}
    if expand:
        params["expand"] = expand
    return await make_api_request(
        "GET", f"/estimates/{estimate_id}", params=params or None
    )


_PLACEHOLDER_OPTION: Dict[str, Any] = {
    "name": "Estimate",
    "line_items": [
        {
            "name": "On-Site Assessment",
            "description": "Free in-home estimate visit",
            "unit_price": 0,
            "quantity": 1,
        }
    ],
}


@mcp.tool()
async def create_estimate(
    customer_id: str,
    options: Optional[List[Dict[str, Any]]] = None,
    assigned_employee_ids: Optional[List[str]] = None,
    address_id: Optional[str] = None,
    address: Optional[Dict[str, str]] = None,
    lead_source: Optional[str] = None,
    note: Optional[str] = None,
    message: Optional[str] = None,
    job_type_id: Optional[str] = None,
    business_unit_id: Optional[str] = None,
    scheduled_start: Optional[str] = None,
    scheduled_end: Optional[str] = None,
    arrival_window_in_minutes: Optional[int] = None,
    notify_customer: Optional[bool] = None,
) -> Dict[str, Any]:
    """Create a new estimate.

    Line items must be nested inside **options** (good / better / best tiers).
    Even a single-tier estimate needs at least one option wrapping its items.
    If *options* is omitted, a zero-dollar placeholder option is created so
    the estimate can be filled in later by staff.

    Args:
        customer_id: ID of the customer (required).
        options: List of estimate options. Each option is a dict:
            ``name`` (str), ``line_items`` (list of dicts with
            ``name``, ``description``, ``unit_price`` in cents,
            ``quantity``, ``unit_cost``, ``taxable``),
            ``tags`` (list of str), ``tax`` (dict with
            ``taxable``, ``tax_rate``, ``tax_name``).
        assigned_employee_ids: Employee UUIDs to assign.
        address_id: ID of an existing service address.
        address: Inline address dict (``street``, ``city``, ``state``,
            ``zip``, ``street_line_2``).
        lead_source: Lead source name.
        note: Internal note.
        message: Customer-facing message.
        job_type_id: Job type UUID for categorisation.
        business_unit_id: Business unit UUID.
        scheduled_start: Scheduled start (ISO 8601).
        scheduled_end: Scheduled end (ISO 8601).
        arrival_window_in_minutes: Arrival window in minutes.
        notify_customer: Whether to notify the customer of the schedule.

    Returns:
        The created estimate.
    """
    if not options:
        options = [_PLACEHOLDER_OPTION]

    data: Dict[str, Any] = {
        "customer_id": customer_id,
        "options": options,
    }

    if assigned_employee_ids is not None:
        data["assigned_employee_ids"] = assigned_employee_ids
    if address_id is not None:
        data["address_id"] = address_id
    if address is not None:
        data["address"] = address
    if lead_source is not None:
        data["lead_source"] = lead_source
    if note is not None:
        data["note"] = note
    if message is not None:
        data["message"] = message

    # Nest estimate_fields
    estimate_fields: Dict[str, Any] = {}
    if job_type_id is not None:
        estimate_fields["job_type_id"] = job_type_id
    if business_unit_id is not None:
        estimate_fields["business_unit_id"] = business_unit_id
    if estimate_fields:
        data["estimate_fields"] = estimate_fields

    # Nest schedule
    schedule: Dict[str, Any] = {}
    if scheduled_start is not None:
        schedule["start_time"] = scheduled_start
    if scheduled_end is not None:
        schedule["end_time"] = scheduled_end
    if arrival_window_in_minutes is not None:
        schedule["arrival_window_in_minutes"] = arrival_window_in_minutes
    if notify_customer is not None:
        schedule["notify_customer"] = notify_customer
    if schedule:
        data["schedule"] = schedule

    return await make_api_request("POST", "/estimates", json=data)


# ---------------------------------------------------------------------------
# Estimate Options
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_estimate_option(
    estimate_id: str,
    name: str,
    line_items: List[Dict[str, Any]],
    tax: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Add an option to an existing estimate.

    Args:
        estimate_id: ID of the estimate.
        name: Display name for the option (required, e.g. ``"Option A"``).
        line_items: List of line-item dicts. Each has:
            ``name``, ``description``, ``unit_price`` (cents),
            ``quantity``, ``unit_cost`` (cents), ``taxable``.
        tax: Optional tax config — ``{"taxable": bool, "tax_rate": float,
            "tax_name": str}``.

    Returns:
        The created option.
    """
    data: Dict[str, Any] = {"name": name, "line_items": line_items}
    if tax is not None:
        data["tax"] = tax
    return await make_api_request(
        "POST", f"/estimates/{estimate_id}/options", json=data
    )


@mcp.tool()
async def add_estimate_option_note(
    estimate_id: str,
    option_id: str,
    content: str,
) -> Dict[str, Any]:
    """Add a note to an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        content: Note text.
    """
    data = {"content": content}
    return await make_api_request(
        "POST",
        f"/estimates/{estimate_id}/options/{option_id}/notes",
        json=data,
    )


@mcp.tool()
async def delete_estimate_option_note(
    estimate_id: str,
    option_id: str,
    note_id: str,
) -> Dict[str, Any]:
    """Delete a note from an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        note_id: ID of the note to delete.
    """
    return await make_api_request(
        "DELETE",
        f"/estimates/{estimate_id}/options/{option_id}/notes/{note_id}",
    )


@mcp.tool()
async def list_estimate_option_line_items(
    estimate_id: str,
    option_id: str,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
) -> Dict[str, Any]:
    """List line items for an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    return await make_api_request(
        "GET",
        f"/estimates/{estimate_id}/options/{option_id}/line_items",
        params=params or None,
    )


@mcp.tool()
async def bulk_update_estimate_option_line_items(
    estimate_id: str,
    option_id: str,
    line_items: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Bulk update line items for an estimate option.

    Items without an ``id`` are treated as new.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        line_items: List of line-item objects.
    """
    data = {"line_items": line_items}
    return await make_api_request(
        "PUT",
        f"/estimates/{estimate_id}/options/{option_id}/line_items/bulk_update",
        json=data,
    )


# ---------------------------------------------------------------------------
# Approval
# ---------------------------------------------------------------------------


@mcp.tool()
async def approve_estimate_options(
    option_ids: List[str],
) -> Dict[str, Any]:
    """Approve estimate options (Pro approved).

    If the company has auto-copy turned on, approved options are
    copied to a new job.

    Args:
        option_ids: List of estimate-option UUIDs to approve.
    """
    data = {"option_ids": option_ids}
    return await make_api_request(
        "POST", "/estimates/options/approve", json=data
    )


@mcp.tool()
async def decline_estimate_options(
    option_ids: List[str],
) -> Dict[str, Any]:
    """Decline estimate options (Pro declined).

    Args:
        option_ids: List of estimate-option UUIDs to decline.
    """
    data = {"option_ids": option_ids}
    return await make_api_request(
        "POST", "/estimates/options/decline", json=data
    )


# ---------------------------------------------------------------------------
# Estimate Option Schedule
# ---------------------------------------------------------------------------


@mcp.tool()
async def update_estimate_option_schedule(
    estimate_id: str,
    option_id: str,
    start_time: str,
    end_time: Optional[str] = None,
    arrival_window_in_minutes: Optional[int] = None,
    notify: Optional[bool] = None,
    notify_pro: Optional[bool] = None,
    dispatched_employees: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Update the schedule for an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        start_time: Start time (ISO 8601, required).
        end_time: End time (ISO 8601).
        arrival_window_in_minutes: Arrival window in minutes.
        notify: Notify the customer.
        notify_pro: Notify the employee.
        dispatched_employees: List of ``{"employee_id": "…"}`` dicts.
    """
    data: Dict[str, Any] = {"start_time": start_time}
    if end_time is not None:
        data["end_time"] = end_time
    if arrival_window_in_minutes is not None:
        data["arrival_window_in_minutes"] = arrival_window_in_minutes
    if notify is not None:
        data["notify"] = notify
    if notify_pro is not None:
        data["notify_pro"] = notify_pro
    if dispatched_employees is not None:
        data["dispatched_employees"] = dispatched_employees
    return await make_api_request(
        "PUT",
        f"/estimates/{estimate_id}/options/{option_id}/schedule",
        json=data,
    )


# ---------------------------------------------------------------------------
# Estimate Option Links
# ---------------------------------------------------------------------------


@mcp.tool()
async def create_estimate_option_link(
    estimate_id: str,
    option_id: str,
    title: str,
    url: str,
) -> Dict[str, Any]:
    """Create a link on an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        title: Display title.
        url: URL.
    """
    data = {"title": title, "url": url}
    return await make_api_request(
        "POST",
        f"/estimates/{estimate_id}/options/{option_id}/links",
        json=data,
    )


# ---------------------------------------------------------------------------
# Estimate Option Attachments
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_estimate_option_attachment(
    estimate_id: str,
    option_id: str,
    name: str,
    file_data: str,
    content_type: str = "application/octet-stream",
) -> Dict[str, Any]:
    """Upload an attachment to an estimate option.

    Args:
        estimate_id: ID of the estimate.
        option_id: ID of the estimate option.
        name: File name.
        file_data: Base64-encoded file content.
        content_type: MIME type.
    """
    import base64

    file_bytes = base64.b64decode(file_data)
    files = {"file": (name, file_bytes, content_type)}
    return await make_api_request(
        "POST",
        f"/estimates/{estimate_id}/options/{option_id}/attachments",
        files=files,
    )


if __name__ == "__main__":
    mcp.run()
