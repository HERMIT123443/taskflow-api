from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Task


def get_tasks_by_user(db: Session, user_id: int):
    statement = select(Task).where(Task.user_id == user_id)
    tasks = db.scalars(statement).all()

    return [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "user_id": task.user_id
        }
        for task in tasks
    ]


def get_task_by_id(db: Session, task_id: int, user_id: int):
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == user_id
    )
    return db.scalar(statement)


def create_task(
    db: Session,
    title: str,
    description: str,
    user_id: int
):
    task = Task(
        title=title,
        description=description,
        user_id=user_id
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task.id


def update_task(
    db: Session,
    task_id: int,
    title: str,
    description: str,
    completed: bool,
    user_id: int
):
    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
    )

    if task is None:
        return 0

    task.title = title
    task.description = description
    task.completed = completed

    db.commit()

    return 1


def delete_task(db: Session, task_id: int, user_id: int):
    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
    )

    if task is None:
        return 0

    db.delete(task)
    db.commit()

    return 1
