#!/usr/bin/env python3
"""
Housecall Pro Invoices MCP Server

Provides invoice CRUD, payments, line items, attachments, send/void/download,
and a preview endpoint.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from housecallpro_http import make_api_request

load_dotenv()

mcp = FastMCP("Housecall Pro Invoices")


# ---------------------------------------------------------------------------
# Job Invoices
# ---------------------------------------------------------------------------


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
        job_id: The job UUID.
        include_line_items: Include line items in response.
        include_attachments: Include attachments.
        include_payments: Include payment info.
        status: Filter by status (e.g. ``"open"``, ``"paid"``,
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


# ---------------------------------------------------------------------------
# Invoice list / detail
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_invoices(
    customer_uuid: Optional[str] = None,
    status: Optional[str] = None,
    due_at_min: Optional[str] = None,
    due_at_max: Optional[str] = None,
    amount_due_min: Optional[int] = None,
    amount_due_max: Optional[int] = None,
    created_at_min: Optional[str] = None,
    created_at_max: Optional[str] = None,
    paid_at_min: Optional[str] = None,
    paid_at_max: Optional[str] = None,
    payment_method: Optional[str] = None,
    location_ids: Optional[List[str]] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    sort_by: Optional[str] = None,
    sort_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve invoices with optional filters.

    Args:
        customer_uuid: Filter by customer UUID.
        status: Filter by status. Multiple values comma-separated
            (``"open"``, ``"pending_payment"``, ``"paid"``,
            ``"voided"``, ``"uncollectible"``, ``"canceled"``).
        due_at_min: Minimum due date (ISO 8601).
        due_at_max: Maximum due date (ISO 8601).
        amount_due_min: Minimum amount due in cents.
        amount_due_max: Maximum amount due in cents.
        created_at_min: Created after this date (ISO 8601).
        created_at_max: Created before this date (ISO 8601).
        paid_at_min: Paid after this date (ISO 8601).
        paid_at_max: Paid before this date (ISO 8601).
        payment_method: Payment method
            (``"consumer_financing"``, ``"credit_card"``, ``"ach"``,
            ``"external"``, ``"mobile_check_deposit"``).
        location_ids: Filter by location UUIDs.
        page: Page number.
        page_size: Results per page.
        sort_by: Sort field (``"amount"``, ``"created_at"``,
            ``"due_amount"``, ``"due_at"``, ``"invoice_number"``,
            ``"paid_at"``, ``"sent_at"``, ``"status"``, ``"updated_at"``).
        sort_direction: ``"asc"`` or ``"desc"``.

    Returns:
        Paginated list of invoices.
    """
    params: Dict[str, Any] = {}
    if customer_uuid is not None:
        params["customer_uuid"] = customer_uuid
    if location_ids:
        params["location_ids"] = location_ids
    if due_at_min is not None:
        params["due_at_min"] = due_at_min
    if due_at_max is not None:
        params["due_at_max"] = due_at_max
    if amount_due_min is not None:
        params["amount_due_min"] = amount_due_min
    if amount_due_max is not None:
        params["amount_due_max"] = amount_due_max
    if created_at_min is not None:
        params["created_at_min"] = created_at_min
    if created_at_max is not None:
        params["created_at_max"] = created_at_max
    if paid_at_min is not None:
        params["paid_at_min"] = paid_at_min
    if paid_at_max is not None:
        params["paid_at_max"] = paid_at_max
    if payment_method is not None:
        params["payment_method"] = payment_method
    if page is not None:
        params["page"] = page
    if page_size is not None:
        params["page_size"] = page_size
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_direction is not None:
        params["sort_direction"] = sort_direction

    # HCP API sends status as array param: status[]=open
    if status:
        statuses = [s.strip() for s in status.split(",")]
        params["status[]"] = statuses

    return await make_api_request("GET", "/invoices", params=params or None)


@mcp.tool()
async def get_invoice_by_id(invoice_uuid: str) -> Dict[str, Any]:
    """Get a single invoice by its UUID.

    Args:
        invoice_uuid: The invoice UUID.
    """
    return await make_api_request("GET", f"/api/invoices/{invoice_uuid}")


@mcp.tool()
async def preview_invoice(invoice_uuid: str) -> Dict[str, Any]:
    """Get the HTML preview of an invoice.

    Args:
        invoice_uuid: The invoice UUID.

    Returns:
        Dict with ``"raw_response"`` containing the HTML string.
    """
    return await make_api_request(
        "GET", f"/api/invoices/{invoice_uuid}/preview"
    )


# ---------------------------------------------------------------------------
# Invoice CRUD
# ---------------------------------------------------------------------------


