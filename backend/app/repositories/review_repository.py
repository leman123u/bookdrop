import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewUpdate


class ReviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_user_and_book(self, user_id: uuid.UUID, book_id: uuid.UUID) -> Review | None:
        result = await self.db.execute(
            select(Review).where(Review.user_id == user_id, Review.book_id == book_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, review_id: uuid.UUID) -> Review | None:
        result = await self.db.execute(select(Review).where(Review.id == review_id))
        return result.scalar_one_or_none()

    async def get_all_for_user(self, user_id: uuid.UUID) -> list[Review]:
        result = await self.db.execute(
            select(Review).where(Review.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create(self, user_id: uuid.UUID, data: ReviewCreate) -> Review:
        review = Review(user_id=user_id, book_id=data.book_id, rating=data.rating, text=data.text)
        self.db.add(review)
        await self.db.commit()
        await self.db.refresh(review)
        return review

    async def update(self, review: Review, data: ReviewUpdate) -> Review:
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(review, field, value)
        await self.db.commit()
        await self.db.refresh(review)
        return review

    async def delete(self, review: Review) -> None:
        await self.db.delete(review)
        await self.db.commit()
