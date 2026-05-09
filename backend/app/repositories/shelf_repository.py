import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.shelf_entry import ShelfEntry, ShelfType


class ShelfRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_for_user(self, user_id: uuid.UUID) -> list[ShelfEntry]:
        result = await self.db.execute(
            select(ShelfEntry)
            .where(ShelfEntry.user_id == user_id)
            .options(selectinload(ShelfEntry.book))
            .order_by(ShelfEntry.added_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, entry_id: uuid.UUID) -> ShelfEntry | None:
        result = await self.db.execute(
            select(ShelfEntry)
            .where(ShelfEntry.id == entry_id)
            .options(selectinload(ShelfEntry.book))
        )
        return result.scalar_one_or_none()

    async def get_by_user_and_book(self, user_id: uuid.UUID, book_id: uuid.UUID) -> ShelfEntry | None:
        result = await self.db.execute(
            select(ShelfEntry).where(
                ShelfEntry.user_id == user_id,
                ShelfEntry.book_id == book_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: uuid.UUID, book_id: uuid.UUID, shelf: ShelfType) -> ShelfEntry:
        entry = ShelfEntry(user_id=user_id, book_id=book_id, shelf=shelf.value)
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def update_shelf(self, entry: ShelfEntry, shelf: ShelfType) -> ShelfEntry:
        entry.shelf = shelf.value
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def delete(self, entry: ShelfEntry) -> None:
        await self.db.delete(entry)
        await self.db.commit()