@mcp.tool()
async def create_invoice(
    job_id: str,
    amount: Optional[float] = None,
    due_date: Optional[str] = None,
    due_terms: Optional[str] = None,
    message: Optional[str] = None,
    notes: Optional[str] = None,
    payment_methods: Optional[List[str]] = None,
    send_immediately: Optional[bool] = None,
    include_line_items: Optional[bool] = None,
) -> Dict[str, Any]:
    """Create a new invoice for a job.

    Args:
        job_id: The job UUID to invoice (required).
        amount: Invoice amount (if omitted, uses full job amount).
        due_date: Due date (``YYYY-MM-DD``).
        due_terms: Payment terms (``"net_15"``, ``"net_30"``,
            ``"due_on_completion"``, etc.).
        message: Customer-facing message.
        notes: Internal notes.
        payment_methods: Accepted payment methods.
        send_immediately: Send the invoice right away.
        include_line_items: Include job line items.
    """
    data: Dict[str, Any] = {"job_id": job_id}
    if amount is not None:
        data["amount"] = amount
    if due_date is not None:
        data["due_date"] = due_date
    if due_terms is not None:
        data["due_terms"] = due_terms
    if message is not None:
        data["message"] = message
    if notes is not None:
        data["notes"] = notes
    if payment_methods is not None:
        data["payment_methods"] = payment_methods
    if send_immediately is not None:
        data["send_immediately"] = send_immediately
    if include_line_items is not None:
        data["include_line_items"] = include_line_items
    return await make_api_request("POST", "/invoices", json=data)


