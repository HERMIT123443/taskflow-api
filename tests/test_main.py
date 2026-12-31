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

def test_register_invalid_email(client):
    response = client.post(
        "/register",
        json={
            "email": "not-an-email",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/register",
        json={
            "email": "short@example.com",
            "password": "1234567"
        }
    )

    assert response.status_code == 422


def test_create_task_short_title(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "ab",
            "description": "Test description"
        }
    )

    assert response.status_code == 422


def test_user_cannot_see_another_users_tasks(client):
    first_user = client.post(
        "/register",
        json={
            "email": "first_list@example.com",
            "password": "StrongPassword123"
        }
    )
    assert first_user.status_code == 201

    first_login = client.post(
        "/login",
        json={
            "email": "first_list@example.com",
            "password": "StrongPassword123"
        }
    )
    first_headers = {
        "Authorization": f"Bearer {first_login.json()['access_token']}"
    }

    client.post(
        "/tasks",
        headers=first_headers,
        json={"title": "Private first user task"}
    )

    second_user = client.post(
        "/register",
        json={
            "email": "second_list@example.com",
            "password": "StrongPassword123"
        }
    )
    assert second_user.status_code == 201

    second_login = client.post(
        "/login",
        json={
            "email": "second_list@example.com",
            "password": "StrongPassword123"
        }
    )
    second_headers = {
        "Authorization": f"Bearer {second_login.json()['access_token']}"
    }

    response = client.get("/tasks", headers=second_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_tasks_reject_invalid_token(client):
    headers = {
        "Authorization": "Bearer invalid.fake.token"
    }

    response = client.get("/tasks", headers=headers)

    assert response.status_code == 401


def test_tasks_reject_expired_token(client):
    from datetime import datetime, timedelta, timezone

    from jose import jwt
    from auth import SECRET_KEY, ALGORITHM

    expired_payload = {
        "sub": "999",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
    }

    expired_token = jwt.encode(
        expired_payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    headers = {
        "Authorization": f"Bearer {expired_token}"
    }

    response = client.get("/tasks", headers=headers)

    assert response.status_code == 401


def test_register_long_password(client):
    response = client.post(
        "/register",
        json={
            "email": "longpassword@example.com",
            "password": "A" * 129
        }
    )

    assert response.status_code == 422


def test_create_task_long_title(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "A" * 101,
            "description": "Valid description"
        }
    )

    assert response.status_code == 422


def test_create_task_long_description(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Valid title",
            "description": "A" * 501
        }
    )

    assert response.status_code == 422



