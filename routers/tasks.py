from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from models import User

from db import get_db
from dependencies import get_current_user
from schemas.tasks import TaskCreate, TaskUpdate
from services.tasks import (
    list_tasks,
    retrieve_task,
    add_task,
    edit_task,
    remove_task
)


router = APIRouter()


@router.post("/tasks")
def create_task(
    task: TaskCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_task(
        db,
        task.title,
        task.description,
        user.id
    )


@router.get("/tasks")
def get_tasks(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return list_tasks(db, user.id)


@router.get("/tasks/{task_id}")
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return retrieve_task(db, task_id, user.id)


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task: TaskUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return edit_task(
        db,
        task_id,
        task.title,
        task.description,
        task.completed,
        user.id
    )


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return remove_task(db, task_id, user.id)
