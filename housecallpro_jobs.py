#!/usr/bin/env python3
"""
Housecall Pro Jobs MCP Server

Provides comprehensive job management: CRUD, line items, scheduling, dispatch,
input materials, tags, notes, links, attachments, and locking.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Jobs")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _bool_str(v: Any) -> str:
    return str(v).lower()


# ---------------------------------------------------------------------------
# Job CRUD
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_jobs(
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
    """Retrieve jobs with optional filters.

    Args:
        customer_id: Filter by customer UUID.
        employee_ids: Filter by assigned employee UUIDs.
        work_status: Work status filter
            (``"unscheduled"``, ``"scheduled"``, ``"in_progress"``,
            ``"completed"``, ``"canceled"``).
        scheduled_start_min: Earliest scheduled start (ISO 8601).
        scheduled_start_max: Latest scheduled start (ISO 8601).
        scheduled_end_min: Earliest scheduled end (ISO 8601).
        scheduled_end_max: Latest scheduled end (ISO 8601).
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        sort_by: Sort field (``"created_at"``, ``"updated_at"``,
            ``"invoice_number"``, ``"id"``, ``"description"``,
            ``"work_status"``).
        sort_direction: ``"asc"`` or ``"desc"`` (default: ``"desc"``).
        location_ids: Filter by location UUIDs.
        expand: Extra data to include — ``"attachments"``, ``"appointments"``.

    Returns:
        Paginated list of jobs.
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
        params["page_size"] = page_size
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    if location_ids:
        params["location_ids"] = location_ids
    if expand:
        params["expand"] = expand

    return await make_api_request("GET", "/jobs", params=params or None)


