import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.shelf_entry import ShelfType
from app.models.user import User
from app.repositories.review_repository import ReviewRepository
from app.repositories.shelf_repository import ShelfRepository
from app.schemas.review import ReviewCreate, ReviewRead, ReviewUpdate

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("", response_model=ReviewRead, status_code=201)
async def create_review(
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    shelf_repo = ShelfRepository(db)
    entry = await shelf_repo.get_by_user_and_book(current_user.id, data.book_id)
    if not entry or entry.shelf != ShelfType.read.value:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Book must be on your Read shelf before reviewing",
        )

    review_repo = ReviewRepository(db)
    if await review_repo.get_by_user_and_book(current_user.id, data.book_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Review already exists. Use PATCH to update it.",
        )

    return await review_repo.create(current_user.id, data)


@router.patch("/{review_id}", response_model=ReviewRead)
async def update_review(
    review_id: uuid.UUID,
    data: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_id(review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    if review.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your review")
    return await review_repo.update(review, data)


@router.delete("/{review_id}", status_code=204)
async def delete_review(
    review_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_id(review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    if review.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your review")
    await review_repo.delete(review)
