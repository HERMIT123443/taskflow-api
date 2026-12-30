# TaskFlow API

A RESTful task management API built with Python, FastAPI, PostgreSQL, and SQLAlchemy. It provides JWT authentication and user-specific task management.

## About the Project

TaskFlow API allows users to register, authenticate, and manage their personal tasks through a RESTful API.

The project demonstrates backend development practices, including layered architecture, authentication, relational database integration, schema migrations, automated testing, and containerization.

## Technologies

- **Python 3.14**
- **FastAPI** — REST API framework
- **Pydantic** — data validation
- **PostgreSQL** — relational database
- **SQLAlchemy 2.0** — ORM and database access
- **Alembic** — database schema migrations
- **JWT** — authentication
- **Argon2** — password hashing
- **Uvicorn** — ASGI server
- **Pytest** — automated testing
- **Ruff** — linting
- **Docker & Docker Compose** — containerization
- **Git & GitHub Actions** — version control and CI

## Features

### Authentication and Security

- User registration
- User login
- JWT-based authentication
- Secure password hashing with Argon2
- Protected API endpoints
- User-specific task access

### Task Management

- Create tasks
- Retrieve all user tasks
- Retrieve a task by ID
- Update existing tasks
- Delete tasks
- Validate incoming data using Pydantic

### Database

- PostgreSQL database
- SQLAlchemy ORM
- Alembic schema migrations
- Foreign key constraints
- Persistent PostgreSQL storage through Docker volumes

### Infrastructure

- Docker containerization
- Docker Compose orchestration
- Separate database, migration, and API services
- Environment-based configuration
- Non-root application container

## Project Structure

```text
taskflow-api/
├── dependencies.py
├── db.py
├── main.py
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── models/
│   ├── __init__.py
│   ├── base.py
│   ├── user.py
│   └── task.py
├── repositories/
│   ├── users.py
│   └── tasks.py
├── routers/
│   ├── auth.py
│   └── tasks.py
├── services/
│   ├── auth.py
│   └── tasks.py
├── schemas/
├── migrations/
│   ├── env.py
│   └── versions/
├── tests/
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/HERMIT123443/taskflow-api.git
cd taskflow-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Configure the following variables:

| Variable | Description |
|---|---|
| `TASKFLOW_SECRET_KEY` | Secret key used for JWT signing |
| `POSTGRES_DB` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_HOST` | PostgreSQL host |
| `POSTGRES_PORT` | PostgreSQL port |

Use strong, unique secrets for your environment. Never commit `.env` or real credentials to GitHub.

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Running with Docker Compose

Make sure Docker and Docker Compose are installed.

Build and start all services:

```bash
docker compose up -d --build
```

Docker Compose starts PostgreSQL, waits for its health check, applies Alembic migrations, and then starts the API.

Check container status:

```bash
docker compose ps -a
```

View API logs:

```bash
docker compose logs -f api
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Stop the application:

```bash
docker compose down
```

PostgreSQL data is stored in a persistent Docker volume. Stopping containers does not remove this volume.

**Warning:** `docker compose down -v` removes the persistent database volume and its data.

## Database Migrations

Apply all pending migrations:

```bash
docker compose run --rm migrate alembic upgrade head
```

Check the current migration revision:

```bash
docker compose run --rm migrate alembic current
```

Create a new migration after changing SQLAlchemy models:

```bash
docker compose run --build --rm api alembic revision --autogenerate -m "describe your changes"
```

Review generated migration files before applying them.

## Running Locally

A PostgreSQL server must be running and the environment variables must be configured.

Apply migrations:

```bash
alembic upgrade head
```

Start the development server:

```bash
python -m uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| POST | `/register` | Register a new user |
| POST | `/login` | Authenticate a user |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Retrieve user tasks |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

Task endpoints require JWT authentication.

## Authentication

The API uses Bearer tokens.

After successful login, use the returned access token to authorize requests through Swagger UI.

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Users can only access and manage their own tasks.

## Running Tests

Run the automated test suite:

```bash
TASKFLOW_SECRET_KEY=test-secret-key-for-tests python -m pytest -v
```

Run linting:

```bash
ruff check .
```

The automated test suite currently uses SQLite for isolated tests. PostgreSQL runtime behavior has also been verified separately.

## Continuous Integration

GitHub Actions runs automated quality checks, including:

- Ruff linting
- Pytest
- Docker image build

## Learning Goals

This project demonstrates practical experience with:

- Python backend development
- REST API design
- Layered architecture
- Authentication and authorization
- JWT token handling
- Password hashing
- PostgreSQL and SQLAlchemy
- Database schema migrations
- User data isolation
- Automated testing
- Docker and containerization
- Continuous integration

## Author

**HERMIT123443**

GitHub: https://github.com/HERMIT123443