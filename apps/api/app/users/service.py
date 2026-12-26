from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.security import hash_password
from app.users.model import User
from app.users.schema import UserCreate


def create(db: Session, request: UserCreate) -> User:
    user = User(email=request.email, full_name=request.full_name, password_hash=hash_password(request.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This email already has an account") from None
    return user
