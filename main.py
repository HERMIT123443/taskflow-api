from fastapi import FastAPI

from database import init_database
from routers.auth import router as auth_router
from routers.tasks import router as tasks_router


app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.1.0"
)


init_database()

app.include_router(auth_router)
app.include_router(tasks_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to TaskFlow API"
    }