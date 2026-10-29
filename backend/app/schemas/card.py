import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CardType = Literal["vocabulary", "reading", "listening", "sentence"]


class CardBase(BaseModel):
    front: str
    back: str
    furigana: str | None = None
    front_audio_url: str | None = Field(default=None, max_length=500)
    back_audio_url: str | None = Field(default=None, max_length=500)
    card_type: CardType
    position: int = Field(ge=0)


class CardCreate(CardBase):
    pass


class CardUpdate(BaseModel):
    front: str | None = None
    back: str | None = None
    furigana: str | None = None
    front_audio_url: str | None = Field(default=None, max_length=500)
    back_audio_url: str | None = Field(default=None, max_length=500)
    card_type: CardType | None = None
    position: int | None = Field(default=None, ge=0)


class CardRead(CardBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    deck_id: uuid.UUID
    created_at: datetime
