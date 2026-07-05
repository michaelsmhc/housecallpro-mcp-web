#!/usr/bin/env python3
"""
Housecall Pro Material Categories MCP Server

.. note::
   The preferred endpoint for material categories is
   ``/api/price_book/material_categories`` (see
   :mod:`housecallpro_materials`).  This module provides the same
   operations — kept for backward compatibility but delegates to the
   price-book-scoped endpoint.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Material Categories")

ENDPOINT = "/api/price_book/material_categories"


@mcp.tool()
async def get_material_categories(
    parent_uuid: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve material categories.

    Args:
        parent_uuid: UUID of parent to get subcategories.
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
        "GET", ENDPOINT, params=params or None
    )


@mcp.tool()
async def create_material_category(
    name: str,
    parent_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a new material category.

    Args:
        name: Category name (required).
        parent_uuid: UUID of parent category to nest under.
            Omit to create a root-level category.
    """
    data: Dict[str, Any] = {"name": name}
    if parent_uuid is not None:
        data["parent_uuid"] = parent_uuid
    return await make_api_request("POST", ENDPOINT, json=data)


@mcp.tool()
async def update_material_category(
    category_uuid: str,
    name: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a material category.

    Args:
        category_uuid: UUID of the category to update.
        name: New name.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    return await make_api_request(
        "PUT", f"{ENDPOINT}/{category_uuid}", json=data
    )


@mcp.tool()
async def delete_material_category(category_uuid: str) -> Dict[str, Any]:
    """Delete a material category.

    Args:
        category_uuid: UUID of the category to delete.
    """
    return await make_api_request("DELETE", f"{ENDPOINT}/{category_uuid}")


if __name__ == "__main__":
    mcp.run()
