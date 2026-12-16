
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to TaskFlow API"
    }


def test_create_task():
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


def test_get_tasks():
    response = client.get("/tasks")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_single_task():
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


def test_update_task():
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


def test_delete_task():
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


def test_get_nonexistent_task():
    response = client.get("/tasks/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_nonexistent_task():
    response = client.delete("/tasks/999999")

    assert response.status_code == 404
