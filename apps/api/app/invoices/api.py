from fastapi import APIRouter

from app.auth.access import Access
from app.invoices.model import Invoice
from app.invoices.schema import InvoiceCreate, InvoiceResponse
from app.invoices.service import cancel, create, list_invoices, send, show_one

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post("", response_model=InvoiceResponse, status_code=201)
def create_invoice(request: InvoiceCreate, access: Access):
    access.organization(request.organization_id, write=True)
    return create(access.db, request, access.user.id)


@router.get("", response_model=list[InvoiceResponse])
def get_invoices(organization_id: int, access: Access):
    access.organization(organization_id)
    return list_invoices(access.db, organization_id)


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, access: Access):
    return show_one(access.db, access.record(Invoice, invoice_id, "Invoice"))


@router.post("/{invoice_id}/send", response_model=InvoiceResponse)
def send_invoice(invoice_id: int, access: Access):
    return send(access.db, access.record(Invoice, invoice_id, "Invoice", write=True, lock=True), access.user.id)


@router.post("/{invoice_id}/cancel", response_model=InvoiceResponse)
def cancel_invoice(invoice_id: int, access: Access):
    return cancel(access.db, access.record(Invoice, invoice_id, "Invoice", write=True, lock=True), access.user.id)
