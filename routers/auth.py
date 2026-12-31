from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from db import get_db
from rate_limiter import limiter
from schemas.auth import UserRegister, UserLogin
from services.auth import register_user, login_user


router = APIRouter()


@router.post("/register", status_code=201)
@limiter.limit("3/hour")
def register(
    request: Request,
    user: UserRegister,
    db: Session = Depends(get_db)
):
    return register_user(
        db,
        user.email,
        user.password
    )


@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    user: UserLogin,
    db: Session = Depends(get_db)
):
    return login_user(
        db,
        user.email,
        user.password
    )
