#!/usr/bin/env python3
"""
Housecall Pro Pipeline MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Pipeline")


@mcp.tool()
async def get_pipeline_statuses(
    resource_type: str,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
) -> Dict[str, Any]:
    """Retrieve pipeline statuses for a resource type.

    Returns an empty array for organisations without pipeline enabled.

    Args:
        resource_type: ``"lead"``, ``"job"``, or ``"estimate"`` (required).
        page: Page number (default: 1).
        page_size: Results per page (default: 10).

    Returns:
        Paginated list of pipeline statuses.
    """
    params: Dict[str, Any] = {"resource_type": resource_type}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    return await make_api_request(
        "GET", "/pipeline/statuses", params=params
    )


@mcp.tool()
async def update_pipeline_status(
    resource_type: str,
    resource_id: str,
    status_id: str,
) -> Dict[str, Any]:
    """Update pipeline status for a lead, job, or estimate.

    .. note::
       Only forward movement is allowed — the target status must have
       an order value >= the current status.

    Args:
        resource_type: ``"lead"``, ``"job"``, or ``"estimate"``.
        resource_id: UUID of the resource.
        status_id: UUID of the target pipeline status.

    Returns:
        Dict with ``status_id``, ``resource_id``, ``resource_type``,
        and ``name``.
    """
    data = {
        "resource_type": resource_type,
        "resource_id": resource_id,
        "status_id": status_id,
    }
    return await make_api_request(
        "PUT", "/pipeline/statuses", json=data
    )


if __name__ == "__main__":
    mcp.run()
