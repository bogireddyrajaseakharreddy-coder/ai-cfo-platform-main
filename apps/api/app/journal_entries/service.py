"""The ledger. Entries are never edited or deleted: a mistake is reversed."""
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.accounts.model import Account
from app.accounts.service import by_code
from app.journal_entries.model import JournalEntry, JournalEntryLine
from app.journal_entries.schema import JournalEntryCreate


def create_manual(db: Session, request: JournalEntryCreate, user_id: int) -> JournalEntry:
    wanted = {line.account_id for line in request.lines}
    found = set(
        db.scalars(
            select(Account.id).where(
                Account.organization_id == request.organization_id, Account.id.in_(wanted), Account.is_active
            )
        )
    )
    if wanted != found:
        raise HTTPException(404, "Account not found")
    entry = JournalEntry(
        **request.model_dump(exclude={"lines"}),
        created_by=user_id,
        lines=[JournalEntryLine(**line.model_dump()) for line in request.lines],
    )
    db.add(entry)
    db.commit()
    return entry


def post(
    db: Session,
    *,
    organization_id: int,
    user_id: int,
    entry_date: date,
    source: str,
    reference: str,
    description: str,
    lines: list[tuple[str, Decimal, Decimal]],
) -> None:
    """Add an entry for an invoice or payment. Lines are (account code, debit, credit).

    The caller commits, so the entry and the invoice or payment save together.
    """
    lines = [line for line in lines if line[1] or line[2]]
    if sum(line[1] for line in lines) != sum(line[2] for line in lines):
        raise RuntimeError(f"Unbalanced entry for {source}")
    db.add(
        JournalEntry(
            organization_id=organization_id,
            entry_date=entry_date,
            source=source,
            reference=reference,
            description=description,
            created_by=user_id,
            lines=[
                JournalEntryLine(account_id=by_code(db, organization_id, code).id, debit=debit, credit=credit)
                for code, debit, credit in lines
            ],
        )
    )


def add_reversal(db: Session, entry: JournalEntry, user_id: int) -> JournalEntry:
    reversal = JournalEntry(
        organization_id=entry.organization_id,
        entry_date=max(date.today(), entry.entry_date),
        source=f"reversal:{entry.id}",
        reference=entry.reference,
        description=f"Reversal of entry {entry.id}",
        created_by=user_id,
        lines=[
            JournalEntryLine(
                account_id=line.account_id, description=line.description, debit=line.credit, credit=line.debit
            )
            for line in entry.lines
        ],
    )
    db.add(reversal)
    return reversal


def reverse_source(db: Session, organization_id: int, source: str, user_id: int) -> None:
    entry = db.scalar(
        select(JournalEntry).where(JournalEntry.organization_id == organization_id, JournalEntry.source == source)
    )
    if entry is not None:
        add_reversal(db, entry, user_id)


def reverse_manual(db: Session, entry: JournalEntry, user_id: int) -> JournalEntry:
    if entry.source != "manual":
        raise HTTPException(409, "Cancel the invoice or payment instead")
    reversal = add_reversal(db, entry, user_id)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This entry is already reversed") from None
    return reversal


def list_entries(db: Session, organization_id: int) -> list[JournalEntry]:
    return list(
        db.scalars(
            select(JournalEntry)
            .options(selectinload(JournalEntry.lines))
            .where(JournalEntry.organization_id == organization_id)
            .order_by(JournalEntry.entry_date.desc(), JournalEntry.id.desc())
        )
    )