@mcp.tool()
async def get_job_by_id(
    job_id: str,
    expand: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Get a single job by ID.

    Args:
        job_id: The job UUID.
        expand: Extra data — ``"attachments"``, ``"appointments"``.
    """
    params: Dict[str, Any] = {}
    if expand:
        params["expand"] = expand
    return await make_api_request(
        "GET", f"/jobs/{job_id}", params=params or None
    )


@mcp.tool()
async def create_job(
    customer_id: str,
    address_id: str,
    work_status: Optional[str] = None,
    description: Optional[str] = None,
    lead_source: Optional[str] = None,
    notes: Optional[str] = None,
    tags: Optional[List[str]] = None,
    assigned_employee_ids: Optional[List[str]] = None,
    scheduled_start: Optional[str] = None,
    scheduled_end: Optional[str] = None,
    arrival_window: Optional[int] = None,
    anytime: Optional[bool] = None,
    anytime_start_date: Optional[str] = None,
    job_type_id: Optional[str] = None,
    business_unit_id: Optional[str] = None,
    invoice_number: Optional[int] = None,
) -> Dict[str, Any]:
    """Create a new job.

    Args:
        customer_id: ID of the customer (required).
        address_id: ID of the service address (required).
        work_status: Job status
            (``"needs scheduling"``, ``"scheduled"``, ``"in_progress"``,
            ``"completed"``, ``"canceled"``).
        description: Description of the work.
        lead_source: Lead source name.
        notes: Internal notes.
        tags: List of tags.
        assigned_employee_ids: Employee UUIDs to assign.
        scheduled_start: Scheduled start (ISO 8601).
        scheduled_end: Scheduled end (ISO 8601).
        arrival_window: Arrival window in minutes.
        anytime: If True the job can be scheduled anytime during the day.
        anytime_start_date: ISO-8601 date (required when anytime is True).
        job_type_id: Job type UUID for categorisation.
        business_unit_id: Business unit UUID.
        invoice_number: Invoice number (must be unique across the
            company; auto-generated if omitted).
    """
    data: Dict[str, Any] = {
        "customer_id": customer_id,
        "address_id": address_id,
    }

    if work_status is not None:
        data["work_status"] = work_status
    if description is not None:
        data["description"] = description
    if lead_source is not None:
        data["lead_source"] = lead_source
    if notes is not None:
        data["notes"] = notes
    if tags is not None:
        data["tags"] = tags
    if assigned_employee_ids is not None:
        data["assigned_employee_ids"] = assigned_employee_ids
    if invoice_number is not None:
        data["invoice_number"] = invoice_number

    # Nest schedule when any time field is present
    schedule: Dict[str, Any] = {}
    if scheduled_start is not None:
        schedule["scheduled_start"] = scheduled_start
    if scheduled_end is not None:
        schedule["scheduled_end"] = scheduled_end
    if arrival_window is not None:
        schedule["arrival_window"] = arrival_window
    if anytime is not None:
        schedule["anytime"] = anytime
    if anytime_start_date is not None:
        schedule["anytime_start_date"] = anytime_start_date
    if schedule:
        data["schedule"] = schedule

    # Nest job_fields
    job_fields: Dict[str, Any] = {}
    if job_type_id is not None:
        job_fields["job_type_id"] = job_type_id
    if business_unit_id is not None:
        job_fields["business_unit_id"] = business_unit_id
    if job_fields:
        data["job_fields"] = job_fields

    return await make_api_request("POST", "/jobs", json=data)


# ---------------------------------------------------------------------------
# Attachments
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_job_attachment(
    job_id: str,
    name: str,
    file_data: str,
    content_type: str = "application/octet-stream",
) -> Dict[str, Any]:
    """Add an attachment to a job (multipart upload).

    Args:
        job_id: ID of the job.
        name: File name.
        file_data: Base64-encoded file content.
        content_type: MIME type (default: ``"application/octet-stream"``).
    """
    import base64

    file_bytes = base64.b64decode(file_data)
    files = {"attachment": (name, file_bytes, content_type)}
    return await make_api_request(
        "POST", f"/jobs/{job_id}/attachments", files=files
    )


# ---------------------------------------------------------------------------
# Line Items
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_job_line_items(job_id: str) -> Dict[str, Any]:
    """Get all line items for a job.

    Args:
        job_id: ID of the job.
    """
    return await make_api_request("GET", f"/jobs/{job_id}/line_items")


@mcp.tool()
async def add_job_line_item(
    job_id: str,
    name: str,
    unit_price: float = 0,
    quantity: float = 1,
    unit_cost: float = 0,
    kind: Optional[str] = None,
    taxable: Optional[bool] = None,
    description: Optional[str] = None,
    service_item_id: Optional[str] = None,
    service_item_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Add a line item to a job (rate-limited per-item).

    For bulk operations use :func:`bulk_update_job_line_items`.

    Args:
        job_id: ID of the job.
        name: Line item name (required).
        unit_price: Unit price in cents (default: 0).
        quantity: Quantity (default: 1).
        unit_cost: Unit cost in cents (default: 0).
        kind: ``"labor"``, ``"materials"``, ``"fixed gratuity"``,
            ``"fixed discount"``, or ``"percent discount"``.
        taxable: Whether the item is taxable (default: True).
        description: Item description.
        service_item_id: ID of the source service item.
        service_item_type: Source type — ``"market_place"``,
            ``"organizational"``, or ``"pricebook_material"``.
    """
    data: Dict[str, Any] = {
        "name": name,
        "unit_price": unit_price,
        "quantity": quantity,
        "unit_cost": unit_cost,
    }
    if kind is not None:
        data["kind"] = kind
    if taxable is not None:
        data["taxable"] = taxable
    if description is not None:
        data["description"] = description
    if service_item_id is not None:
        data["service_item_id"] = service_item_id
    if service_item_type is not None:
        data["service_item_type"] = service_item_type

    return await make_api_request(
        "POST", f"/jobs/{job_id}/line_items", json=data
    )


@mcp.tool()
async def bulk_update_job_line_items(
    job_id: str,
    line_items: List[Dict[str, Any]],
    append_line_items: Optional[bool] = None,
) -> Dict[str, Any]:
    """Bulk update or replace line items for a job.

    Items without a ``uuid`` are treated as new.  When *append_line_items* is
    ``True``, existing items not listed in *line_items* are preserved.

    Args:
        job_id: ID of the job.
        line_items: List of line-item objects (see schema).
        append_line_items: If True, append instead of replace.
    """
    data: Dict[str, Any] = {"line_items": line_items}
    if append_line_items is not None:
        data["append_line_items"] = append_line_items
    return await make_api_request(
        "PUT", f"/jobs/{job_id}/line_items/bulk_update", json=data
    )


@mcp.tool()
async def update_job_line_item(
    job_id: str,
    line_item_id: str,
    name: Optional[str] = None,
    unit_price: Optional[float] = None,
    unit_cost: Optional[float] = None,
    quantity: Optional[float] = None,
    kind: Optional[str] = None,
    taxable: Optional[bool] = None,
    description: Optional[str] = None,
    service_item_id: Optional[str] = None,
    service_item_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a single line item on a job.

    Args:
        job_id: ID of the job.
        line_item_id: ID of the line item to update.
        name: Line item name.
        unit_price: Unit price in cents.
        unit_cost: Unit cost in cents.
        quantity: Quantity.
        kind: ``"labor"``, ``"materials"``, etc.
        taxable: Whether the item is taxable.
        description: Item description.
        service_item_id: ID of the source service item.
        service_item_type: Source type.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    if unit_price is not None:
        data["unit_price"] = unit_price
    if unit_cost is not None:
        data["unit_cost"] = unit_cost
    if quantity is not None:
        data["quantity"] = quantity
    if kind is not None:
        data["kind"] = kind
    if taxable is not None:
        data["taxable"] = taxable
    if description is not None:
        data["description"] = description
    if service_item_id is not None:
        data["service_item_id"] = service_item_id
    if service_item_type is not None:
        data["service_item_type"] = service_item_type

    return await make_api_request(
        "PUT", f"/jobs/{job_id}/line_items/{line_item_id}", json=data
    )


@mcp.tool()
async def delete_job_line_item(
    job_id: str, line_item_id: str
) -> Dict[str, Any]:
    """Delete a line item from a job.

    Args:
        job_id: ID of the job.
        line_item_id: ID of the line item to delete.
    """
    return await make_api_request(
        "DELETE", f"/jobs/{job_id}/line_items/{line_item_id}"
    )


# ---------------------------------------------------------------------------
# Scheduling
# ---------------------------------------------------------------------------


@mcp.tool()
async def update_job_schedule(
    job_id: str,
    start_time: str,
    end_time: str,
    arrival_window_in_minutes: Optional[int] = None,
    notify: Optional[bool] = None,
    notify_pro: Optional[bool] = None,
    expand: Optional[List[str]] = None,
    dispatched_employees: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Update the schedule for a job.

    For multi-day jobs with more than one appointment, use the
    per-appointment endpoints instead.

    Args:
        job_id: ID of the job.
        start_time: Scheduled start (ISO 8601, required).
        end_time: Scheduled end (ISO 8601, required).
        arrival_window_in_minutes: Arrival window duration.
        notify: Notify the customer.
        notify_pro: Notify the employee.
        expand: Extra data — ``"assigned_employees"``.
        dispatched_employees: List of ``{"employee_id": "…"}`` dicts.
    """
    data: Dict[str, Any] = {
        "start_time": start_time,
        "end_time": end_time,
    }
    if arrival_window_in_minutes is not None:
        data["arrival_window_in_minutes"] = arrival_window_in_minutes
    if notify is not None:
        data["notify"] = notify
    if notify_pro is not None:
        data["notify_pro"] = notify_pro
    if expand:
        data["expand"] = expand
    if dispatched_employees is not None:
        data["dispatched_employees"] = dispatched_employees

    return await make_api_request(
        "PUT", f"/jobs/{job_id}/schedule", json=data
    )


@mcp.tool()
async def delete_job_schedule(job_id: str) -> Dict[str, Any]:
    """Remove the schedule from a job.

    Args:
        job_id: ID of the job.
    """
    return await make_api_request("DELETE", f"/jobs/{job_id}/schedule")


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------


@mcp.tool()
async def dispatch_job_to_employees(
    job_id: str,
    dispatched_employees: List[Dict[str, str]],
) -> Dict[str, Any]:
    """Dispatch a job to specific employees.

    Args:
        job_id: ID of the job.
        dispatched_employees: List of ``{"employee_id": "…"}`` dicts.
    """
    data = {"dispatched_employees": dispatched_employees}
    return await make_api_request(
        "PUT", f"/jobs/{job_id}/dispatch", json=data
    )


# ---------------------------------------------------------------------------
# Job Input Materials
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_job_input_materials(job_id: str) -> Dict[str, Any]:
    """Get all input materials for a job.

    Args:
        job_id: ID of the job.
    """
    return await make_api_request(
        "GET", f"/jobs/{job_id}/job_input_materials"
    )


@mcp.tool()
async def bulk_update_job_input_materials(
    job_id: str,
    job_input_materials: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Bulk update input materials for a job.

    Items without a ``uuid`` are treated as new.

    Args:
        job_id: ID of the job.
        job_input_materials: List of input-material objects.
    """
    data = {"job_input_materials": job_input_materials}
    return await make_api_request(
        "PUT", f"/jobs/{job_id}/job_input_materials/bulk_update", json=data
    )


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_job_tag(
    job_id: str,
    tag_id: str,
) -> Dict[str, Any]:
    """Add a tag to a job.

    Args:
        job_id: ID of the job.
        tag_id: ID of the tag to add.
    """
    data = {"tag_id": tag_id}
    return await make_api_request(
        "POST", f"/jobs/{job_id}/tags", json=data
    )


@mcp.tool()
async def remove_job_tag(
    job_id: str, tag_id: str
) -> Dict[str, Any]:
    """Remove a tag from a job.

    Args:
        job_id: ID of the job.
        tag_id: ID of the tag to remove.
    """
    return await make_api_request(
        "DELETE", f"/jobs/{job_id}/tags/{tag_id}"
    )


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------


@mcp.tool()
async def add_job_note(
    job_id: str,
    content: str,
) -> Dict[str, Any]:
    """Add a note to a job.

    Args:
        job_id: ID of the job.
        content: Note text.
    """
    data = {"content": content}
    return await make_api_request(
        "POST", f"/jobs/{job_id}/notes", json=data
    )


@mcp.tool()
async def delete_job_note(
    job_id: str, note_id: str
) -> Dict[str, Any]:
    """Delete a note from a job.

    Args:
        job_id: ID of the job.
        note_id: ID of the note to delete.
    """
    return await make_api_request(
        "DELETE", f"/jobs/{job_id}/notes/{note_id}"
    )


# ---------------------------------------------------------------------------
# Links
# ---------------------------------------------------------------------------


@mcp.tool()
async def create_job_link(
    job_id: str,
    title: str,
    url: str,
) -> Dict[str, Any]:
    """Create a link on a job.

    Args:
        job_id: ID of the job.
        title: Display title for the link.
        url: URL of the link.
    """
    data = {"title": title, "url": url}
    return await make_api_request(
        "POST", f"/jobs/{job_id}/links", json=data
    )


# ---------------------------------------------------------------------------
# Locking
# ---------------------------------------------------------------------------


@mcp.tool()
async def lock_job(job_id: str) -> Dict[str, Any]:
    """Lock a single job so it cannot be edited.

    Args:
        job_id: ID of the job to lock.
    """
    return await make_api_request("POST", f"/jobs/{job_id}/lock")


@mcp.tool()
async def lock_jobs_by_time_range(
    starting_at: str,
    ending_at: str,
    statuses: List[str],
) -> Dict[str, Any]:
    """Lock all jobs whose schedule falls within a time range.

    A job is locked when its scheduled start OR completion time falls
    inside the range for one of the requested statuses.

    Args:
        starting_at: Start of time range (ISO 8601, inclusive).
        ending_at: End of time range (ISO 8601, inclusive).
        statuses: Job statuses to target —
            ``["scheduled"]``, ``["in_progress"]``, ``["completed"]``,
            or any combination.
    """
    data = {
        "starting_at": starting_at,
        "ending_at": ending_at,
        "statuses": statuses,
    }
    return await make_api_request("POST", "/jobs/lock", json=data)


if __name__ == "__main__":
    mcp.run()
