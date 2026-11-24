import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from app.models import ReviewLog, UserCardState


@pytest.fixture
def cards(client, deck, card_payload):
    return [
        client.post(
            f"/decks/{deck['id']}/cards",
            json={**card_payload, "front": front, "position": position},
        ).json()
        for position, front in enumerate(["猫", "犬", "鳥"])
    ]


def review(client, headers, card_id, rating=3):
    return client.post("/review/", headers=headers, json={"card_id": card_id, "rating": rating})


def get_queue(client, headers, **params):
    response = client.get("/review/queue", headers=headers, params=params)
    assert response.status_code == 200
    return response.json()


def fronts(cards):
    return [c["front"] for c in cards]


def user_id(client, headers):
    return uuid.UUID(client.get("/users/me", headers=headers).json()["id"])


def make_due_now(db, client, headers, card_id):
    """Pretend time has passed by moving the card's due date into the past."""
    state = db.get(UserCardState, (user_id(client, headers), uuid.UUID(card_id)))
    state.due = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.flush()


# --- Auth ---


def test_queue_requires_login(client):
    assert client.get("/review/queue").status_code == 401


def test_submit_review_requires_login(client, card):
    response = client.post("/review/", json={"card_id": card["id"], "rating": 3})

    assert response.status_code == 401


# --- GET /review/queue ---


def test_queue_new_user_sees_all_cards_as_new_in_position_order(client, auth_headers, cards):
    queue = get_queue(client, auth_headers)

    assert queue["due"] == []
    assert fronts(queue["new"]) == ["猫", "犬", "鳥"]


def test_queue_reviewed_card_leaves_new_and_is_not_due_yet(client, auth_headers, cards):
    review(client, auth_headers, cards[0]["id"])

    queue = get_queue(client, auth_headers)

    assert queue["due"] == []
    assert fronts(queue["new"]) == ["犬", "鳥"]


def test_queue_card_comes_back_when_due(client, db, auth_headers, cards):
    review(client, auth_headers, cards[0]["id"])
    make_due_now(db, client, auth_headers, cards[0]["id"])

    queue = get_queue(client, auth_headers)

    assert fronts(queue["due"]) == ["猫"]


def test_queue_new_limit(client, auth_headers, cards):
    queue = get_queue(client, auth_headers, new_limit=2)

    assert fronts(queue["new"]) == ["猫", "犬"]


def test_queue_filters_by_deck(client, auth_headers, cards, deck_payload, card_payload):
    other_deck = client.post("/decks/", json=deck_payload).json()
    client.post(f"/decks/{other_deck['id']}/cards", json={**card_payload, "front": "魚"})

    queue = get_queue(client, auth_headers, deck_id=other_deck["id"])

    assert fronts(queue["new"]) == ["魚"]


def test_queue_unknown_deck_returns_404(client, auth_headers):
    response = client.get(
        "/review/queue", headers=auth_headers, params={"deck_id": str(uuid.uuid4())}
    )

    assert response.status_code == 404


def test_queue_progress_is_separate_per_user(client, make_auth_headers, cards):
    alice = make_auth_headers("alice")
    bobby = make_auth_headers("bobby")

    review(client, alice, cards[0]["id"])

    assert fronts(get_queue(client, alice)["new"]) == ["犬", "鳥"]
    assert fronts(get_queue(client, bobby)["new"]) == ["猫", "犬", "鳥"]


# --- POST /review/ ---


def test_submit_review_new_card(client, auth_headers, card):
    before = datetime.now(timezone.utc)

    response = review(client, auth_headers, card["id"], rating=3)

    assert response.status_code == 201
    data = response.json()
    assert data["card_id"] == card["id"]
    assert data["state"] == 1  # Learning
    due = datetime.fromisoformat(data["due"])
    assert timedelta(minutes=9) < due - before < timedelta(minutes=11)


def test_submit_review_saves_state_and_log(client, db, auth_headers, card):
    review(client, auth_headers, card["id"], rating=3)
    review(client, auth_headers, card["id"], rating=4)

    uid = user_id(client, auth_headers)
    states = db.scalar(select(func.count()).select_from(UserCardState).where(UserCardState.user_id == uid))
    ratings = db.scalars(
        select(ReviewLog.rating).where(ReviewLog.user_id == uid).order_by(ReviewLog.reviewed_at)
    ).all()
    assert states == 1  # one state row, updated in place
    assert ratings == [3, 4]  # one log row per review


def test_submit_review_second_good_graduates_to_review(client, db, auth_headers, card):
    review(client, auth_headers, card["id"], rating=3)
    make_due_now(db, client, auth_headers, card["id"])

    data = review(client, auth_headers, card["id"], rating=3).json()

    assert data["state"] == 2  # Review
    assert datetime.fromisoformat(data["due"]) - datetime.now(timezone.utc) > timedelta(days=1)


def test_submit_review_saves_duration(client, db, auth_headers, card):
    client.post(
        "/review/",
        headers=auth_headers,
        json={"card_id": card["id"], "rating": 3, "review_duration_ms": 4200},
    )

    log = db.scalar(select(ReviewLog))
    assert log.review_duration_ms == 4200


@pytest.mark.parametrize("rating", [0, 5])
def test_submit_review_invalid_rating_returns_422(client, auth_headers, card, rating):
    response = review(client, auth_headers, card["id"], rating=rating)

    assert response.status_code == 422


def test_submit_review_unknown_card_returns_404(client, auth_headers):
    response = review(client, auth_headers, str(uuid.uuid4()))

    assert response.status_code == 404


def test_deleting_card_deletes_its_review_state(client, db, auth_headers, card):
    review(client, auth_headers, card["id"])

    client.delete(f"/cards/{card['id']}")

    assert db.scalar(select(func.count()).select_from(UserCardState)) == 0
    assert db.scalar(select(func.count()).select_from(ReviewLog)) == 0
