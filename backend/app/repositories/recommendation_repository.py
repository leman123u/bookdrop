import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.recommendation import RecommendationItem, RecommendationSession


class RecommendationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_active_session(self, user_id: uuid.UUID) -> RecommendationSession | None:
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(RecommendationSession)
            .where(
                RecommendationSession.user_id == user_id,
                RecommendationSession.expires_at > now,
            )
            .order_by(RecommendationSession.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_all_sessions(self, user_id: uuid.UUID) -> list[RecommendationSession]:
        result = await self.db.execute(
            select(RecommendationSession)
            .where(RecommendationSession.user_id == user_id)
            .order_by(RecommendationSession.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_session_with_items(self, session_id: uuid.UUID) -> RecommendationSession | None:
        result = await self.db.execute(
            select(RecommendationSession)
            .where(RecommendationSession.id == session_id)
            .options(selectinload(RecommendationSession.items))
        )
        return result.scalar_one_or_none()

    async def count_today_sessions(self, user_id: uuid.UUID) -> int:
        from datetime import timedelta
        from sqlalchemy import func
        today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        result = await self.db.execute(
            select(func.count()).where(
                RecommendationSession.user_id == user_id,
                RecommendationSession.created_at >= today_start,
            )
        )
        return result.scalar_one()

    async def create_session(
        self, user_id: uuid.UUID, mood_prompt: str | None, items: list[dict]
    ) -> RecommendationSession:
        session = RecommendationSession(user_id=user_id, mood_prompt=mood_prompt)
        self.db.add(session)
        await self.db.flush()

        for i, item in enumerate(items, start=1):
            rec_item = RecommendationItem(
                session_id=session.id,
                title=item["title"],
                author=item["author"],
                explanation=item["explanation"],
                confidence=item["confidence"],
                rank=i,
            )
            self.db.add(rec_item)

        await self.db.commit()
        await self.db.refresh(session)
        return session
