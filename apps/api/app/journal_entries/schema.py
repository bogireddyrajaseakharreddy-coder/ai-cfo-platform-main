from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Money = Field(default=Decimal("0"), ge=0, max_digits=16, decimal_places=2)


class JournalLineCreate(BaseModel):
    account_id: int
    description: str | None = Field(default=None, max_length=255)
    debit: Decimal = Money
    credit: Decimal = Money

    @model_validator(mode="after")
    def one_side_only(self):
        if (self.debit > 0) == (self.credit > 0):
            raise ValueError("Each line needs either a debit or a credit")
        return self


class JournalEntryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    organization_id: int
    entry_date: date
    reference: str | None = Field(default=None, max_length=100)
    description: str = Field(min_length=1, max_length=255)
    lines: list[JournalLineCreate] = Field(min_length=2, max_length=100)

    @model_validator(mode="after")
    def balanced(self):
        if sum(line.debit for line in self.lines) != sum(line.credit for line in self.lines):
            raise ValueError("Debits and credits must be equal")
        return self


class JournalLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    description: str | None
    debit: Decimal
    credit: Decimal


class JournalEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    entry_date: date
    reference: str | None
    description: str
    status: str
    source: str
    lines: list[JournalLineResponse]
