#!/usr/bin/env python3
"""
Housecall Pro Price Forms (Price Book) MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Price Forms")

ENDPOINT = "/api/price_book/price_forms"


@mcp.tool()
async def get_price_forms(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
) -> Dict[str, Any]:
    """List active price-book price forms.

    Args:
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    return await make_api_request("GET", ENDPOINT, params=params or None)


@mcp.tool()
async def get_price_form(uuid: str) -> Dict[str, Any]:
    """Get a single price form by ID.

    Args:
        uuid: The price-form UUID (e.g. ``"pbpf_…"``).
    """
    return await make_api_request("GET", f"{ENDPOINT}/{uuid}")


@mcp.tool()
async def create_price_form(
    name: str,
    description: Optional[str] = None,
    taxable: Optional[bool] = None,
    olb_enabled: Optional[bool] = None,
    duration_in_minutes: Optional[int] = None,
    dynamic_duration_enabled: Optional[bool] = None,
    bookable_as: Optional[str] = None,
    automatically_add_to_new_job: Optional[bool] = None,
    question_1: Optional[str] = None,
    question_2: Optional[str] = None,
    service_area_pricing_enabled: Optional[bool] = None,
    default_service_zone_id: Optional[str] = None,
    fields_attributes: Optional[List[Dict[str, Any]]] = None,
    assigned: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Create a new price-book price form.

    Args:
        name: Display name (required).
        description: Description of the service.
        taxable: Whether the price form is taxable.
        olb_enabled: Whether online booking is enabled.
        duration_in_minutes: Default duration.
        dynamic_duration_enabled: Whether field selections can
            extend the duration.
        bookable_as: ``"job"`` or ``"estimate"``.
        automatically_add_to_new_job: Auto-add to new jobs.
        question_1: Custom booking question.
        question_2: Custom booking question.
        service_area_pricing_enabled: Whether service-area pricing
            is enabled.
        default_service_zone_id: Default service-zone UUID.
        fields_attributes: List of field definitions. Each field
            has ``name``, ``kind`` (``"single_select"``,
            ``"multiple_select"``, ``"quantity_select"``,
            ``"numerical_range"``), ``price`` (cents),
            ``order_index``, ``duration_in_minutes``, and
            ``options_attributes``.
        assigned: Dict with ``pros`` (list of
            ``{"uuid": …, "full_name": …}``) and/or
            ``tags`` (list of str).
    """
    data: Dict[str, Any] = {"name": name}
    if description is not None:
        data["description"] = description
    if taxable is not None:
        data["taxable"] = taxable
    if olb_enabled is not None:
        data["olb_enabled"] = olb_enabled
    if duration_in_minutes is not None:
        data["duration_in_minutes"] = duration_in_minutes
    if dynamic_duration_enabled is not None:
        data["dynamic_duration_enabled"] = dynamic_duration_enabled
    if bookable_as is not None:
        data["bookable_as"] = bookable_as
    if automatically_add_to_new_job is not None:
        data["automatically_add_to_new_job"] = automatically_add_to_new_job
    if question_1 is not None:
        data["question_1"] = question_1
    if question_2 is not None:
        data["question_2"] = question_2
    if service_area_pricing_enabled is not None:
        data["service_area_pricing_enabled"] = service_area_pricing_enabled
    if default_service_zone_id is not None:
        data["default_service_zone_id"] = default_service_zone_id
    if fields_attributes is not None:
        data["fields_attributes"] = fields_attributes
    if assigned is not None:
        data["assigned"] = assigned
    return await make_api_request("POST", ENDPOINT, json=data)


@mcp.tool()
async def update_price_form(
    uuid: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    taxable: Optional[bool] = None,
    olb_enabled: Optional[bool] = None,
    duration_in_minutes: Optional[int] = None,
    dynamic_duration_enabled: Optional[bool] = None,
    bookable_as: Optional[str] = None,
    automatically_add_to_new_job: Optional[bool] = None,
    question_1: Optional[str] = None,
    question_2: Optional[str] = None,
    service_area_pricing_enabled: Optional[bool] = None,
    default_service_zone_id: Optional[str] = None,
    fields_attributes: Optional[List[Dict[str, Any]]] = None,
    assigned: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Update a price-book price form.

    Args:
        uuid: Price-form UUID.
        name: Display name.
        description: Description.
        taxable: Taxable status.
        olb_enabled: Online booking enabled.
        duration_in_minutes: Default duration.
        dynamic_duration_enabled: Dynamic duration.
        bookable_as: ``"job"`` or ``"estimate"``.
        automatically_add_to_new_job: Auto-add to new jobs.
        question_1: Custom booking question.
        question_2: Custom booking question.
        service_area_pricing_enabled: Service-area pricing.
        default_service_zone_id: Default service-zone UUID.
        fields_attributes: Field definitions.
        assigned: Pro/tag assignments.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    if description is not None:
        data["description"] = description
    if taxable is not None:
        data["taxable"] = taxable
    if olb_enabled is not None:
        data["olb_enabled"] = olb_enabled
    if duration_in_minutes is not None:
        data["duration_in_minutes"] = duration_in_minutes
    if dynamic_duration_enabled is not None:
        data["dynamic_duration_enabled"] = dynamic_duration_enabled
    if bookable_as is not None:
        data["bookable_as"] = bookable_as
    if automatically_add_to_new_job is not None:
        data["automatically_add_to_new_job"] = automatically_add_to_new_job
    if question_1 is not None:
        data["question_1"] = question_1
    if question_2 is not None:
        data["question_2"] = question_2
    if service_area_pricing_enabled is not None:
        data["service_area_pricing_enabled"] = service_area_pricing_enabled
    if default_service_zone_id is not None:
        data["default_service_zone_id"] = default_service_zone_id
    if fields_attributes is not None:
        data["fields_attributes"] = fields_attributes
    if assigned is not None:
        data["assigned"] = assigned
    return await make_api_request("PUT", f"{ENDPOINT}/{uuid}", json=data)


@mcp.tool()
async def delete_price_form(uuid: str) -> Dict[str, Any]:
    """Delete a price form.

    Args:
        uuid: Price-form UUID to delete.
    """
    return await make_api_request("DELETE", f"{ENDPOINT}/{uuid}")


if __name__ == "__main__":
    mcp.run()
