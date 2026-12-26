from datetime import date
from decimal import Decimal

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.accounts.constants import BANK, CASH
from app.accounts.service import list_with_balances
from app.core.enums import PaymentStatus
from app.customers.model import Customer
from app.invoices.service import ISSUED, ZERO, list_invoices
from app.payments.model import Payment
from app.vendors.model import Vendor


class DashboardSummary(BaseModel):
    customers: int
    vendors: int
    invoices: int
    payments: int
    sales: Decimal  # issued invoices, before tax
    payments_received: Decimal
    outstanding: Decimal
    overdue: Decimal
    cash_and_bank: Decimal


def summary(db: Session, organization_id: int) -> DashboardSummary:
    def count(model) -> int:
        return db.scalar(select(func.count(model.id)).where(model.organization_id == organization_id))

    received, payments = db.execute(
        select(func.coalesce(func.sum(Payment.amount), 0), func.count(Payment.id)).where(
            Payment.organization_id == organization_id, Payment.status == PaymentStatus.COMPLETED
        )
    ).one()
    invoices = list_invoices(db, organization_id)
    today = date.today()
    return DashboardSummary(
        customers=count(Customer),
        vendors=count(Vendor),
        invoices=len(invoices),
        payments=payments,
        sales=sum((i.subtotal - i.discount for i in invoices if i.status in (*ISSUED, "overdue")), ZERO),
        payments_received=received,
        outstanding=sum((i.outstanding for i in invoices), ZERO),
        overdue=sum((i.outstanding for i in invoices if i.due_date < today), ZERO),
        cash_and_bank=sum(
            (a.balance for a in list_with_balances(db, organization_id) if a.code in (CASH, BANK)), ZERO
        ),
    )
