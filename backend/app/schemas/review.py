import uuid
from datetime import datetime

from pydantic import BaseModel, field_validator


class ReviewCreate(BaseModel):
    book_id: uuid.UUID
    rating: int
    text: str | None = None

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v: int) -> int:
        if not 1 <= v <= 5:
            raise ValueError("Rating must be between 1 and 5")
        return v

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 500:
            raise ValueError("Review text must be 500 characters or fewer")
        return v


class ReviewUpdate(BaseModel):
    rating: int | None = None
    text: str | None = None

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v: int | None) -> int | None:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("Rating must be between 1 and 5")
        return v

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 500:
            raise ValueError("Review text must be 500 characters or fewer")
        return v


class ReviewRead(BaseModel):
    id: uuid.UUID
    book_id: uuid.UUID
    rating: int
    text: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
