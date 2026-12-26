from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Numeric, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.mixins import (
    AuditMixin,
    OrganizationMixin,
    TimestampMixin,
)


class JournalEntry(Base, AuditMixin, OrganizationMixin, TimestampMixin):
    __tablename__ = "journal_entries"
    __table_args__ = (
        Index(
            "uq_journal_source_per_org",
            "organization_id",
            "source",
            unique=True,
            postgresql_where=text("source <> 'manual'"),
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

 

    entry_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    reference: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="posted",
        nullable=False,
    )


    # What created this entry, such as "manual", "invoice:4" or "reversal:9".
    # It is unique in an organisation except for manual entries, so nothing
    # can be posted or reversed twice.
    source: Mapped[str] = mapped_column(String(50), default="manual", server_default="manual", nullable=False)

    lines: Mapped[list[JournalEntryLine]] = relationship(
        back_populates="journal_entry",
        cascade="all, delete-orphan",
    )


class JournalEntryLine(Base):
    __tablename__ = "journal_entry_lines"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    journal_entry_id: Mapped[int] = mapped_column(
        ForeignKey("journal_entries.id"),
        nullable=False,
    )

    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id"),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    debit: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    credit: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0.00"),
        nullable=False,
    )

    journal_entry: Mapped[JournalEntry] = relationship(
        back_populates="lines",
    )
