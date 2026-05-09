import uuid

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from sqlalchemy import select

from app.ai.recommender import get_recommendations
from app.models.recommendation import RecommendationSession
from app.models.shelf_entry import ShelfEntry, ShelfType
from app.models.review import Review
from app.repositories.recommendation_repository import RecommendationRepository

DAILY_LIMIT = 5
MIN_RATED_BOOKS = 3


async def generate_recommendations(
    user_id: uuid.UUID,
    mood_prompt: str | None,
    db: AsyncSession,
) -> RecommendationSession:
    repo = RecommendationRepository(db)

    today_count = await repo.count_today_sessions(user_id)
    if today_count >= DAILY_LIMIT:
        raise HTTPException(
            status_code=429,
            detail=f"Daily recommendation limit ({DAILY_LIMIT}) reached. Try again tomorrow.",
        )

    # Load read-shelf entries with books
    shelf_result = await db.execute(
        select(ShelfEntry)
        .where(ShelfEntry.user_id == user_id)
        .options(selectinload(ShelfEntry.book))
    )
    all_entries = list(shelf_result.scalars().all())

    read_entries = [e for e in all_entries if e.shelf == ShelfType.read.value]
    shelved_titles = {e.book.title for e in all_entries}

    # Load all user reviews
    review_result = await db.execute(
        select(Review).where(Review.user_id == user_id)
    )
    reviews_by_book = {r.book_id: r for r in review_result.scalars().all()}

    # Build payload for recommender
    read_books = []
    for entry in read_entries:
        review = reviews_by_book.get(entry.book_id)
        if review is None:
            continue
        read_books.append(
            {
                "title": entry.book.title,
                "author": entry.book.author,
                "rating": review.rating,
                "text": review.text,
            }
        )

    if len(read_books) < MIN_RATED_BOOKS:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Rate at least {MIN_RATED_BOOKS} books on your Read shelf "
                "before requesting recommendations."
            ),
        )

    raw_recs = await get_recommendations(read_books, shelved_titles, mood_prompt)

    items = [
        {
            "title": r.title,
            "author": r.author,
            "explanation": r.explanation,
            "confidence": r.confidence,
        }
        for r in raw_recs
    ]

    session = await repo.create_session(user_id, mood_prompt, items)
    # Reload with items
    session = await repo.get_session_with_items(session.id)
    return session


async def get_active_session(
    user_id: uuid.UUID,
    db: AsyncSession,
) -> RecommendationSession | None:
    repo = RecommendationRepository(db)
    session = await repo.get_active_session(user_id)
    if session is None:
        return None
    return await repo.get_session_with_items(session.id)
