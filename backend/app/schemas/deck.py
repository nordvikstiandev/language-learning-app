import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DeckBase(BaseModel):
    title: str = Field(max_length=200)
    description: str
    language: str = Field(max_length=20)
    category: str = Field(max_length=50)
    difficulty: str = Field(max_length=20)


class DeckCreate(DeckBase):
    pass


class DeckUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str | None = None
    language: str | None = Field(default=None, max_length=20)
    category: str | None = Field(default=None, max_length=50)
    difficulty: str | None = Field(default=None, max_length=20)


class DeckRead(DeckBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime