import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models import Card, Deck, ReviewLog, User, UserCardState
from app.schemas import CardStateRead, ReviewCreate, ReviewQueue
from app.services.srs import review_card

router = APIRouter()


@router.get("/queue", response_model=ReviewQueue)
def get_queue(
    deck_id: uuid.UUID | None = None,
    due_limit: int = Query(default=50, ge=1, le=200),
    new_limit: int = Query(default=10, ge=0, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if deck_id is not None and db.get(Deck, deck_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deck not found")

    # Join only this user's state rows, so other users' progress never leaks in
    user_state = and_(
        UserCardState.card_id == Card.id, UserCardState.user_id == current_user.id
    )
    due_query = (
        select(Card)
        .join(UserCardState, user_state)
        .where(UserCardState.due <= datetime.now(timezone.utc))
        .order_by(UserCardState.due)
        .limit(due_limit)
    )
    # Never reviewed by this user = no state row
    new_query = (
        select(Card)
        .outerjoin(UserCardState, user_state)
        .where(UserCardState.card_id.is_(None))
        .order_by(Card.deck_id, Card.position)
        .limit(new_limit)
    )
    if deck_id is not None:
        due_query = due_query.where(Card.deck_id == deck_id)
        new_query = new_query.where(Card.deck_id == deck_id)

    return ReviewQueue(due=db.scalars(due_query).all(), new=db.scalars(new_query).all())


@router.post("/", response_model=CardStateRead, status_code=status.HTTP_201_CREATED)
def submit_review(
    review_in: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if db.get(Card, review_in.card_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")

    state = db.get(UserCardState, (current_user.id, review_in.card_id))
    reviewed_at = datetime.now(timezone.utc)
    card = review_card(state, review_in.rating, reviewed_at)

    if state is None:
        state = UserCardState(user_id=current_user.id, card_id=review_in.card_id)
        db.add(state)
    state.state = card.state.value
    state.step = card.step
    state.stability = card.stability
    state.difficulty = card.difficulty
    state.due = card.due
    state.last_review = card.last_review

    db.add(
        ReviewLog(
            user_id=current_user.id,
            card_id=review_in.card_id,
            rating=review_in.rating,
            reviewed_at=reviewed_at,
            review_duration_ms=review_in.review_duration_ms,
        )
    )
    db.commit()
    db.refresh(state)
    return state
