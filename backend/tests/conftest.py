import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import Base, get_db
from app.main import app  # also imports the routers, which register all models on Base.metadata

# Same server as the app, separate database, so tests never touch dev data
TEST_DATABASE_URL = make_url(settings.DATABASE_URL).set(database="db_test")


def create_test_database():
    admin_engine = create_engine(
        TEST_DATABASE_URL.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    with admin_engine.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": TEST_DATABASE_URL.database},
        )
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{TEST_DATABASE_URL.database}"'))
    admin_engine.dispose()


@pytest.fixture(scope="session")
def engine():
    create_test_database()
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(engine):
    # Each test runs inside a transaction that is rolled back afterwards.
    # create_savepoint makes the routers' db.commit() only release a savepoint.
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def make_auth_headers(client):
    """Register and log in a user, returning headers for authenticated requests."""

    def make(username="learner"):
        password = "password123"
        client.post(
            "/users/register",
            json={"username": username, "email": f"{username}@example.com", "password": password},
        )
        token = client.post(
            "/users/login", data={"username": username, "password": password}
        ).json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return make


@pytest.fixture
def auth_headers(make_auth_headers):
    return make_auth_headers()


@pytest.fixture
def deck_payload():
    return {
        "title": "JLPT N5 Vocabulary",
        "description": "Basic words",
        "language": "japanese",
        "category": "vocabulary",
        "difficulty": "N5",
    }


@pytest.fixture
def card_payload():
    return {
        "front": "猫",
        "back": "cat",
        "furigana": "ねこ",
        "card_type": "vocabulary",
        "position": 0,
    }


@pytest.fixture
def deck(client, deck_payload):
    return client.post("/decks/", json=deck_payload).json()


@pytest.fixture
def card(client, deck, card_payload):
    return client.post(f"/decks/{deck['id']}/cards", json=card_payload).json()
