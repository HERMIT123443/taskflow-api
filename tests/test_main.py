
from fastapi.testclient import TestClient
import pytest


@pytest.fixture
def client(setup_test_database):
    from main import app
    return TestClient(app)


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to TaskFlow API"
    }


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn Python",
            "description": "Write API tests"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task created"
    assert "id" in response.json()


def test_get_tasks(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_single_task(client):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test single task",
            "description": "Testing GET by ID"
        }
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Test single task"


def test_update_task(client):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Old title",
            "description": "Old description"
        }
    )

    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "New title",
            "description": "New description",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task updated"

    updated_task = client.get(f"/tasks/{task_id}")

    assert updated_task.json()["title"] == "New title"
    assert updated_task.json()["completed"] == 1


def test_delete_task(client):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Task to delete",
            "description": "Delete test"
        }
    )

    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted"

    check_response = client.get(f"/tasks/{task_id}")

    assert check_response.status_code == 404


def test_get_nonexistent_task(client):
    response = client.get("/tasks/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_nonexistent_task(client):
    response = client.delete("/tasks/999999")

    assert response.status_code == 404


def test_register_user(client):
    response = client.post(
        "/register",
        json={
            "email": "user@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["message"] == "User registered"


def test_register_duplicate_email(client):
    client.post(
        "/register",
        json={
            "email": "duplicate@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/register",
        json={
            "email": "duplicate@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 409


def test_login_user(client):
    client.post(
        "/register",
        json={
            "email": "login@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "login@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/register",
        json={
            "email": "wrong@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "wrong@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
