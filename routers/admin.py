from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import get_db
from dependencies import require_admin
from models import User
from repositories.users import (
    get_user_by_id,
    list_users,
    update_user_role
)
from schemas.users import UserResponse, UserRoleUpdate


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.get("/users", response_model=list[UserResponse])
def get_all_users(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return list_users(db)


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


@router.patch("/users/{user_id}/role", response_model=UserResponse)
def change_user_role(
    user_id: int,
    role_data: UserRoleUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.role == "admin" and role_data.role == "user":
        admin_count = db.scalar(
            select(func.count(User.id)).where(User.role == "admin")
        )

        if admin_count <= 1:
            raise HTTPException(
                status_code=409,
                detail="Cannot demote the last admin"
            )

    return update_user_role(db, user_id, role_data.role)
