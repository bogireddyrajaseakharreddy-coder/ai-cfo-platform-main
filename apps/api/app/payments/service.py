from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts.constants import ACCOUNTS_RECEIVABLE, BANK, CASH
from app.core.enums import InvoiceStatus, PaymentMethod, PaymentStatus
from app.invoices.model import Invoice
from app.invoices.service import UNPAID, ZERO, next_number, paid_by_invoice
from app.journal_entries.service import post, reverse_source
from app.payments.model import Payment
from app.payments.schema import PaymentCreate


def set_status(invoice: Invoice, paid: Decimal) -> None:
    if paid <= 0:
        invoice.status = InvoiceStatus.SENT
    elif paid < invoice.total:
        invoice.status = InvoiceStatus.PARTIALLY_PAID
    else:
        invoice.status = InvoiceStatus.PAID


def create(db: Session, invoice: Invoice, request: PaymentCreate, user_id: int) -> Payment:
    """The invoice row is locked, so two payments cannot both use the same balance."""
    if invoice.status not in UNPAID:
        raise HTTPException(409, "Only an issued, unpaid invoice can take a payment")
    paid = paid_by_invoice(db, [invoice.id]).get(invoice.id, ZERO)
    if request.amount > invoice.total - paid:
        raise HTTPException(422, f"Only {invoice.total - paid} is outstanding on this invoice")
    payment = Payment(
        **request.model_dump(),
        organization_id=invoice.organization_id,
        customer_id=invoice.customer_id,
        payment_number=next_number(db, Payment, Payment.payment_number, invoice.organization_id, "PAY"),
        status=PaymentStatus.COMPLETED,
        created_by=user_id,
    )
    db.add(payment)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Another payment was saved at the same time. Please try again") from None
    set_status(invoice, paid + request.amount)
    post(
        db,
        organization_id=invoice.organization_id,
        user_id=user_id,
        entry_date=request.payment_date,
        source=f"payment:{payment.id}",
        reference=payment.payment_number,
        description=f"Payment for {invoice.invoice_number}",
        lines=[
            (CASH if request.payment_method == PaymentMethod.CASH else BANK, request.amount, ZERO),
            (ACCOUNTS_RECEIVABLE, ZERO, request.amount),
        ],
    )
    db.commit()
    return payment


def cancel(db: Session, invoice: Invoice, payment: Payment, user_id: int) -> Payment:
    db.refresh(payment)
    if payment.status == PaymentStatus.CANCELLED:
        raise HTTPException(409, "This payment is already cancelled")
    payment.status = PaymentStatus.CANCELLED
    payment.updated_by = user_id
    db.flush()
    set_status(invoice, paid_by_invoice(db, [invoice.id]).get(invoice.id, ZERO))
    reverse_source(db, payment.organization_id, f"payment:{payment.id}", user_id)
    db.commit()
    return payment


def list_payments(db: Session, organization_id: int) -> list[Payment]:
    return list(
        db.scalars(
            select(Payment)
            .where(Payment.organization_id == organization_id)
            .order_by(Payment.payment_date.desc(), Payment.id.desc())
        )
    )
