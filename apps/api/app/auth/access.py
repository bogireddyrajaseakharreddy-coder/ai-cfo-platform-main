"""Every data endpoint goes through Access.

It needs a valid login, and it returns 404 for any organisation or record that
the user is not a member of, so nobody can find out what exists elsewhere.
"""
from typing import Annotated, TypeVar

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.security import decode_access_token
from app.core.roles import CAN_WRITE
from app.db.session import get_db
from app.organization_members.model import OrganizationMember
from app.users.model import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
Db = Annotated[Session, Depends(get_db)]
Record = TypeVar("Record")


def get_current_user(db: Db, token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    try:
        email = decode_access_token(token).get("sub")
    except JWTError:
        email = None
    user = db.scalar(select(User).where(User.email == email)) if email else None
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Please sign in again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


class _Access:
    def __init__(self, db: Db, user: CurrentUser):
        self.db = db
        self.user = user

    def organization(
        self, organization_id: int, *, write: bool = False, missing: str = "Organisation not found"
    ) -> int:
        role = self.db.scalar(
            select(OrganizationMember.role).where(
                OrganizationMember.organization_id == organization_id,
                OrganizationMember.user_id == self.user.id,
            )
        )
        if role is None:
            raise HTTPException(404, missing)
        if write and role not in CAN_WRITE:
            raise HTTPException(403, "Your role can view this but not change it")
        return organization_id

    def record(
        self, model: type[Record], record_id: int, name: str, *, write: bool = False, lock: bool = False
    ) -> Record:
        row = self.db.get(model, record_id, with_for_update=lock)
        if row is None:
            raise HTTPException(404, f"{name} not found")
        self.organization(row.organization_id, write=write, missing=f"{name} not found")
        return row


Access = Annotated[_Access, Depends(_Access)]