@mcp.tool()
async def update_invoice(
    invoice_uuid: str,
    amount: Optional[float] = None,
    due_date: Optional[str] = None,
    due_terms: Optional[str] = None,
    message: Optional[str] = None,
    notes: Optional[str] = None,
    payment_methods: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Update an existing invoice.

    .. caution::
       This endpoint is not documented in the OpenAPI spec.  It is
      provided on a best-effort basis.

    Args:
        invoice_uuid: The invoice UUID.
        amount: Updated amount.
        due_date: Updated due date (``YYYY-MM-DD``).
        due_terms: Updated payment terms.
        message: Updated customer message.
        notes: Updated internal notes.
        payment_methods: Updated accepted payment methods.
    """
    data: Dict[str, Any] = {}
    if amount is not None:
        data["amount"] = amount
    if due_date is not None:
        data["due_date"] = due_date
    if due_terms is not None:
        data["due_terms"] = due_terms
    if message is not None:
        data["message"] = message
    if notes is not None:
        data["notes"] = notes
    if payment_methods is not None:
        data["payment_methods"] = payment_methods
    return await make_api_request(
        "PATCH", f"/invoices/{invoice_uuid}", json=data
    )


# ---------------------------------------------------------------------------
# Invoice actions
# ---------------------------------------------------------------------------


@mcp.tool()
async def send_invoice(
    invoice_uuid: str,
    delivery_method: str = "email",
    message: Optional[str] = None,
    include_attachments: Optional[bool] = None,
) -> Dict[str, Any]:
    """Send an invoice to the customer.

    Args:
        invoice_uuid: The invoice UUID.
        delivery_method: ``"email"``, ``"sms"``, or ``"print"``.
        message: Custom message.
        include_attachments: Whether to include job attachments.
    """
    data: Dict[str, Any] = {"delivery_method": delivery_method}
    if message is not None:
        data["message"] = message
    if include_attachments is not None:
        data["include_attachments"] = include_attachments
    return await make_api_request(
        "POST", f"/invoices/{invoice_uuid}/send", json=data
    )


@mcp.tool()
async def void_invoice(
    invoice_uuid: str,
    reason: Optional[str] = None,
) -> Dict[str, Any]:
    """Void an invoice (makes it unpayable).

    Args:
        invoice_uuid: The invoice UUID.
        reason: Reason for voiding.
    """
    data: Dict[str, Any] = {}
    if reason is not None:
        data["reason"] = reason
    return await make_api_request(
        "POST", f"/invoices/{invoice_uuid}/void", json=data
    )


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------


@mcp.tool()
async def mark_invoice_paid(
    invoice_uuid: str,
    amount_paid: float,
    payment_method: str = "cash",
    payment_date: Optional[str] = None,
    reference_number: Optional[str] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Record a payment against an invoice.

    Args:
        invoice_uuid: The invoice UUID.
        amount_paid: Amount that was paid.
        payment_method: ``"cash"``, ``"check"``, ``"credit_card"``,
            ``"ach"``, etc.
        payment_date: Date payment received (``YYYY-MM-DD``).
        reference_number: Payment reference number.
        notes: Payment notes.
    """
    data: Dict[str, Any] = {
        "amount_paid": amount_paid,
        "payment_method": payment_method,
    }
    if payment_date is not None:
        data["payment_date"] = payment_date
    if reference_number is not None:
        data["reference_number"] = reference_number
    if notes is not None:
        data["notes"] = notes
    return await make_api_request(
        "POST", f"/invoices/{invoice_uuid}/payments", json=data
    )


@mcp.tool()
async def get_invoice_payments(invoice_uuid: str) -> Dict[str, Any]:
    """Get all payments for an invoice.

    Args:
        invoice_uuid: The invoice UUID.
    """
    return await make_api_request(
        "GET", f"/invoices/{invoice_uuid}/payments"
    )


# ---------------------------------------------------------------------------
# Invoice Line Items
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_invoice_line_items(invoice_uuid: str) -> Dict[str, Any]:
    """Get line items for an invoice.

    Args:
        invoice_uuid: The invoice UUID.
    """
    return await make_api_request(
        "GET", f"/invoices/{invoice_uuid}/line_items"
    )


@mcp.tool()
async def add_invoice_line_item(
    invoice_uuid: str,
    name: str,
    quantity: float,
    price: float,
    unit: Optional[str] = None,
    description: Optional[str] = None,
    sku: Optional[str] = None,
    taxable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Add a line item to an invoice.

    Args:
        invoice_uuid: The invoice UUID.
        name: Line item name.
        quantity: Quantity.
        price: Price per unit.
        unit: Unit of measurement.
        description: Description.
        sku: SKU or product code.
        taxable: Whether the item is taxable.
    """
    data: Dict[str, Any] = {
        "name": name,
        "quantity": quantity,
        "price": price,
    }
    if unit is not None:
        data["unit"] = unit
    if description is not None:
        data["description"] = description
    if sku is not None:
        data["sku"] = sku
    if taxable is not None:
        data["taxable"] = taxable
    return await make_api_request(
        "POST", f"/invoices/{invoice_uuid}/line_items", json=data
    )


@mcp.tool()
async def update_invoice_line_item(
    invoice_uuid: str,
    line_item_id: str,
    name: Optional[str] = None,
    quantity: Optional[float] = None,
    price: Optional[float] = None,
    unit: Optional[str] = None,
    description: Optional[str] = None,
    sku: Optional[str] = None,
    taxable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Update a line item on an invoice.

    Args:
        invoice_uuid: The invoice UUID.
        line_item_id: The line item UUID.
        name: Updated name.
        quantity: Updated quantity.
        price: Updated price per unit.
        unit: Updated unit.
        description: Updated description.
        sku: Updated SKU.
        taxable: Updated taxable status.
    """
    data: Dict[str, Any] = {}
    if name is not None:
        data["name"] = name
    if quantity is not None:
        data["quantity"] = quantity
    if price is not None:
        data["price"] = price
    if unit is not None:
        data["unit"] = unit
    if description is not None:
        data["description"] = description
    if sku is not None:
        data["sku"] = sku
    if taxable is not None:
        data["taxable"] = taxable
    return await make_api_request(
        "PATCH",
        f"/invoices/{invoice_uuid}/line_items/{line_item_id}",
        json=data,
    )


@mcp.tool()
async def delete_invoice_line_item(
    invoice_uuid: str,
    line_item_id: str,
) -> Dict[str, Any]:
    """Delete a line item from an invoice.

    Args:
        invoice_uuid: The invoice UUID.
        line_item_id: The line item UUID.
    """
    return await make_api_request(
        "DELETE",
        f"/invoices/{invoice_uuid}/line_items/{line_item_id}",
    )


# ---------------------------------------------------------------------------
# Invoice Attachments
# ---------------------------------------------------------------------------


@mcp.tool()
async def get_invoice_attachments(invoice_uuid: str) -> Dict[str, Any]:
    """Get attachments for an invoice.

    Args:
        invoice_uuid: The invoice UUID.
    """
    return await make_api_request(
        "GET", f"/invoices/{invoice_uuid}/attachments"
    )


@mcp.tool()
async def add_invoice_attachment(
    invoice_uuid: str,
    name: str,
    file_data: str,
    content_type: str = "application/octet-stream",
) -> Dict[str, Any]:
    """Add an attachment to an invoice.

    Args:
        invoice_uuid: The invoice UUID.
        name: File name.
        file_data: Base64-encoded file content.
        content_type: MIME type.
    """
    data = {
        "name": name,
        "file_data": file_data,
        "content_type": content_type,
    }
    return await make_api_request(
        "POST", f"/invoices/{invoice_uuid}/attachments", json=data
    )


# ---------------------------------------------------------------------------
# Invoice PDF download
# ---------------------------------------------------------------------------


@mcp.tool()
async def download_invoice_pdf(
    invoice_uuid: str,
    include_attachments: Optional[bool] = None,
) -> Dict[str, Any]:
    """Get a download URL for the invoice PDF.

    Args:
        invoice_uuid: The invoice UUID.
        include_attachments: Whether to include attachments in PDF.
    """
    params: Dict[str, Any] = {}
    if include_attachments is not None:
        params["include_attachments"] = str(include_attachments).lower()
    return await make_api_request(
        "GET",
        f"/invoices/{invoice_uuid}/download",
        params=params or None,
    )


if __name__ == "__main__":
    mcp.run()
