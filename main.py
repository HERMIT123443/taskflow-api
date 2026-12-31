from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from rate_limiter import limiter
from routers.auth import router as auth_router
from routers.admin import router as admin_router
from routers.tasks import router as tasks_router


app = FastAPI(
    title="TaskFlow API",
    description="Task management REST API",
    version="1.1.0"
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(tasks_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to TaskFlow API"
    }
