from fastapi import HTTPException

from repositories.tasks import (
    get_tasks_by_user,
    get_task_by_id,
    create_task,
    update_task,
    delete_task
)


def list_tasks(user_id: int):
    return get_tasks_by_user(user_id)


def retrieve_task(task_id: int, user_id: int):
    task = get_task_by_id(task_id, user_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return dict(task)


def add_task(title: str, description: str, user_id: int):
    task_id = create_task(title, description, user_id)

    return {
        "message": "Task created",
        "id": task_id
    }


def edit_task(
    task_id: int,
    title: str,
    description: str,
    completed: bool,
    user_id: int
):
    updated = update_task(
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


def remove_task(task_id: int, user_id: int):
    deleted = delete_task(task_id, user_id)

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted"
    }