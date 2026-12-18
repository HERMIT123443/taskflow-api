
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, EmailStr

from database import get_connection, init_database
from auth import (
    hash_password,
    verify_password,
    create_access_token
)

app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.0.0"
)

init_database()


# =========================
# PYDANTIC MODELS
# =========================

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


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# =========================
# AUTHENTICATION
# =========================

@app.post("/register", status_code=201)
def register_user(user: UserRegister):
    connection = get_connection()

    try:
        existing_user = connection.execute(
            "SELECT id FROM users WHERE email = ?",
            (user.email.lower(),)
        ).fetchone()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        hashed_password = hash_password(user.password)

        cursor = connection.execute(
            """
            INSERT INTO users (email, hashed_password)
            VALUES (?, ?)
            """,
            (user.email.lower(), hashed_password)
        )

        connection.commit()

        return {
            "message": "User registered",
            "id": cursor.lastrowid
        }

    finally:
        connection.close()


@app.post("/login")
def login_user(user: UserLogin):
    connection = get_connection()

    try:
        existing_user = connection.execute(
            """
            SELECT id, hashed_password
            FROM users
            WHERE email = ?
            """,
            (user.email.lower(),)
        ).fetchone()

        if (
            existing_user is None
            or not verify_password(
                user.password,
                existing_user["hashed_password"]
            )
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        access_token = create_access_token(
            existing_user["id"]
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    finally:
        connection.close()


# =========================
# HOME
# =========================

@app.get("/")
def home():
    return {
        "message": "Welcome to TaskFlow API"
    }


# =========================
# TASKS CRUD
# =========================

@app.post("/tasks")
def create_task(task: TaskCreate):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description)
            VALUES (?, ?)
            """,
            (task.title, task.description)
        )

        connection.commit()

        return {
            "message": "Task created",
            "id": cursor.lastrowid
        }

    finally:
        connection.close()


@app.get("/tasks")
def get_tasks():
    connection = get_connection()

    try:
        tasks = connection.execute(
            "SELECT * FROM tasks"
        ).fetchall()

        return [dict(task) for task in tasks]

    finally:
        connection.close()


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    connection = get_connection()

    try:
        task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return dict(task)

    finally:
        connection.close()


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    connection = get_connection()

    try:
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

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return {
            "message": "Task updated"
        }

    finally:
        connection.close()


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return {
            "message": "Task deleted"
        }

    finally:
        connection.close()
