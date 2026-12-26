from fastapi import APIRouter

from app.auth.access import Access
from app.invoices.model import Invoice
from app.payments.model import Payment
from app.payments.schema import PaymentCreate, PaymentResponse
from app.payments.service import cancel, create, list_payments

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("", response_model=PaymentResponse, status_code=201)
def create_payment(request: PaymentCreate, access: Access):
    invoice = access.record(Invoice, request.invoice_id, "Invoice", write=True, lock=True)
    return create(access.db, invoice, request, access.user.id)


@router.get("", response_model=list[PaymentResponse])
def get_payments(organization_id: int, access: Access):
    access.organization(organization_id)
    return list_payments(access.db, organization_id)


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, access: Access):
    return access.record(Payment, payment_id, "Payment")


@router.post("/{payment_id}/cancel", response_model=PaymentResponse)
def cancel_payment(payment_id: int, access: Access):
    payment = access.record(Payment, payment_id, "Payment", write=True)
    invoice = access.record(Invoice, payment.invoice_id, "Invoice", write=True, lock=True)
    return cancel(access.db, invoice, payment, access.user.id)
