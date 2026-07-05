#!/usr/bin/env python3
"""
Housecall Pro Application MCP Server
"""

from __future__ import annotations

from typing import Any, Dict

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Application")


@mcp.tool()
async def get_application() -> Dict[str, Any]:
    """Retrieve application details and status."""
    return await make_api_request("GET", "/application")


@mcp.tool()
async def enable_application() -> Dict[str, Any]:
    """Enable the application."""
    return await make_api_request("POST", "/application/enable")


@mcp.tool()
async def disable_application() -> Dict[str, Any]:
    """Disable the application."""
    return await make_api_request("POST", "/application/disable")


if __name__ == "__main__":
    mcp.run()
