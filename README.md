# TaskFlow API

A RESTful task management API built with Python, FastAPI, and SQLite, featuring JWT authentication and user-specific task management.

## About the Project

TaskFlow API is a backend application that allows users to register, authenticate, and manage their personal tasks through a RESTful API.

The project demonstrates backend development concepts, including authentication, database integration, data validation, automated testing, and containerization.

## Technologies

- **Python 3.14**
- **FastAPI** — REST API framework
- **Pydantic** — data validation
- **SQLite** — database
- **JWT** — authentication
- **Argon2** — password hashing
- **Uvicorn** — ASGI server
- **Pytest** — automated testing
- **Docker** — containerization
- **Docker Compose** — container orchestration
- **Git & GitHub**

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

### Infrastructure
- Docker containerization
- Docker Compose configuration
- Persistent SQLite database storage
- Environment-based configuration
- Non-root application container

## Project Structure

```text
taskflow-api/
├── main.py
├── auth.py
├── database.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── .gitignore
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

The application requires a secret key for JWT authentication.

Create a `.env` file and configure:

```env
TASKFLOW_SECRET_KEY=your_secret_key
```

Generate a secure key using Python:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit your actual `.env` file or secret keys to GitHub.

## Running Locally

Start the application:

```bash
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running with Docker

Make sure Docker and Docker Compose are installed.

Create your environment file:

```bash
cp .env.example .env
```

Replace the placeholder with a secure secret key.

Build and start the application:

```bash
docker compose up -d --build
```

Check container status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f api
```

Stop the application:

```bash
docker compose down
```

The SQLite database is stored in a persistent Docker volume, so it remains available when the container is recreated.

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
python -m pytest -v
```

## Learning Goals

This project demonstrates practical experience with:

- Python backend development
- REST API design
- Authentication and authorization
- JWT token handling
- Password hashing
- Relational database integration
- User data isolation
- Automated testing
- Docker and containerization
- Environment-based configuration

## Author

**HERMIT123443**

GitHub: https://github.com/HERMIT123443