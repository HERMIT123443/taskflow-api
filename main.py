from fastapi import FastAPI

from routers.auth import router as auth_router
from routers.tasks import router as tasks_router


app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.1.0"
)


app.include_router(auth_router)
app.include_router(tasks_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to TaskFlow API"
    }
