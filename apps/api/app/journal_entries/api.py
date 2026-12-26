from fastapi import APIRouter

from app.auth.access import Access
from app.journal_entries.model import JournalEntry
from app.journal_entries.schema import JournalEntryCreate, JournalEntryResponse
from app.journal_entries.service import create_manual, list_entries, reverse_manual

router = APIRouter(prefix="/journal-entries", tags=["Journal entries"])


@router.post("", response_model=JournalEntryResponse, status_code=201)
def create_journal_entry(request: JournalEntryCreate, access: Access):
    access.organization(request.organization_id, write=True)
    return create_manual(access.db, request, access.user.id)


@router.get("", response_model=list[JournalEntryResponse])
def list_journal_entries(organization_id: int, access: Access):
    access.organization(organization_id)
    return list_entries(access.db, organization_id)


@router.get("/{journal_entry_id}", response_model=JournalEntryResponse)
def get_journal_entry(journal_entry_id: int, access: Access):
    return access.record(JournalEntry, journal_entry_id, "Journal entry")


@router.post("/{journal_entry_id}/reverse", response_model=JournalEntryResponse, status_code=201)
def reverse_journal_entry(journal_entry_id: int, access: Access):
    entry = access.record(JournalEntry, journal_entry_id, "Journal entry", write=True)
    return reverse_manual(access.db, entry, access.user.id)
