import uuid
from datetime import datetime

from pydantic import BaseModel


class BookRead(BaseModel):
    id: uuid.UUID
    open_library_id: str
    title: str
    author: str
    cover_url: str | None
    description: str | None
    published_year: int | None
    page_count: int | None
    genres: list | None

    model_config = {"from_attributes": True}
