import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class UserCardState(Base):
    __tablename__ = "user_card_states"
    __table_args__ = (
        CheckConstraint("state IN (1, 2, 3)", name="ck_user_card_states_state"),
        # "Which cards are due for this user?" is the hottest query in the app
        Index("ix_user_card_states_user_due", "user_id", "due"),
    )

    # Composite primary key: at most one state row per user per card
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    card_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    state: Mapped[int]  # fsrs.State: 1 = Learning, 2 = Review, 3 = Relearning
    step: Mapped[int | None]
    stability: Mapped[float | None]
    difficulty: Mapped[float | None]
    due: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_review: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
