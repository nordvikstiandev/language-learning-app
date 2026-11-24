import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.card import CardRead


# The client only sends the rating; the server runs FSRS and takes
# user_id from the auth token
class ReviewCreate(BaseModel):
    card_id: uuid.UUID
    rating: int = Field(ge=1, le=4)  # 1 = Again, 2 = Hard, 3 = Good, 4 = Easy
    review_duration_ms: int | None = Field(default=None, ge=0)


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    card_id: uuid.UUID
    rating: int
    reviewed_at: datetime
    review_duration_ms: int | None


class CardStateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    card_id: uuid.UUID
    state: int  # 1 = Learning, 2 = Review, 3 = Relearning
    due: datetime
    stability: float | None
    difficulty: float | None
    last_review: datetime | None


class ReviewQueue(BaseModel):
    due: list[CardRead]
    new: list[CardRead]
