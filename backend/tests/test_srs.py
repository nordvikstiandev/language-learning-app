"""Unit tests for the FSRS wrapper. No database or HTTP involved."""

import uuid
from datetime import datetime, timedelta, timezone

from fsrs import Rating, State

from app.models import UserCardState
from app.services.srs import review_card, to_fsrs_card


def state_from(card):
    """Turn a reviewed fsrs card back into an (unsaved) UserCardState, like the router does."""
    return UserCardState(
        user_id=uuid.uuid4(),
        card_id=uuid.uuid4(),
        state=card.state.value,
        step=card.step,
        stability=card.stability,
        difficulty=card.difficulty,
        due=card.due,
        last_review=card.last_review,
    )


def test_new_card_starts_in_learning():
    card = to_fsrs_card(None)

    assert card.state == State.Learning
    assert card.stability is None


def test_new_card_good_goes_to_first_learning_step():
    now = datetime.now(timezone.utc)

    card = review_card(None, Rating.Good, now)

    assert card.state == State.Learning
    assert card.due - now == timedelta(minutes=10)
    assert card.last_review == now


def test_new_card_again_stays_on_first_learning_step():
    now = datetime.now(timezone.utc)

    card = review_card(None, Rating.Again, now)

    assert card.state == State.Learning
    assert card.step == 0
    assert card.due - now == timedelta(minutes=1)


def test_good_twice_graduates_to_review_in_days():
    now = datetime.now(timezone.utc)
    first = review_card(None, Rating.Good, now)

    second = review_card(state_from(first), Rating.Good, first.due)

    assert second.state == State.Review
    assert second.due - first.due >= timedelta(days=1)


def test_easy_schedules_further_out_than_good():
    now = datetime.now(timezone.utc)

    good = review_card(None, Rating.Good, now)
    easy = review_card(None, Rating.Easy, now)

    assert easy.due > good.due


def test_again_on_review_card_goes_to_relearning_and_gets_harder():
    now = datetime.now(timezone.utc)
    card = review_card(None, Rating.Good, now)
    card = review_card(state_from(card), Rating.Good, card.due)
    assert card.state == State.Review

    forgotten = review_card(state_from(card), Rating.Again, card.due)

    assert forgotten.state == State.Relearning
    assert forgotten.difficulty > card.difficulty
    assert forgotten.stability < card.stability


def test_accepts_non_utc_datetimes_from_database():
    # Postgres can return timestamps in a non-UTC offset; fsrs only accepts UTC
    plus_two = timezone(timedelta(hours=2))
    now = datetime.now(timezone.utc)
    card = review_card(None, Rating.Good, now)
    state = state_from(card)
    state.due = card.due.astimezone(plus_two)
    state.last_review = card.last_review.astimezone(plus_two)

    reviewed = review_card(state, Rating.Good, card.due)

    assert reviewed.state == State.Review
