
from fastapi import (
    FastAPI,
    HTTPException,
    Depends
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from pydantic import BaseModel, Field, EmailStr

from database import get_connection, init_database
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.1.0"
)

security = HTTPBearer()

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

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    user_id = decode_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user["id"]

    finally:
        connection.close()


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
def create_task(
    task: TaskCreate,
    user_id: int = Depends(get_current_user)
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tasks (
                title,
                description,
                user_id
            )
            VALUES (?, ?, ?)
            """,
            (
                task.title,
                task.description,
                user_id
            )
        )

        connection.commit()

        return {
            "message": "Task created",
            "id": cursor.lastrowid
        }

    finally:
        connection.close()


@app.get("/tasks")
def get_tasks(
    user_id: int = Depends(get_current_user)
):
    connection = get_connection()

    try:
        tasks = connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()

        return [dict(task) for task in tasks]

    finally:
        connection.close()


@app.get("/tasks/{task_id}")
def get_task(
    task_id: int,
    user_id: int = Depends(get_current_user)
):
    connection = get_connection()

    try:
        task = connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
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
def update_task(
    task_id: int,
    task: TaskUpdate,
    user_id: int = Depends(get_current_user)
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET title = ?,
                description = ?,
                completed = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                task.title,
                task.description,
                task.completed,
                task_id,
                user_id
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
def delete_task(
    task_id: int,
    user_id: int = Depends(get_current_user)
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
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
