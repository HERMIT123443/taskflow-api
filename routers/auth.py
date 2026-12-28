from fastapi import APIRouter

from schemas.auth import UserRegister, UserLogin
from services.auth import register_user, login_user


router = APIRouter()


@router.post("/register", status_code=201)
def register(user: UserRegister):
    return register_user(
        user.email,
        user.password
    )


@router.post("/login")
def login(user: UserLogin):
    return login_user(
        user.email,
        user.password
    )