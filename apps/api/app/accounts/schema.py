from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AccountCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    organization_id: int
    code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=255)
    type: Literal["Asset", "Liability", "Equity", "Revenue", "Expense"]
    subtype: str | None = Field(default=None, max_length=100)


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    code: str
    name: str
    type: str
    subtype: str | None
    balance: Decimal = Decimal("0.00")
