#!/usr/bin/env python3
"""
Housecall Pro Leads MCP Server

Provides lead CRUD, conversion (to job or estimate), and lead line-item
retrieval.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Leads")


# ---------------------------------------------------------------------------
# Pydantic models (kept for input validation)
# ---------------------------------------------------------------------------


class LeadAddress(BaseModel):
    model_config = ConfigDict(extra="forbid")

    city: Optional[str] = None
    state: Optional[str] = None
    street: Optional[str] = None
    street_line_2: Optional[str] = None
    zip: Optional[str] = None


class LeadCustomer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: str
    last_name: str
    email: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    mobile_number: Optional[str] = None
    company: Optional[str] = None
    home_number: Optional[str] = None
    work_number: Optional[str] = None
    lead_source: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    addresses: Optional[List[LeadAddress]] = None


class LeadLineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: Optional[str] = None
    kind: str
    name: str
    quantity: int
    unit_cost: float
    unit_price: float


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_id(payload: Any) -> Optional[str]:
    if isinstance(payload, dict):
        candidate = payload.get("id")
        if candidate:
            return str(candidate)
        for key in ("customer", "lead", "data"):
            nested = payload.get(key)
            if isinstance(nested, dict):
                nested_id = nested.get("id")
                if nested_id:
                    return str(nested_id)
    return None


# ---------------------------------------------------------------------------
# Lead CRUD
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_leads(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    status: Optional[str] = None,
    lead_source: Optional[str] = None,
    employee_ids: Optional[List[str]] = None,
    customer_id: Optional[str] = None,
    tag_ids: Optional[List[str]] = None,
    location_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Retrieve leads with optional filtering.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10, max: 100).
        sort_by: Sort field (``"created_at"``, ``"updated_at"``,
            ``"id"``, ``"status"``).
        sort_direction: ``"asc"`` or ``"desc"``.
        status: Lead status — ``"lost"``, ``"open"``, ``"won"``.
        lead_source: Filter by lead source name.
        employee_ids: Filter by assigned employee UUIDs.
        customer_id: Filter by customer UUID.
        tag_ids: Filter by tag UUIDs.
        location_ids: Filter by location UUIDs.

    Returns:
        Paginated list of leads.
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
    if status is not None:
        params["status"] = status
    if lead_source is not None:
        params["lead_source"] = lead_source
    if employee_ids:
        params["employee_ids"] = employee_ids
    if customer_id is not None:
        params["customer_id"] = customer_id
    if tag_ids:
        params["tag_ids"] = tag_ids
    if location_ids:
        params["location_ids"] = location_ids

    return await make_api_request("GET", "/leads", params=params or None)


@mcp.tool()
async def get_lead(lead_id: str) -> Dict[str, Any]:
    """Get a specific lead by ID.

    Args:
        lead_id: The unique identifier of the lead.
    """
    return await make_api_request("GET", f"/leads/{lead_id}")


@mcp.tool()
async def create_lead(
    customer_id: Optional[str] = None,
    customer: Optional[LeadCustomer] = None,
    assigned_employee_id: Optional[str] = None,
    address_id: Optional[str] = None,
    address: Optional[LeadAddress] = None,
    lead_source: Optional[str] = None,
    line_items: Optional[List[LeadLineItem]] = None,
    note: Optional[str] = None,
    tags: Optional[List[str]] = None,
    tax_name: Optional[str] = None,
    tax_rate: Optional[float] = None,
) -> Dict[str, Any]:
    """Create a new lead.

    Provide either *customer_id* (existing customer) or *customer* (new
    customer object).

    Args:
        customer_id: UUID of an existing customer.
        customer: New customer data (used when ``customer_id`` is empty).
        assigned_employee_id: Employee to assign.
        address_id: Existing address UUID.
        address: Inline address.
        lead_source: Lead source name.
        line_items: Array of line-item objects.
        note: Lead note.
        tags: Lead tags.
        tax_name: Tax name (e.g. ``"Sales Tax"``).
        tax_rate: Tax rate as a decimal (e.g. ``0.0825``).

    Returns:
        The created lead.
    """
    resolved_customer_id = (customer_id or "").strip() or None
    if not resolved_customer_id and not customer:
        return {"error": "customer_id or customer is required"}

    lead_data: Dict[str, Any] = {}
    if resolved_customer_id:
        lead_data["customer_id"] = resolved_customer_id
    if customer:
        lead_data["customer"] = customer.model_dump(exclude_none=True)
    if assigned_employee_id is not None:
        lead_data["assigned_employee_id"] = assigned_employee_id
    if address_id is not None:
        lead_data["address_id"] = address_id
    if address is not None:
        lead_data["address"] = address.model_dump(exclude_none=True)
    if lead_source is not None:
        lead_data["lead_source"] = lead_source
    if line_items is not None:
        lead_data["line_items"] = [
            item.model_dump(exclude_none=True) for item in line_items
        ]
    if note is not None:
        lead_data["note"] = note
    if tags is not None:
        lead_data["tags"] = tags
    if tax_name is not None:
        lead_data["tax_name"] = tax_name
    if tax_rate is not None:
        lead_data["tax_rate"] = tax_rate

    return await make_api_request("POST", "/leads", json=lead_data)


# ---------------------------------------------------------------------------
# Lead conversion
# ---------------------------------------------------------------------------


@mcp.tool()
async def convert_lead(
    lead_id: str,
    convert_type: str = "job",
) -> Dict[str, Any]:
    """Convert a lead to a job or estimate.

    Args:
        lead_id: The UUID of the lead to convert (required).
        convert_type: ``"job"`` or ``"estimate"`` (default: ``"job"``).

    Returns:
        Dict with ``job_id`` and/or ``estimate_id`` depending on the type.
    """
    data = {"type": convert_type}
    return await make_api_request(
        "POST", f"/leads/{lead_id}/convert", json=data
    )


# ---------------------------------------------------------------------------
# Lead Line Items
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_lead_line_items(
    lead_id: str,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
) -> Dict[str, Any]:
    """List all line items for a lead.

    Args:
        lead_id: UUID of the lead.
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    return await make_api_request(
        "GET", f"/leads/{lead_id}/line_items", params=params or None
    )


