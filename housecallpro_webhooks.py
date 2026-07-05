#!/usr/bin/env python3
"""
Housecall Pro Webhooks MCP Server
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Webhooks")

WEBHOOKS_ENDPOINT = "/webhooks/subscription"


@mcp.tool()
async def create_webhook_subscription(
    url: str,
    events: List[str],
    description: Optional[str] = None,
    is_active: Optional[bool] = True,
) -> Dict[str, Any]:
    """Create a new webhook subscription.

    Once subscribed, you will begin receiving events for the company on
    your webhook endpoint.

    Args:
        url: The URL where webhook events will be sent (required).
        events: List of event types to subscribe to
            (e.g. ``["job.created", "invoice.updated"]``).
        description: Optional description.
        is_active: Whether the subscription is active (default: True).

    Available event types include:
    ``appointment.created``, ``appointment.updated``, ``appointment.deleted``,
    ``job.created``, ``job.updated``, ``job.completed``, ``customer.created``,
    ``customer.updated``, ``estimate.created``, ``estimate.updated``,
    ``invoice.created``, ``invoice.updated``, ``lead.created``,
    ``lead.updated``.
    """
    data: Dict[str, Any] = {"url": url, "events": events}
    if description is not None:
        data["description"] = description
    if is_active is not None:
        data["is_active"] = is_active
    return await make_api_request("POST", WEBHOOKS_ENDPOINT, json=data)


@mcp.tool()
async def delete_webhook_subscription() -> Dict[str, Any]:
    """Delete the company's webhook subscription.

    After deletion the company stops receiving events.
    """
    return await make_api_request("DELETE", WEBHOOKS_ENDPOINT)


if __name__ == "__main__":
    mcp.run()