def test_register_handles_database_integrity_error(client, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    import services.auth

    def raise_integrity_error(*args, **kwargs):
        raise IntegrityError(
            "INSERT",
            {},
            Exception("UNIQUE constraint failed")
        )

    monkeypatch.setattr(
        services.auth,
        "create_user",
        raise_integrity_error
    )

    response = client.post(
        "/register",
        json={
            "email": "race@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_create_user_rolls_back_on_integrity_error():
    from unittest.mock import MagicMock

    from sqlalchemy.exc import IntegrityError

    from repositories.users import create_user

    db = MagicMock()
    db.commit.side_effect = IntegrityError(
        "INSERT",
        {},
        Exception("UNIQUE constraint failed")
    )

    with pytest.raises(IntegrityError):
        create_user(
            db,
            "rollback@example.com",
            "hashed-password"
        )

    db.rollback.assert_called_once()
    db.refresh.assert_not_called()


def test_access_token_contains_subject_and_expiration():
    from datetime import datetime, timedelta, timezone

    from jose import jwt

    from auth import (
        ACCESS_TOKEN_EXPIRE_MINUTES,
        ALGORITHM,
        SECRET_KEY,
        create_access_token,
    )

    token = create_access_token(123)
    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert payload["sub"] == "123"
    assert "exp" in payload

    expiration = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc
    )
    assert expiration > datetime.now(timezone.utc)
    assert expiration <= datetime.now(timezone.utc).replace(
        microsecond=0
    ) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES,
        seconds=2
    )


def test_tasks_reject_token_with_wrong_signature(client):
    from jose import jwt

    from auth import ALGORITHM

    token = jwt.encode(
        {"sub": "999"},
        "wrong-secret-key",
        algorithm=ALGORITHM
    )

    response = client.get(
        "/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_tasks_reject_token_without_subject(client):
    from jose import jwt

    from auth import ALGORITHM, SECRET_KEY

    token = jwt.encode(
        {},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_tasks_reject_token_with_invalid_subject(client):
    from jose import jwt

    from auth import ALGORITHM, SECRET_KEY

    token = jwt.encode(
        {"sub": "not-a-user-id"},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_tasks_reject_token_for_nonexistent_user(client):
    from auth import ALGORITHM, SECRET_KEY
    from jose import jwt

    token = jwt.encode(
        {"sub": "999999"},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_login_rate_limit_returns_429(client, enabled_rate_limiter):
    payload = {
        "email": "unknown@example.com",
        "password": "StrongPassword123",
    }

    for _ in range(5):
        response = client.post("/login", json=payload)
        assert response.status_code == 401

    response = client.post("/login", json=payload)

    assert response.status_code == 429


def test_register_rate_limit_returns_429(client, enabled_rate_limiter):
    for index in range(3):
        response = client.post(
            "/register",
            json={
                "email": f"ratelimit{index}@example.com",
                "password": "StrongPassword123",
            },
        )
        assert response.status_code == 201

    response = client.post(
        "/register",
        json={
            "email": "ratelimit4@example.com",
            "password": "StrongPassword123",
        },
    )

    assert response.status_code == 429


@pytest.fixture
def admin_headers(client):
    from db import get_db
    from models import User

    client.post(
        "/register",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123"
        }
    )

    from main import app

    db_override = app.dependency_overrides[get_db]
    db = next(db_override())

    try:
        admin = db.query(User).filter_by(
            email="admin@example.com"
        ).first()
        admin.role = "admin"
        db.commit()
    finally:
        db.close()

    response = client.post(
        "/login",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


def test_regular_user_cannot_access_admin_endpoints(client, auth_headers):
    assert client.get(
        "/admin/users",
        headers=auth_headers
    ).status_code == 403

    assert client.get(
        "/admin/users/1",
        headers=auth_headers
    ).status_code == 403

    assert client.patch(
        "/admin/users/1/role",
        headers=auth_headers,
        json={"role": "admin"}
    ).status_code == 403


def test_admin_can_list_users(client, admin_headers):
    response = client.get(
        "/admin/users",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["email"] == "admin@example.com"
    assert response.json()[0]["role"] == "admin"
    assert "hashed_password" not in response.json()[0]


def test_admin_can_get_user(client, admin_headers):
    users = client.get(
        "/admin/users",
        headers=admin_headers
    ).json()

    user_id = users[0]["id"]

    response = client.get(
        f"/admin/users/{user_id}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["email"] == "admin@example.com"
    assert "hashed_password" not in response.json()


def test_admin_can_change_user_role(client, admin_headers):
    client.post(
        "/register",
        json={
            "email": "regular@example.com",
            "password": "StrongPassword123"
        }
    )

    users = client.get(
        "/admin/users",
        headers=admin_headers
    ).json()

    user = next(
        item for item in users
        if item["email"] == "regular@example.com"
    )

    response = client.patch(
        f"/admin/users/{user['id']}/role",
        headers=admin_headers,
        json={"role": "admin"}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_admin_cannot_demote_last_admin(client, admin_headers):
    users = client.get(
        "/admin/users",
        headers=admin_headers
    ).json()

    admin_id = users[0]["id"]

    response = client.patch(
        f"/admin/users/{admin_id}/role",
        headers=admin_headers,
        json={"role": "user"}
    )

    assert response.status_code == 409


def test_admin_user_not_found(client, admin_headers):
    response = client.get(
        "/admin/users/999999",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_registration_cannot_create_admin(client, admin_headers):
    response = client.post(
        "/register",
        json={
            "email": "injected@example.com",
            "password": "StrongPassword123",
            "role": "admin"
        }
    )

    assert response.status_code == 201

    users = client.get(
        "/admin/users",
        headers=admin_headers
    ).json()

    created_user = next(
        item for item in users
        if item["email"] == "injected@example.com"
    )

    assert created_user["role"] == "user"
