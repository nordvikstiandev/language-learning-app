import uuid


def test_create_deck(client, deck_payload):
    response = client.post("/decks/", json=deck_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == deck_payload["title"]
    assert uuid.UUID(data["id"])
    assert data["created_at"] is not None


def test_create_deck_missing_field_returns_422(client, deck_payload):
    del deck_payload["title"]

    response = client.post("/decks/", json=deck_payload)

    assert response.status_code == 422


def test_create_deck_title_too_long_returns_422(client, deck_payload):
    deck_payload["title"] = "x" * 201

    response = client.post("/decks/", json=deck_payload)

    assert response.status_code == 422


def test_list_decks_empty(client):
    response = client.get("/decks/")

    assert response.status_code == 200
    assert response.json() == []


def test_list_decks(client, deck_payload):
    client.post("/decks/", json=deck_payload)
    client.post("/decks/", json={**deck_payload, "title": "Second deck"})

    response = client.get("/decks/")

    assert response.status_code == 200
    titles = {d["title"] for d in response.json()}
    assert titles == {deck_payload["title"], "Second deck"}


def test_get_deck(client, deck):
    response = client.get(f"/decks/{deck['id']}")

    assert response.status_code == 200
    assert response.json() == deck


def test_get_deck_not_found(client):
    response = client.get(f"/decks/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Deck not found"


def test_get_deck_invalid_id_returns_422(client):
    response = client.get("/decks/not-a-uuid")

    assert response.status_code == 422


def test_update_deck_only_changes_sent_fields(client, deck):
    response = client.patch(f"/decks/{deck['id']}", json={"title": "Renamed"})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Renamed"
    assert data["description"] == deck["description"]
    assert data["difficulty"] == deck["difficulty"]


def test_update_deck_not_found(client):
    response = client.patch(f"/decks/{uuid.uuid4()}", json={"title": "Renamed"})

    assert response.status_code == 404


def test_delete_deck(client, deck):
    response = client.delete(f"/decks/{deck['id']}")

    assert response.status_code == 204
    assert client.get(f"/decks/{deck['id']}").status_code == 404


def test_delete_deck_not_found(client):
    response = client.delete(f"/decks/{uuid.uuid4()}")

    assert response.status_code == 404


def test_delete_deck_also_deletes_its_cards(client, deck, card):
    client.delete(f"/decks/{deck['id']}")

    assert client.get(f"/cards/{card['id']}").status_code == 404
