from fastapi import HTTPException

from auth import (
    hash_password,
    verify_password,
    create_access_token
)
from repositories.users import (
    get_user_by_email,
    create_user
)


def register_user(email: str, password: str):
    existing_user = get_user_by_email(email.lower())

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    hashed_password = hash_password(password)

    user_id = create_user(
        email.lower(),
        hashed_password
    )

    return {
        "message": "User registered",
        "id": user_id
    }


def login_user(email: str, password: str):
    existing_user = get_user_by_email(email.lower())

    if (
        existing_user is None
        or not verify_password(
            password,
            existing_user["hashed_password"]
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(existing_user["id"])

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }