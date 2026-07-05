#!/usr/bin/env python3
"""
Housecall Pro Materials (Price Book) MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Materials")


# ---------------------------------------------------------------------------
# Material Categories (price-book-scoped)
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_material_categories(
    parent_uuid: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Get material categories from the price book.

    Args:
        parent_uuid: UUID of parent category to get subcategories.
            Omit for root-level categories.
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        sort_by: Sort field (``"name"``, ``"created_at"``, ``"updated_at"``).
        sort_direction: ``"asc"`` or ``"desc"``.
    """
    params: Dict[str, Any] = {}
    if parent_uuid is not None:
        params["parent_uuid"] = parent_uuid
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    return await make_api_request(
        "GET", "/api/price_book/material_categories", params=params or None
    )


@mcp.tool()
async def find_category_by_name(
    category_name: str, parent_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Find a material category by name (case-insensitive search).

    Args:
        category_name: Name to search for (case-insensitive).
        parent_uuid: Search within a specific parent category.
            Omit to search root-level categories.
    """
    categories_result = await get_material_categories(parent_uuid=parent_uuid)
    if "error" in categories_result:
        return categories_result

    categories = categories_result.get("data", [])
    target = category_name.lower()

    for cat in categories:
        if target in cat.get("name", "").lower():
            return {
                "found": True,
                "category": cat,
                "uuid": cat.get("uuid"),
                "name": cat.get("name"),
                "parent_uuid": parent_uuid,
            }

    return {
        "found": False,
        "message": f"No category found containing '{category_name}'"
        + (
            f" under parent {parent_uuid}" if parent_uuid else " at root level"
        ),
    }


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_materials(
    material_category_uuid: str,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    name: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve materials under a category.

    Args:
        material_category_uuid: UUID of the material category (required).
        page: Page number (default: 1).
        page_size: Results per page (default: 10).
        name: Filter by material name.
        sort_by: Sort field (``"name"``, ``"created_at"``, ``"updated_at"``).
        sort_direction: ``"asc"`` or ``"desc"``.
    """
    params: Dict[str, Any] = {
        "material_category_uuid": material_category_uuid
    }
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if name is not None:
        params["name"] = name
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction
    return await make_api_request(
        "GET", "/api/price_book/materials", params=params
    )


@mcp.tool()
async def create_material(
    material_category_uuid: str,
    name: str,
    price: int,
    cost: int,
    description: Optional[str] = None,
    unit_of_measure: Optional[str] = None,
    part_number: Optional[str] = None,
    flat_rate_enabled: Optional[bool] = None,
    taxable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Create a new price-book material.

    Args:
        material_category_uuid: UUID of the parent category (required).
        name: Material name (required).
        price: Selling price in cents (required).
        cost: Cost in cents (required).
        description: Material description.
        unit_of_measure: Unit (e.g. ``"each"``, ``"foot"``, ``"gallon"``).
        part_number: Manufacturer part / SKU.
        flat_rate_enabled: Whether flat-rate pricing is enabled.
        taxable: Whether the material is taxable.
    """
    data: Dict[str, Any] = {
        "material_category_uuid": material_category_uuid,
        "name": name,
        "price": price,
        "cost": cost,
    }
    if description is not None:
        data["description"] = description
    if unit_of_measure is not None:
        data["unit_of_measure"] = unit_of_measure
    if part_number is not None:
        data["part_number"] = part_number
    if flat_rate_enabled is not None:
        data["flat_rate_enabled"] = flat_rate_enabled
    if taxable is not None:
        data["taxable"] = taxable
    return await make_api_request(
        "POST",
        f"/api/price_book/materials?material_category_uuid={material_category_uuid}",
        json=data,
    )


@mcp.tool()
async def update_material(
    material_uuid: str,
    name: Optional[str] = None,
    price: Optional[int] = None,
    cost: Optional[int] = None,
    description: Optional[str] = None,
    unit_of_measure: Optional[str] = None,
    part_number: Optional[str] = None,
    flat_rate_enabled: Optional[bool] = None,
    taxable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Update a price-book material.

    Args:
        material_uuid: UUID of the material to update.
        name: New name.
        price: New selling price in cents.
        cost: New cost in cents.
        description: New description.
        unit_of_measure: New unit.
        part_number: New part number / SKU.
        flat_rate_enabled: New flat-rate status.
        taxable: New taxable status.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    if price is not None:
        data["price"] = price
    if cost is not None:
        data["cost"] = cost
    if description is not None:
        data["description"] = description
    if unit_of_measure is not None:
        data["unit_of_measure"] = unit_of_measure
    if part_number is not None:
        data["part_number"] = part_number
    if flat_rate_enabled is not None:
        data["flat_rate_enabled"] = flat_rate_enabled
    if taxable is not None:
        data["taxable"] = taxable
    return await make_api_request(
        "PUT", f"/api/price_book/materials/{material_uuid}", json=data
    )


@mcp.tool()
async def delete_material(material_uuid: str) -> Dict[str, Any]:
    """Delete a price-book material.

    Args:
        material_uuid: UUID of the material to delete.
    """
    return await make_api_request(
        "DELETE", f"/api/price_book/materials/{material_uuid}"
    )


if __name__ == "__main__":
    mcp.run()
