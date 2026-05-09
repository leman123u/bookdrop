import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.shelf_entry import ShelfType
from app.schemas.book import BookRead
from app.schemas.review import ReviewRead


class ShelfEntryCreate(BaseModel):
    book_id: uuid.UUID
    shelf: ShelfType


class ShelfEntryUpdate(BaseModel):
    shelf: ShelfType


class ShelfEntryRead(BaseModel):
    id: uuid.UUID
    book: BookRead
    shelf: str
    added_at: datetime
    review: ReviewRead | None = None

    model_config = {"from_attributes": True}


class ShelvesRead(BaseModel):
    read: list[ShelfEntryRead]
    currently_reading: list[ShelfEntryRead]
    want_to_read: list[ShelfEntryRead]
