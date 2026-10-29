import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Card
from app.schemas import CardRead, CardUpdate

router = APIRouter()


def get_card_or_404(card_id: uuid.UUID, db: Session) -> Card:
    card = db.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    return card


@router.get("/{card_id}", response_model=CardRead)
def get_card(card_id: uuid.UUID, db: Session = Depends(get_db)):
    return get_card_or_404(card_id, db)


@router.patch("/{card_id}", response_model=CardRead)
def update_card(card_id: uuid.UUID, card_in: CardUpdate, db: Session = Depends(get_db)):
    card = get_card_or_404(card_id, db)
    for field, value in card_in.model_dump(exclude_unset=True).items():
        setattr(card, field, value)
    db.commit()
    db.refresh(card)
    return card


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(card_id: uuid.UUID, db: Session = Depends(get_db)):
    card = get_card_or_404(card_id, db)
    db.delete(card)
    db.commit()
