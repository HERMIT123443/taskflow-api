from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import User


def get_user_by_email(db: Session, email: str):
    statement = select(User).where(User.email == email)
    return db.scalar(statement)


def get_user_by_id(db: Session, user_id: int):
    return db.get(User, user_id)


def create_user(
    db: Session,
    email: str,
    hashed_password: str
):
    user = User(
        email=email,
        hashed_password=hashed_password
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise

    return user.id


def list_users(db: Session):
    statement = select(User).order_by(User.id)
    return db.scalars(statement).all()


def update_user_role(db: Session, user_id: int, role: str):
    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    user.role = role
    db.commit()
    db.refresh(user)

    return user
