#!/usr/bin/env python3
"""
Housecall Pro Job Invoices MCP Server

Thin wrapper — delegates to the shared HTTP client.  For richer
invoice filtering see ``invoices.get_invoices``.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Job Invoices")


@mcp.tool()
async def get_job_invoices(
    job_id: str,
    include_line_items: Optional[bool] = None,
    include_attachments: Optional[bool] = None,
    include_payments: Optional[bool] = None,
    status: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve all invoices for a specific job.

    Args:
        job_id: The job UUID (required).
        include_line_items: Include line items.
        include_attachments: Include attachments.
        include_payments: Include payment info.
        status: Filter by status (``"open"``, ``"paid"``,
            ``"voided"``, ``"draft"``).

    Returns:
        List of invoices for the job.
    """
    params: Dict[str, Any] = {}
    if include_line_items is not None:
        params["include_line_items"] = str(include_line_items).lower()
    if include_attachments is not None:
        params["include_attachments"] = str(include_attachments).lower()
    if include_payments is not None:
        params["include_payments"] = str(include_payments).lower()
    if status is not None:
        params["status"] = status
    return await make_api_request(
        "GET", f"/jobs/{job_id}/invoices", params=params or None
    )


if __name__ == "__main__":
    import asyncio

    mcp.run()
