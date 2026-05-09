import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.shelf_entry import ShelfType
from app.models.user import User
from app.repositories.book_repository import BookRepository
from app.repositories.review_repository import ReviewRepository
from app.repositories.shelf_repository import ShelfRepository
from app.schemas.shelf import ShelfEntryCreate, ShelfEntryRead, ShelfEntryUpdate, ShelvesRead
from app.schemas.review import ReviewRead

router = APIRouter(prefix="/shelves", tags=["shelves"])


def _entry_to_read(entry, review) -> ShelfEntryRead:
    return ShelfEntryRead(
        id=entry.id,
        book=entry.book,
        shelf=entry.shelf,
        added_at=entry.added_at,
        review=ReviewRead.model_validate(review) if review else None,
    )


@router.get("/me", response_model=ShelvesRead)
async def get_my_shelves(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    shelf_repo = ShelfRepository(db)
    review_repo = ReviewRepository(db)

    entries = await shelf_repo.get_all_for_user(current_user.id)
    reviews = await review_repo.get_all_for_user(current_user.id)
    review_map = {r.book_id: r for r in reviews}

    result: dict[str, list[ShelfEntryRead]] = {
        "read": [],
        "currently_reading": [],
        "want_to_read": [],
    }
    for entry in entries:
        review = review_map.get(entry.book_id)
        item = _entry_to_read(entry, review)
        result[entry.shelf].append(item)

    return ShelvesRead(**result)


@router.post("", response_model=ShelfEntryRead, status_code=201)
async def add_to_shelf(
    data: ShelfEntryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    book = await BookRepository(db).get_by_id(data.book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    shelf_repo = ShelfRepository(db)
    existing = await shelf_repo.get_by_user_and_book(current_user.id, data.book_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Book already on a shelf. Use PATCH to move it.",
        )

    entry = await shelf_repo.create(current_user.id, data.book_id, data.shelf)
    entry = await shelf_repo.get_by_id(entry.id)
    return _entry_to_read(entry, None)


@router.patch("/{entry_id}", response_model=ShelfEntryRead)
async def move_shelf_entry(
    entry_id: uuid.UUID,
    data: ShelfEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    shelf_repo = ShelfRepository(db)
    entry = await shelf_repo.get_by_id(entry_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf entry not found")
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your shelf entry")

    entry = await shelf_repo.update_shelf(entry, data.shelf)
    entry = await shelf_repo.get_by_id(entry.id)

    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_user_and_book(current_user.id, entry.book_id)
    return _entry_to_read(entry, review)


@router.delete("/{entry_id}", status_code=204)
async def remove_from_shelf(
    entry_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    shelf_repo = ShelfRepository(db)
    entry = await shelf_repo.get_by_id(entry_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shelf entry not found")
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your shelf entry")
    await shelf_repo.delete(entry)
