from fastapi.testclient import TestClient
import pytest


@pytest.fixture
def client(setup_test_database):
    from main import app
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    client.post(
        "/register",
        json={
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to TaskFlow API"
    }


def test_tasks_require_auth(client):
    assert client.get("/tasks").status_code == 401

    response = client.post(
        "/tasks",
        json={
            "title": "Learn Python",
            "description": "Test authentication"
        }
    )

    assert response.status_code == 401


def test_create_task(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Learn Python",
            "description": "Write API tests"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task created"
    assert "id" in response.json()


def test_get_tasks(client, auth_headers):
    response = client.get(
        "/tasks",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_single_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Test single task",
            "description": "Testing GET by ID"
        }
    )

    task_id = create_response.json()["id"]

    response = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Test single task"


def test_update_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Old title",
            "description": "Old description"
        }
    )

    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        headers=auth_headers,
        json={
            "title": "New title",
            "description": "New description",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task updated"

    updated_task = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers
    )

    assert updated_task.json()["title"] == "New title"
    assert updated_task.json()["completed"] == 1


def test_delete_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Task to delete",
            "description": "Delete test"
        }
    )

    task_id = create_response.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted"

    check_response = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers
    )

    assert check_response.status_code == 404


def test_get_nonexistent_task(client, auth_headers):
    response = client.get(
        "/tasks/999999",
        headers=auth_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_nonexistent_task(client, auth_headers):
    response = client.delete(
        "/tasks/999999",
        headers=auth_headers
    )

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


def test_user_cannot_access_another_users_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Private task",
            "description": "Only owner can access"
        }
    )

    task_id = create_response.json()["id"]

    client.post(
        "/register",
        json={
            "email": "another@example.com",
            "password": "AnotherPassword123"
        }
    )

    login_response = client.post(
        "/login",
        json={
            "email": "another@example.com",
            "password": "AnotherPassword123"
        }
    )

    another_token = login_response.json()["access_token"]

    another_headers = {
        "Authorization": f"Bearer {another_token}"
    }

    response = client.get(
        f"/tasks/{task_id}",
        headers=another_headers
    )

    assert response.status_code == 404


def test_user_cannot_update_another_users_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Private task",
            "description": "Original description"
        }
    )

    task_id = create_response.json()["id"]

    client.post(
        "/register",
        json={
            "email": "second@example.com",
            "password": "AnotherPassword123"
        }
    )

    login_response = client.post(
        "/login",
        json={
            "email": "second@example.com",
            "password": "AnotherPassword123"
        }
    )

    another_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    response = client.put(
        f"/tasks/{task_id}",
        headers=another_headers,
        json={
            "title": "Hacked title",
            "description": "Changed description",
            "completed": True
        }
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_task(client, auth_headers):
    create_response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Private task",
            "description": "Cannot delete"
        }
    )

    task_id = create_response.json()["id"]

    client.post(
        "/register",
        json={
            "email": "third@example.com",
            "password": "AnotherPassword123"
        }
    )

    login_response = client.post(
        "/login",
        json={
            "email": "third@example.com",
            "password": "AnotherPassword123"
        }
    )

    another_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    response = client.delete(
        f"/tasks/{task_id}",
        headers=another_headers
    )

    assert response.status_code == 404