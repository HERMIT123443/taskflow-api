# TaskFlow API

A RESTful task management API built with Python and FastAPI.

## About the Project

TaskFlow API is a backend application that allows users to create, retrieve, update, and delete tasks.

The project was created to practice Python backend development, REST API design, and database integration.

## Technologies

- Python
- FastAPI
- Pydantic
- SQLite
- Uvicorn
- Git

## Features

- Create new tasks
- Retrieve all tasks
- Retrieve a task by ID
- Update existing tasks
- Delete tasks
- Validate incoming data using Pydantic
- Store task data in SQLite

## Project Structure

```text
taskflow-api/
├── main.py
├── database.py
├── requirements.txt
├── .gitignore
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
pip install -r requirements.txt
```

## Run the Application

```bash
uvicorn main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Get all tasks |
| GET | `/tasks/{task_id}` | Get a task by ID |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## Example Request

```json
{
  "title": "Learn Python",
  "description": "Build my first backend project"
}
```

## Learning Goals

This project demonstrates practical experience with:

- Python backend development
- REST API architecture
- FastAPI
- Pydantic validation
- SQLite database integration
- Git and GitHub

## Author

**HERMIT123443**

GitHub: https://github.com/HERMIT123443