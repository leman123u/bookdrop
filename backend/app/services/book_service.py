import httpx

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.book import Book
from app.repositories.book_repository import BookRepository


class BookService:
    def __init__(self, db: AsyncSession, http_client: httpx.AsyncClient):
        self.repo = BookRepository(db)
        self.http_client = http_client

    async def search(self, query: str, limit: int = 10) -> list[Book]:
        response = await self.http_client.get(
            f"{settings.open_library_base_url}/search.json",
            params={
                "q": query,
                "limit": limit,
                "fields": "key,title,author_name,first_publish_year,number_of_pages_median,cover_i,subject",
            },
        )
        response.raise_for_status()
        docs = response.json().get("docs", [])

        books: list[Book] = []
        for doc in docs:
            book = await self._upsert(doc)
            if book:
                books.append(book)
        return books

    async def _upsert(self, doc: dict) -> Book | None:
        raw_key = doc.get("key", "")
        open_library_id = raw_key.split("/")[-1]
        if not open_library_id:
            return None

        existing = await self.repo.get_by_open_library_id(open_library_id)
        if existing:
            return existing

        cover_i = doc.get("cover_i")
        authors = doc.get("author_name") or []
        genres = (doc.get("subject") or [])[:5]

        return await self.repo.create(
            open_library_id=open_library_id,
            title=doc.get("title", "Unknown Title"),
            author=authors[0] if authors else "Unknown",
            cover_url=f"https://covers.openlibrary.org/b/id/{cover_i}-M.jpg" if cover_i else None,
            published_year=doc.get("first_publish_year"),
            page_count=doc.get("number_of_pages_median"),
            genres=genres or None,
        )
