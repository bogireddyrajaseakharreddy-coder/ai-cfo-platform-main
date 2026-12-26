from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import PaymentMethod, PaymentStatus


class PaymentCreate(BaseModel):
    """The organisation and customer come from the invoice."""

    model_config = ConfigDict(str_strip_whitespace=True)

    invoice_id: int
    payment_date: date
    amount: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    payment_method: PaymentMethod
    reference: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=500)


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    customer_id: int
    invoice_id: int | None
    payment_number: str
    payment_date: date
    amount: Decimal
    payment_method: PaymentMethod
    reference: str | None
    notes: str | None
    status: PaymentStatus
