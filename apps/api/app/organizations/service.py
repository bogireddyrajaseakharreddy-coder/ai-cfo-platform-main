import re
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.accounts.default_accounts import DEFAULT_ACCOUNTS
from app.accounts.model import Account
from app.core.roles import OWNER
from app.organization_members.model import OrganizationMember
from app.organizations.model import Organization


def create(db: Session, name: str, user_id: int) -> Organization:
    """Create the organisation, its owner and its default accounts together."""
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "organisation"
    organization = Organization(name=name, slug=f"{base}-{secrets.token_hex(4)}")
    db.add(organization)
    db.flush()
    db.add(OrganizationMember(organization_id=organization.id, user_id=user_id, role=OWNER))
    db.add_all(Account(organization_id=organization.id, **item) for item in DEFAULT_ACCOUNTS)
    db.commit()
    return organization


def list_for_user(db: Session, user_id: int) -> list[Organization]:
    return list(
        db.scalars(
            select(Organization)
            .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
            .where(OrganizationMember.user_id == user_id)
            .order_by(Organization.name, Organization.id)
        )
    )
