from fastapi import APIRouter, Depends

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
    user_id: int = Depends(get_current_user)
):
    return add_task(
        task.title,
        task.description,
        user_id
    )


@router.get("/tasks")
def get_tasks(user_id: int = Depends(get_current_user)):
    return list_tasks(user_id)


@router.get("/tasks/{task_id}")
def get_task(
    task_id: int,
    user_id: int = Depends(get_current_user)
):
    return retrieve_task(task_id, user_id)


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task: TaskUpdate,
    user_id: int = Depends(get_current_user)
):
    return edit_task(
        task_id,
        task.title,
        task.description,
        task.completed,
        user_id
    )


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    user_id: int = Depends(get_current_user)
):
    return remove_task(task_id, user_id)
