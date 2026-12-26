from fastapi import APIRouter

from app.accounts.schema import AccountCreate, AccountResponse
from app.accounts.service import create, list_with_balances
from app.auth.access import Access

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.post("", response_model=AccountResponse, status_code=201)
def create_account(request: AccountCreate, access: Access):
    access.organization(request.organization_id, write=True)
    return create(access.db, request)


@router.get("", response_model=list[AccountResponse])
def list_accounts(organization_id: int, access: Access):
    access.organization(organization_id)
    return list_with_balances(access.db, organization_id)
