from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.enums import InvoiceStatus


class InvoiceItemCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    product_name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    quantity: Decimal = Field(default=Decimal("1"), gt=0, max_digits=9, decimal_places=2)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    discount: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100, decimal_places=2)


class InvoiceCreate(BaseModel):
    """Totals are worked out by the API, never taken from the request."""

    model_config = ConfigDict(str_strip_whitespace=True)

    organization_id: int
    customer_id: int
    invoice_number: str | None = Field(default=None, min_length=1, max_length=50)
    invoice_date: date
    due_date: date
    notes: str | None = Field(default=None, max_length=500)
    items: list[InvoiceItemCreate] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def due_after_issue(self):
        if self.due_date < self.invoice_date:
            raise ValueError("The due date cannot be before the invoice date")
        return self


class InvoiceItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    description: str | None
    quantity: Decimal
    unit_price: Decimal
    discount: Decimal
    tax_rate: Decimal
    line_total: Decimal


class InvoiceResponse(BaseModel):
    id: int
    organization_id: int
    customer_id: int
    invoice_number: str
    invoice_date: date
    due_date: date
    status: InvoiceStatus
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal
    paid: Decimal
    outstanding: Decimal
    notes: str | None
    items: list[InvoiceItemResponse]
