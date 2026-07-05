#!/usr/bin/env python3
"""
Housecall Pro Checklists MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Checklists")


@mcp.tool()
async def get_checklists(
    job_uuids: Optional[List[str]] = None,
    estimate_uuids: Optional[List[str]] = None,
    page: Optional[int] = None,
    per_page: Optional[int] = None,
) -> Dict[str, Any]:
    """Retrieve checklists for jobs or estimates.

    At least one of *job_uuids* or *estimate_uuids* must be provided.

    Args:
        job_uuids: List of job UUIDs to fetch checklists for.
        estimate_uuids: List of estimate UUIDs to fetch checklists for.
        page: Page number (default: 1).
        per_page: Results per page (default: 10).

    Returns:
        Dict with a ``checklists`` key.
    """
    if not job_uuids and not estimate_uuids:
        return {
            "error": "Provide at least one of job_uuids or estimate_uuids"
        }

    params: Dict[str, Any] = {}
    if job_uuids:
        params["job_uuids"] = job_uuids
    if estimate_uuids:
        params["estimate_uuids"] = estimate_uuids
    if page is not None:
        params["page"] = page
    if per_page is not None:
        params["per_page"] = per_page
    return await make_api_request(
        "GET", "/checklists", params=params
    )


if __name__ == "__main__":
    mcp.run()
