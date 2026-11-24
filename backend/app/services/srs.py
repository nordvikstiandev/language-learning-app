from datetime import datetime, timezone

from fsrs import Card as FSRSCard
from fsrs import Rating, Scheduler, State

from app.models import UserCardState

# Tune the scheduling here:
#   desired_retention: 0.9 = aim to remember ~90% of cards when they come due.
#     Higher means more reviews, lower means fewer reviews but more forgetting.
#   learning_steps / relearning_steps: short in-session intervals before cards move to days
#   maximum_interval: cap in days
scheduler = Scheduler(desired_retention=0.9, maximum_interval=36500)


def to_fsrs_card(state: UserCardState | None) -> FSRSCard:
    # card_id is fsrs's own id, which we don't use. Passing 0 skips its 1 ms sleep
    if state is None:
        return FSRSCard(card_id=0)
    return FSRSCard(
        card_id=0,
        state=State(state.state),
        step=state.step,
        stability=state.stability,
        difficulty=state.difficulty,
        # fsrs requires UTC; Postgres may hand back a different offset
        due=state.due.astimezone(timezone.utc),
        last_review=state.last_review.astimezone(timezone.utc) if state.last_review else None,
    )


def review_card(state: UserCardState | None, rating: int, reviewed_at: datetime) -> FSRSCard:
    card, _ = scheduler.review_card(to_fsrs_card(state), Rating(rating), reviewed_at)
    return card
