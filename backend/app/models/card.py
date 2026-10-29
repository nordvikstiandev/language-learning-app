import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.deck import Deck
    from app.models.review_log import ReviewLog


class Card(Base):
    __tablename__ = "cards"
    __table_args__ = (
        CheckConstraint(
            "card_type IN ('vocabulary', 'reading', 'listening', 'sentence')",
            name="ck_cards_card_type",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    deck_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    front: Mapped[str] = mapped_column(Text)
    back: Mapped[str] = mapped_column(Text)
    furigana: Mapped[str | None] = mapped_column(Text)
    front_audio_url: Mapped[str | None] = mapped_column(String(500))
    back_audio_url: Mapped[str | None] = mapped_column(String(500))
    card_type: Mapped[str] = mapped_column(String(20))
    position: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    deck: Mapped["Deck"] = relationship(back_populates="cards")
    review_logs: Mapped[list["ReviewLog"]] = relationship(
        back_populates="card", cascade="all, delete-orphan"
    )
