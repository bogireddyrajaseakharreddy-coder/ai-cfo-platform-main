from fastapi import APIRouter

from app.auth.access import CurrentUser, Db
from app.users.schema import UserCreate, UserResponse
from app.users.service import create

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=201)
def sign_up(request: UserCreate, db: Db):
    return create(db, request)


@router.get("/me", response_model=UserResponse)
def get_me(user: CurrentUser):
    return user
