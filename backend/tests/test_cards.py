import uuid


def test_create_card(client, deck, card_payload):
    response = client.post(f"/decks/{deck['id']}/cards", json=card_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["front"] == card_payload["front"]
    assert data["furigana"] == card_payload["furigana"]
    assert data["deck_id"] == deck["id"]
    assert data["front_audio_url"] is None


def test_create_card_without_optional_fields(client, deck):
    payload = {"front": "犬", "back": "dog", "card_type": "vocabulary", "position": 0}

    response = client.post(f"/decks/{deck['id']}/cards", json=payload)

    assert response.status_code == 201
    assert response.json()["furigana"] is None


def test_create_card_invalid_card_type_returns_422(client, deck, card_payload):
    card_payload["card_type"] = "grammar"

    response = client.post(f"/decks/{deck['id']}/cards", json=card_payload)

    assert response.status_code == 422


def test_create_card_negative_position_returns_422(client, deck, card_payload):
    card_payload["position"] = -1

    response = client.post(f"/decks/{deck['id']}/cards", json=card_payload)

    assert response.status_code == 422


def test_create_card_deck_not_found(client, card_payload):
    response = client.post(f"/decks/{uuid.uuid4()}/cards", json=card_payload)

    assert response.status_code == 404


def test_list_deck_cards_ordered_by_position(client, deck, card_payload):
    for position, front in [(2, "c"), (0, "a"), (1, "b")]:
        client.post(
            f"/decks/{deck['id']}/cards",
            json={**card_payload, "front": front, "position": position},
        )

    response = client.get(f"/decks/{deck['id']}/cards")

    assert response.status_code == 200
    assert [c["front"] for c in response.json()] == ["a", "b", "c"]


def test_list_deck_cards_only_returns_that_decks_cards(client, deck, deck_payload, card_payload):
    other_deck = client.post("/decks/", json=deck_payload).json()
    client.post(f"/decks/{deck['id']}/cards", json=card_payload)
    client.post(f"/decks/{other_deck['id']}/cards", json=card_payload)

    response = client.get(f"/decks/{deck['id']}/cards")

    assert len(response.json()) == 1


def test_list_deck_cards_deck_not_found(client):
    response = client.get(f"/decks/{uuid.uuid4()}/cards")

    assert response.status_code == 404


def test_get_card(client, card):
    response = client.get(f"/cards/{card['id']}")

    assert response.status_code == 200
    assert response.json() == card


def test_get_card_not_found(client):
    response = client.get(f"/cards/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Card not found"


def test_update_card_only_changes_sent_fields(client, card):
    response = client.patch(f"/cards/{card['id']}", json={"back": "kitty"})

    assert response.status_code == 200
    data = response.json()
    assert data["back"] == "kitty"
    assert data["front"] == card["front"]
    assert data["card_type"] == card["card_type"]


def test_update_card_invalid_card_type_returns_422(client, card):
    response = client.patch(f"/cards/{card['id']}", json={"card_type": "grammar"})

    assert response.status_code == 422


def test_update_card_not_found(client):
    response = client.patch(f"/cards/{uuid.uuid4()}", json={"back": "kitty"})

    assert response.status_code == 404


def test_delete_card(client, card):
    response = client.delete(f"/cards/{card['id']}")

    assert response.status_code == 204
    assert client.get(f"/cards/{card['id']}").status_code == 404


def test_delete_card_not_found(client):
    response = client.delete(f"/cards/{uuid.uuid4()}")

    assert response.status_code == 404
