import uuid
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings
from app.core.security import create_access_token
from app.models import User


@pytest.fixture
def user_payload():
    return {"username": "stino", "email": "stino@example.com", "password": "supersecret"}


@pytest.fixture
def user(client, user_payload):
    return client.post("/users/register", json=user_payload).json()


def login(client, username, password):
    return client.post("/users/login", data={"username": username, "password": password})


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_register(client, user_payload):
    response = client.post("/users/register", json=user_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["username"] == user_payload["username"]
    assert data["email"] == user_payload["email"]
    assert data["last_login"] is None
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_stores_hashed_password(client, db, user, user_payload):
    stored = db.get(User, uuid.UUID(user["id"]))

    assert stored.hashed_password != user_payload["password"]
    assert stored.hashed_password.startswith("$argon2")


def test_register_duplicate_username_returns_409(client, user, user_payload):
    response = client.post(
        "/users/register", json={**user_payload, "email": "other@example.com"}
    )

    assert response.status_code == 409


def test_register_duplicate_email_returns_409(client, user, user_payload):
    response = client.post("/users/register", json={**user_payload, "username": "other"})

    assert response.status_code == 409


@pytest.mark.parametrize(
    "field, value",
    [("username", "ab"), ("email", "not-an-email"), ("password", "short")],
)
def test_register_invalid_input_returns_422(client, user_payload, field, value):
    response = client.post("/users/register", json={**user_payload, field: value})

    assert response.status_code == 422


def test_login(client, user, user_payload):
    response = login(client, user_payload["username"], user_payload["password"])

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    payload = jwt.decode(data["access_token"], settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == user["id"]


def test_login_updates_last_login(client, user, user_payload):
    token = login(client, user_payload["username"], user_payload["password"]).json()["access_token"]

    response = client.get("/users/me", headers=auth_header(token))

    assert response.json()["last_login"] is not None


def test_login_wrong_password_returns_401(client, user, user_payload):
    response = login(client, user_payload["username"], "wrongpassword")

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_login_unknown_user_returns_same_401(client):
    response = login(client, "nobody", "whatever123")

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_me(client, user, user_payload):
    token = login(client, user_payload["username"], user_payload["password"]).json()["access_token"]

    response = client.get("/users/me", headers=auth_header(token))

    assert response.status_code == 200
    assert response.json()["id"] == user["id"]


def test_me_without_token_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_me_invalid_token_returns_401(client):
    response = client.get("/users/me", headers=auth_header("not-a-real-token"))

    assert response.status_code == 401


def test_me_expired_token_returns_401(client, user):
    expired = jwt.encode(
        {"sub": user["id"], "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    response = client.get("/users/me", headers=auth_header(expired))

    assert response.status_code == 401


def test_me_token_signed_with_wrong_key_returns_401(client, user):
    forged = jwt.encode({"sub": user["id"]}, "wrong-secret-key", algorithm=settings.ALGORITHM)

    response = client.get("/users/me", headers=auth_header(forged))

    assert response.status_code == 401


def test_me_token_for_deleted_user_returns_401(client):
    token = create_access_token(str(uuid.uuid4()))

    response = client.get("/users/me", headers=auth_header(token))

    assert response.status_code == 401
