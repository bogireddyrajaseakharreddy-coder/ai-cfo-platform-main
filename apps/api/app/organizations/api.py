from fastapi import APIRouter

from app.auth.access import Access, CurrentUser, Db
from app.organizations.model import Organization
from app.organizations.schema import OrganizationCreate, OrganizationResponse
from app.organizations.service import create, list_for_user

router = APIRouter(prefix="/organizations", tags=["Organisations"])


@router.post("", response_model=OrganizationResponse, status_code=201)
def create_organization(request: OrganizationCreate, db: Db, user: CurrentUser):
    return create(db, request.name, user.id)


@router.get("", response_model=list[OrganizationResponse])
def list_organizations(db: Db, user: CurrentUser):
    return list_for_user(db, user.id)


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(organization_id: int, access: Access):
    return access.db.get(Organization, access.organization(organization_id))
