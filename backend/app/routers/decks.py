import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Card, Deck
from app.schemas import CardCreate, CardRead, DeckCreate, DeckRead, DeckUpdate

router = APIRouter()


def get_deck_or_404(deck_id: uuid.UUID, db: Session) -> Deck:
    deck = db.get(Deck, deck_id)
    if deck is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deck not found")
    return deck


@router.get("/", response_model=list[DeckRead])
def list_decks(db: Session = Depends(get_db)):
    return db.scalars(select(Deck).order_by(Deck.created_at)).all()


@router.post("/", response_model=DeckRead, status_code=status.HTTP_201_CREATED)
def create_deck(deck_in: DeckCreate, db: Session = Depends(get_db)):
    deck = Deck(**deck_in.model_dump())
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck


@router.get("/{deck_id}", response_model=DeckRead)
def get_deck(deck_id: uuid.UUID, db: Session = Depends(get_db)):
    return get_deck_or_404(deck_id, db)


@router.patch("/{deck_id}", response_model=DeckRead)
def update_deck(deck_id: uuid.UUID, deck_in: DeckUpdate, db: Session = Depends(get_db)):
    deck = get_deck_or_404(deck_id, db)
    # exclude_unset: only touch the fields the client actually sent
    for field, value in deck_in.model_dump(exclude_unset=True).items():
        setattr(deck, field, value)
    db.commit()
    db.refresh(deck)
    return deck


@router.delete("/{deck_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_deck(deck_id: uuid.UUID, db: Session = Depends(get_db)):
    deck = get_deck_or_404(deck_id, db)
    db.delete(deck)
    db.commit()


@router.get("/{deck_id}/cards", response_model=list[CardRead])
def list_deck_cards(deck_id: uuid.UUID, db: Session = Depends(get_db)):
    get_deck_or_404(deck_id, db)
    return db.scalars(
        select(Card).where(Card.deck_id == deck_id).order_by(Card.position)
    ).all()


@router.post("/{deck_id}/cards", response_model=CardRead, status_code=status.HTTP_201_CREATED)
def create_card(deck_id: uuid.UUID, card_in: CardCreate, db: Session = Depends(get_db)):
    get_deck_or_404(deck_id, db)
    card = Card(**card_in.model_dump(), deck_id=deck_id)
    db.add(card)
    db.commit()
    db.refresh(card)
    return card
