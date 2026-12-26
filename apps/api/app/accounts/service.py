from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts.constants import DEBIT_TYPES
from app.accounts.model import Account
from app.accounts.schema import AccountCreate, AccountResponse
from app.journal_entries.model import JournalEntryLine


def create(db: Session, request: AccountCreate) -> Account:
    account = Account(**request.model_dump())
    db.add(account)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This account code is already used") from None
    return account


def list_with_balances(db: Session, organization_id: int) -> list[AccountResponse]:
    net = func.coalesce(func.sum(JournalEntryLine.debit - JournalEntryLine.credit), 0)
    balance = case((Account.type.in_(DEBIT_TYPES), net), else_=-net)
    rows = db.execute(
        select(Account, balance)
        .outerjoin(JournalEntryLine, JournalEntryLine.account_id == Account.id)
        .where(Account.organization_id == organization_id)
        .group_by(Account.id)
        .order_by(Account.code)
    )
    result = []
    for account, value in rows:
        item = AccountResponse.model_validate(account)
        item.balance = Decimal(value)
        result.append(item)
    return result


def by_code(db: Session, organization_id: int, code: str) -> Account:
    account = db.scalar(select(Account).where(Account.organization_id == organization_id, Account.code == code))
    if account is None:
        raise HTTPException(409, f"Account {code} is missing from the chart of accounts")
    return account
