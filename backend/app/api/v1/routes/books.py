import uuid

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, get_http_client
from app.repositories.book_repository import BookRepository
from app.schemas.book import BookRead
from app.services.book_service import BookService

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/search", response_model=list[BookRead])
async def search_books(
    q: str = Query(min_length=1),
    limit: int = Query(default=10, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    http_client: httpx.AsyncClient = Depends(get_http_client),
    _user=Depends(get_current_user),
):
    return await BookService(db, http_client).search(q, limit)


@router.get("/{book_id}", response_model=BookRead)
async def get_book(
    book_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
):
    book = await BookRepository(db).get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book
