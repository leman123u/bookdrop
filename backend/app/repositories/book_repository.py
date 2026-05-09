import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import Book


class BookRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, book_id: uuid.UUID) -> Book | None:
        result = await self.db.execute(select(Book).where(Book.id == book_id))
        return result.scalar_one_or_none()

    async def get_by_open_library_id(self, open_library_id: str) -> Book | None:
        result = await self.db.execute(
            select(Book).where(Book.open_library_id == open_library_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        open_library_id: str,
        title: str,
        author: str,
        cover_url: str | None = None,
        description: str | None = None,
        published_year: int | None = None,
        page_count: int | None = None,
        genres: list | None = None,
    ) -> Book:
        book = Book(
            open_library_id=open_library_id,
            title=title,
            author=author,
            cover_url=cover_url,
            description=description,
            published_year=published_year,
            page_count=page_count,
            genres=genres,
        )
        self.db.add(book)
        await self.db.commit()
        await self.db.refresh(book)
        return book
