#!/usr/bin/env python3
"""
Housecall Pro Job Appointments MCP Server

Appointments are nested under jobs in the Housecall Pro API. The tools
are named ``appointments.*`` for backward compatibility with the existing
MCP namespace.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Appointments")


@mcp.tool()
async def get_job_appointments(job_id: str) -> Dict[str, Any]:
    """Get all appointments for a job.

    Args:
        job_id: ID of the job.
    """
    return await make_api_request("GET", f"/jobs/{job_id}/appointments")


@mcp.tool()
async def create_job_appointment(
    job_id: str,
    start_time: str,
    end_time: str,
    dispatched_employees_ids: List[str],
    arrival_window_minutes: Optional[int] = None,
) -> Dict[str, Any]:
    """Create an appointment on a job.

    Args:
        job_id: ID of the job.
        start_time: Start time (ISO 8601, required).
        end_time: End time (ISO 8601, required).
        dispatched_employees_ids: List of pro UUIDs to assign
            (required).
        arrival_window_minutes: Arrival window in minutes.
    """
    data: Dict[str, Any] = {
        "start_time": start_time,
        "end_time": end_time,
        "dispatched_employees_ids": dispatched_employees_ids,
    }
    if arrival_window_minutes is not None:
        data["arrival_window_minutes"] = arrival_window_minutes
    return await make_api_request(
        "POST", f"/jobs/{job_id}/appointments", json=data
    )


@mcp.tool()
async def update_job_appointment(
    job_id: str,
    appointment_id: str,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    arrival_window_minutes: Optional[int] = None,
    dispatched_employees_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Update an appointment on a job.

    Args:
        job_id: ID of the job.
        appointment_id: ID of the appointment to update.
        start_time: Updated start time (ISO 8601).
        end_time: Updated end time (ISO 8601).
        arrival_window_minutes: Updated arrival window.
        dispatched_employees_ids: Updated pro assignments.
    """
    data: Dict[str, Any] = {}
    if start_time is not None:
        data["start_time"] = start_time
    if end_time is not None:
        data["end_time"] = end_time
    if arrival_window_minutes is not None:
        data["arrival_window_minutes"] = arrival_window_minutes
    if dispatched_employees_ids is not None:
        data["dispatched_employees_ids"] = dispatched_employees_ids
    return await make_api_request(
        "PUT", f"/jobs/{job_id}/appointments/{appointment_id}", json=data
    )


@mcp.tool()
async def delete_job_appointment(
    job_id: str, appointment_id: str
) -> Dict[str, Any]:
    """Delete an appointment from a job.

    Args:
        job_id: ID of the job.
        appointment_id: ID of the appointment to delete.
    """
    return await make_api_request(
        "DELETE", f"/jobs/{job_id}/appointments/{appointment_id}"
    )


if __name__ == "__main__":
    mcp.run()
