#!/usr/bin/env python3
"""
Housecall Pro Customers MCP Server

This server provides customer management functionality for Housecall Pro,
including CRUD operations for customers and their addresses.

All API calls are routed through the shared :mod:`housecallpro_http` module.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Customers")


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_customers(
    q: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
    location_ids: Optional[List[str]] = None,
    expand: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Search and retrieve customers from Housecall Pro.

    Args:
        q: Search query — matches against name, email, mobile number and
           address (free-text).
        page: Page number (default: 1).
        page_size: Results per page (default: 10, max: 200).
        sort_by: Attribute to sort by (e.g. ``"created_at"``).
        sort_direction: ``"asc"`` or ``"desc"`` (default: ``"desc"``).
        location_ids: Filter by location UUIDs (ignored when ``X-Company-Id``
                      header is set).
        expand: Extra data to include — ``"attachments"``, ``"do_not_service"``.

    Returns:
        Paginated list of customers.
    """
    params: Dict[str, Any] = {}
    if q is not None:
        params["q"] = q
    if page is not None:
        params["page"] = max(1, int(page))
    if page_size is not None:
        params["page_size"] = max(1, min(int(page_size), 200))
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    if location_ids:
        params["location_ids"] = location_ids
    if expand:
        params["expand"] = expand

    return await make_api_request("GET", "/customers", params=params or None)


@mcp.tool()
async def get_customer(customer_id: str) -> Dict[str, Any]:
    """Get a specific customer by ID.

    Args:
        customer_id: The unique identifier for the customer.
    """
    try:
        return await make_api_request("GET", f"/customers/{customer_id}")
    except RuntimeError as exc:
        if "404" in str(exc):
            return {"error": f"Customer {customer_id} not found"}
        raise


@mcp.tool()
async def create_customer(
    first_name: str,
    last_name: str,
    email: Optional[str] = None,
    mobile_number: Optional[str] = None,
    home_number: Optional[str] = None,
    work_number: Optional[str] = None,
    company: Optional[str] = None,
    notifications_enabled: Optional[bool] = True,
    lead_source: Optional[str] = None,
    tags: Optional[List[str]] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a new customer.

    Args:
        first_name: Customer's first name (required).
        last_name: Customer's last name (required).
        email: Customer's email address.
        mobile_number: Customer's mobile phone number.
        home_number: Customer's home phone number.
        work_number: Customer's work phone number.
        company: Company name.
        notifications_enabled: Whether notifications are enabled (default: True).
        lead_source: How the customer was acquired.
        tags: List of tags to assign to the customer.
        notes: Notes about the customer.
    """
    customer_data: Dict[str, Any] = {
        "first_name": first_name,
        "last_name": last_name,
    }

    if email is not None:
        customer_data["email"] = email
    if mobile_number is not None:
        customer_data["mobile_number"] = mobile_number
    if home_number is not None:
        customer_data["home_number"] = home_number
    if work_number is not None:
        customer_data["work_number"] = work_number
    if company is not None:
        customer_data["company"] = company
    if notifications_enabled is not None:
        customer_data["notifications_enabled"] = notifications_enabled
    if lead_source is not None:
        customer_data["lead_source"] = lead_source
    if tags is not None:
        customer_data["tags"] = tags
    if notes is not None:
        customer_data["notes"] = notes

    return await make_api_request("POST", "/customers", json=customer_data)


@mcp.tool()
async def update_customer(
    customer_id: str,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
    mobile_number: Optional[str] = None,
    home_number: Optional[str] = None,
    work_number: Optional[str] = None,
    company: Optional[str] = None,
    notifications_enabled: Optional[bool] = None,
    lead_source: Optional[str] = None,
    tags: Optional[List[str]] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Update an existing customer.

    Only the fields you provide will be changed.

    Args:
        customer_id: The unique identifier for the customer (required).
        first_name: Customer's first name.
        last_name: Customer's last name.
        email: Customer's email address.
        mobile_number: Customer's mobile phone number.
        home_number: Customer's home phone number.
        work_number: Customer's work phone number.
        company: Company name.
        notifications_enabled: Whether notifications are enabled.
        lead_source: How the customer was acquired.
        tags: List of tags to assign to the customer.
        notes: Notes about the customer.
    """
    customer_data: Dict[str, Any] = {}

    if first_name is not None:
        customer_data["first_name"] = first_name
    if last_name is not None:
        customer_data["last_name"] = last_name
    if email is not None:
        customer_data["email"] = email
    if mobile_number is not None:
        customer_data["mobile_number"] = mobile_number
    if home_number is not None:
        customer_data["home_number"] = home_number
    if work_number is not None:
        customer_data["work_number"] = work_number
    if company is not None:
        customer_data["company"] = company
    if notifications_enabled is not None:
        customer_data["notifications_enabled"] = notifications_enabled
    if lead_source is not None:
        customer_data["lead_source"] = lead_source
    if tags is not None:
        customer_data["tags"] = tags
    if notes is not None:
        customer_data["notes"] = notes

    return await make_api_request("PUT", f"/customers/{customer_id}", json=customer_data)


# ---------------------------------------------------------------------------
# Addresses
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_customer_addresses(
    customer_id: str,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Get all addresses for a customer.

    Args:
        customer_id: The unique identifier for the customer.
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        sort_by: Attribute to sort by (``"created_at"``, ``"updated_at"``).
        sort_direction: ``"asc"`` or ``"desc"`` (default: ``"desc"``).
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

    return await make_api_request(
        "GET", f"/customers/{customer_id}/addresses", params=params or None
    )


@mcp.tool()
async def get_customer_address(
    customer_id: str, address_id: str
) -> Dict[str, Any]:
    """Get a specific address for a customer.

    Args:
        customer_id: The unique identifier for the customer.
        address_id: The unique identifier for the address.
    """
    try:
        return await make_api_request(
            "GET", f"/customers/{customer_id}/addresses/{address_id}"
        )
    except RuntimeError as exc:
        if "404" in str(exc):
            return {
                "error": f"Address {address_id} not found for customer {customer_id}"
            }
        raise


@mcp.tool()
async def create_customer_address(
    customer_id: str,
    street: str,
    city: str,
    state: str,
    zip: str,
    country: str = "US",
    street_line_2: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
) -> Dict[str, Any]:
    """Create a new address for a customer.

    Args:
        customer_id: The unique identifier for the customer (required).
        street: Street address (required).
        city: City (required).
        state: State (required).
        zip: ZIP or postal code (required).
        country: Country code (default: ``"US"``).
        street_line_2: Apartment, suite, etc.
        latitude: Geographic latitude.
        longitude: Geographic longitude.
    """
    address_data: Dict[str, Any] = {
        "street": street,
        "city": city,
        "state": state,
        "zip": zip,
        "country": country,
    }

    if street_line_2 is not None:
        address_data["street_line_2"] = street_line_2
    if latitude is not None:
        address_data["latitude"] = latitude
    if longitude is not None:
        address_data["longitude"] = longitude

    return await make_api_request(
        "POST", f"/customers/{customer_id}/addresses", json=address_data
    )


if __name__ == "__main__":
    mcp.run()
