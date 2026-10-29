import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# The client only sends how well it went; the server computes the
# spaced-repetition fields and takes user_id from the auth token
class ReviewCreate(BaseModel):
    card_id: uuid.UUID
    quality: int = Field(ge=0, le=5)


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    card_id: uuid.UUID
    quality: int
    ease_factor: float
    interval_days: int
    repetitions: int
    reviewed_at: datetime
    next_review_at: datetime
