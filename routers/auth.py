from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from schemas.auth import UserRegister, UserLogin
from services.auth import register_user, login_user


router = APIRouter()


@router.post("/register", status_code=201)
def register(
    user: UserRegister,
    db: Session = Depends(get_db)
):
    return register_user(
        db,
        user.email,
        user.password
    )


@router.post("/login")
def login(
    user: UserLogin,
    db: Session = Depends(get_db)
):
    return login_user(
        db,
        user.email,
        user.password
    )
