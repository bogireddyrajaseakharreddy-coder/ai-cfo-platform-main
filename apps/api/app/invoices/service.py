from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.accounts.constants import ACCOUNTS_RECEIVABLE, GST_PAYABLE, SALES_REVENUE
from app.core.enums import InvoiceStatus, PaymentStatus
from app.customers.model import Customer
from app.invoices.model import Invoice, InvoiceItem
from app.invoices.schema import InvoiceCreate, InvoiceItemCreate, InvoiceItemResponse, InvoiceResponse
from app.journal_entries.service import post, reverse_source
from app.payments.model import Payment

ZERO = Decimal("0.00")
ISSUED = (InvoiceStatus.SENT, InvoiceStatus.PARTIALLY_PAID, InvoiceStatus.PAID)
UNPAID = (InvoiceStatus.SENT, InvoiceStatus.PARTIALLY_PAID)


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


def price(items: list[InvoiceItemCreate]) -> dict:
    """Round every line, then add up, so the lines always match the total."""
    subtotal = discount = tax = ZERO
    rows = []
    for item in items:
        amount = money(item.quantity * item.unit_price)
        if item.discount > amount:
            raise HTTPException(422, "A discount cannot be more than the line amount")
        line_tax = money((amount - item.discount) * item.tax_rate / 100)
        subtotal += amount
        discount += item.discount
        tax += line_tax
        rows.append(InvoiceItem(**item.model_dump(), line_total=amount - item.discount + line_tax))
    return {"items": rows, "subtotal": subtotal, "discount": discount, "tax": tax, "total": subtotal - discount + tax}


def next_number(db: Session, model, column, organization_id: int, prefix: str) -> str:
    count = db.scalar(select(func.count(model.id)).where(model.organization_id == organization_id)) + 1
    taken = select(model.id).where(model.organization_id == organization_id)
    while db.scalar(taken.where(column == f"{prefix}-{count:04d}")):
        count += 1
    return f"{prefix}-{count:04d}"


def paid_by_invoice(db: Session, invoice_ids: list[int]) -> dict[int, Decimal]:
    rows = db.execute(
        select(Payment.invoice_id, func.sum(Payment.amount))
        .where(Payment.invoice_id.in_(invoice_ids), Payment.status == PaymentStatus.COMPLETED)
        .group_by(Payment.invoice_id)
    )
    return {invoice_id: total for invoice_id, total in rows}


def outstanding(invoice: Invoice, paid: Decimal) -> Decimal:
    return invoice.total - paid if invoice.status in UNPAID else ZERO


def show(invoice: Invoice, paid: Decimal) -> InvoiceResponse:
    late = invoice.status in UNPAID and invoice.due_date < date.today()
    return InvoiceResponse(
        **{
            name: getattr(invoice, name)
            for name in InvoiceResponse.model_fields
            if name not in {"status", "paid", "outstanding", "items"}
        },
        status=InvoiceStatus.OVERDUE if late else invoice.status,
        paid=paid,
        outstanding=outstanding(invoice, paid),
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
    )


def show_one(db: Session, invoice: Invoice) -> InvoiceResponse:
    return show(invoice, paid_by_invoice(db, [invoice.id]).get(invoice.id, ZERO))


def list_invoices(db: Session, organization_id: int) -> list[InvoiceResponse]:
    invoices = db.scalars(
        select(Invoice)
        .options(selectinload(Invoice.items))
        .where(Invoice.organization_id == organization_id)
        .order_by(Invoice.invoice_date.desc(), Invoice.id.desc())
    ).all()
    paid = paid_by_invoice(db, [invoice.id for invoice in invoices])
    return [show(invoice, paid.get(invoice.id, ZERO)) for invoice in invoices]


def create(db: Session, request: InvoiceCreate, user_id: int) -> InvoiceResponse:
    customer = db.get(Customer, request.customer_id)
    if customer is None or customer.organization_id != request.organization_id:
        raise HTTPException(404, "Customer not found")
    invoice = Invoice(
        **request.model_dump(exclude={"items", "invoice_number"}),
        **price(request.items),
        invoice_number=request.invoice_number
        or next_number(db, Invoice, Invoice.invoice_number, request.organization_id, "INV"),
        status=InvoiceStatus.DRAFT,
        created_by=user_id,
    )
    if invoice.total <= 0:
        raise HTTPException(422, "The invoice total must be more than zero")
    db.add(invoice)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This invoice number is already used") from None
    return show_one(db, invoice)


def send(db: Session, invoice: Invoice, user_id: int) -> InvoiceResponse:
    """Issue a draft. This is the point where the sale reaches the ledger."""
    if invoice.status != InvoiceStatus.DRAFT:
        raise HTTPException(409, "Only a draft invoice can be issued")
    invoice.status = InvoiceStatus.SENT
    invoice.updated_by = user_id
    post(
        db,
        organization_id=invoice.organization_id,
        user_id=user_id,
        entry_date=invoice.invoice_date,
        source=f"invoice:{invoice.id}",
        reference=invoice.invoice_number,
        description=f"Invoice {invoice.invoice_number}",
        lines=[
            (ACCOUNTS_RECEIVABLE, invoice.total, ZERO),
            (SALES_REVENUE, ZERO, invoice.subtotal - invoice.discount),
            (GST_PAYABLE, ZERO, invoice.tax),
        ],
    )
    db.commit()
    return show_one(db, invoice)


def cancel(db: Session, invoice: Invoice, user_id: int) -> InvoiceResponse:
    if invoice.status == InvoiceStatus.CANCELLED:
        raise HTTPException(409, "This invoice is already cancelled")
    if paid_by_invoice(db, [invoice.id]):
        raise HTTPException(409, "Cancel its payments first")
    reverse_source(db, invoice.organization_id, f"invoice:{invoice.id}", user_id)
    invoice.status = InvoiceStatus.CANCELLED
    invoice.updated_by = user_id
    db.commit()
    return show_one(db, invoice)
