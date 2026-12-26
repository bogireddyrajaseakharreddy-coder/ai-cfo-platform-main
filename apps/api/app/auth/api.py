from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.auth.access import Db
from app.auth.schema import TokenResponse
from app.auth.service import login

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login_user(db: Db, form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    token = login(db, form.username, form.password)
    if token is None:
        raise HTTPException(401, "Invalid email or password")
    return {"access_token": token, "token_type": "bearer"}
