from fastapi import HTTPException
from sqlalchemy.orm import Session

from repositories.tasks import (
    get_tasks_by_user,
    get_task_by_id,
    create_task,
    update_task,
    delete_task
)


def list_tasks(db: Session, user_id: int):
    return get_tasks_by_user(db, user_id)


def retrieve_task(db: Session, task_id: int, user_id: int):
    task = get_task_by_id(db, task_id, user_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "user_id": task.user_id
    }


def add_task(
    db: Session,
    title: str,
    description: str,
    user_id: int
):
    task_id = create_task(db, title, description, user_id)

    return {
        "message": "Task created",
        "id": task_id
    }


def edit_task(
    db: Session,
    task_id: int,
    title: str,
    description: str,
    completed: bool,
    user_id: int
):
    updated = update_task(
        db,
        task_id,
        title,
        description,
        completed,
        user_id
    )

    if updated == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task updated"
    }


def remove_task(db: Session, task_id: int, user_id: int):
    deleted = delete_task(db, task_id, user_id)

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted"
    }
