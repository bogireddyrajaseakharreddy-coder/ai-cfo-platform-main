from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import PaymentMethod, PaymentStatus
from app.models.base import Base
from app.models.mixins import (
    AuditMixin,
    OrganizationMixin,
    TimestampMixin,
)


class Payment(
    Base,
    TimestampMixin,
    AuditMixin,
    OrganizationMixin,
):
    __tablename__ = "payments"
    __table_args__ = (UniqueConstraint("organization_id", "payment_number", name="uq_payment_number_per_org"),)

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"),
        index=True,
        nullable=False,
    )

    invoice_id: Mapped[int | None] = mapped_column(
        ForeignKey("invoices.id"),
        index=True,
        nullable=True,
    )

    payment_number: Mapped[str] = mapped_column(
        String(50),
        index=True,
        nullable=False,
    )

    payment_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        nullable=False,
    )

    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod),
        nullable=False,
    )

    reference: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus),
        default=PaymentStatus.COMPLETED,
        nullable=False,
    )