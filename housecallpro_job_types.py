#!/usr/bin/env python3
"""
Housecall Pro Job Types MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Job Types")

JOB_TYPES_ENDPOINT = "/job_fields/job_types"


@mcp.tool()
async def get_job_types(
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    name: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve job types.

    Args:
        page: Page number.
        page_size: Results per page.
        name: Filter by job type name (partial match).

    Returns:
        Paginated list of job types.
    """
    params: Dict[str, Any] = {}
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if name is not None:
        params["name"] = name
    return await make_api_request(
        "GET", JOB_TYPES_ENDPOINT, params=params or None
    )


@mcp.tool()
async def create_job_type(name: str) -> Dict[str, Any]:
    """Create a new job type.

    Args:
        name: Name of the job type (required).
    """
    return await make_api_request(
        "POST", JOB_TYPES_ENDPOINT, json={"name": name}
    )


@mcp.tool()
async def update_job_type(
    job_type_id: str,
    name: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a job type.

    Args:
        job_type_id: UUID of the job type to update.
        name: New name.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    return await make_api_request(
        "PUT", f"{JOB_TYPES_ENDPOINT}/{job_type_id}", json=data
    )


@mcp.tool()
async def get_job_type_by_id(job_type_id: str) -> Dict[str, Any]:
    """Get a specific job type by ID.

    Args:
        job_type_id: UUID of the job type.
    """
    return await make_api_request(
        "GET", f"{JOB_TYPES_ENDPOINT}/{job_type_id}"
    )


if __name__ == "__main__":
    import asyncio

    mcp.run()
