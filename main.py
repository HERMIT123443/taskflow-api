from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from database import get_connection, init_database

app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.0.0"
)

init_database()


class TaskCreate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=100
    )

    description: str = Field(
        default="",
        max_length=500
    )


class TaskUpdate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=100
    )

    description: str = Field(
        default="",
        max_length=500
    )

    completed: bool = False


@app.get("/")
def home():
    return {"message": "Welcome to TaskFlow API"}


@app.post("/tasks")
def create_task(task: TaskCreate):
    connection = get_connection()

    cursor = connection.execute(
        "INSERT INTO tasks (title, description) VALUES (?, ?)",
        (task.title, task.description)
    )

    connection.commit()
    task_id = cursor.lastrowid
    connection.close()

    return {"message": "Task created", "id": task_id}


@app.get("/tasks")
def get_tasks():
    connection = get_connection()

    tasks = connection.execute(
        "SELECT * FROM tasks"
    ).fetchall()

    connection.close()

    return [dict(task) for task in tasks]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    connection = get_connection()

    task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    connection.close()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return dict(task)


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, completed = ?
        WHERE id = ?
        """,
        (
            task.title,
            task.description,
            task.completed,
            task_id
        )
    )

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    if updated == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task updated"}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    deleted = cursor.rowcount
    connection.close()

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted"}