# ---------------------------------------------------------------------------
# Lead update (PATCH — outside spec but may work against the live API)
# ---------------------------------------------------------------------------


@mcp.tool()
async def update_lead(
    lead_id: str,
    status: Optional[str] = None,
    lead_source: Optional[str] = None,
    assigned_employee_id: Optional[str] = None,
    note: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Update fields on an existing lead.

    .. caution::
       The Housecall Pro OpenAPI spec does not document a PATCH endpoint
       for leads.  This tool is provided on a best-effort basis and may
       fail against some API versions.

    Args:
        lead_id: UUID of the lead to update.
        status: ``"lost"``, ``"open"``, or ``"won"``.
        lead_source: Updated lead source name.
        assigned_employee_id: Reassign to a different employee.
        note: Updated note.
        tags: Updated tag list.

    Returns:
        The updated lead or an error dict.
    """
    update_data: Dict[str, Any] = {}
    if status is not None:
        update_data["status"] = status
    if lead_source is not None:
        update_data["lead_source"] = lead_source
    if assigned_employee_id is not None:
        update_data["assigned_employee_id"] = assigned_employee_id
    if note is not None:
        update_data["note"] = note
    if tags is not None:
        update_data["tags"] = tags

    if not update_data:
        return {"error": "At least one field must be provided for update"}

    try:
        return await make_api_request(
            "PATCH", f"/leads/{lead_id}", json=update_data
        )
    except RuntimeError as exc:
        return {"error": str(exc)}


if __name__ == "__main__":
    mcp.run()
