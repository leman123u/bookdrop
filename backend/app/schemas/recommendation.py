import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class RecommendationItemRead(BaseModel):
    id: uuid.UUID
    book_id: uuid.UUID | None
    title: str
    author: str
    explanation: str
    confidence: str
    rank: int

    model_config = {"from_attributes": True}


class RecommendationSessionCreate(BaseModel):
    mood_prompt: str | None = Field(default=None, max_length=300)


class RecommendationSessionRead(BaseModel):
    id: uuid.UUID
    mood_prompt: str | None
    created_at: datetime
    expires_at: datetime
    items: list[RecommendationItemRead] = []

    model_config = {"from_attributes": True}
