"""Tests for the recommendations endpoints (Claude API mocked)."""
import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy import text

from app.ai.recommender import RawRecommendation

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

EMAIL = f"rec_{uuid.uuid4().hex[:8]}@example.com"
PASSWORD = "SecurePass123!"


_MOCK_RECS = [
    RawRecommendation(
        title=f"Great Book {i}",
        author=f"Author {i}",
        explanation=f"This book is great because {i}.",
        confidence="high",
    )
    for i in range(1, 6)
]


async def _register_and_login(client: AsyncClient) -> str:
    await client.post(
        "/api/v1/auth/register",
        json={"email": EMAIL, "password": PASSWORD, "display_name": "Rec Tester"},
    )
    resp = await client.post(
        "/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    return resp.json()["access_token"]


async def _add_book_and_review(client: AsyncClient, token: str, n: int) -> None:
    """Add a book to the read shelf and rate it."""
    # Search uses Open Library; bypass by adding directly via shelves + reviews endpoints
    # We rely on an existing book stub — instead mock at the service layer.
    # This helper is intentionally not called directly; see the fixture below.
    pass


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
async def rec_token(client: AsyncClient, db) -> str:
    token = await _register_and_login(client)
    yield token
    await db.execute(text(f"DELETE FROM users WHERE email = '{EMAIL}'"))
    await db.commit()


@pytest.fixture
async def token_with_books(client: AsyncClient, db, rec_token: str) -> str:
    """
    Creates a user with 3 read + rated books by inserting rows directly,
    bypassing Open Library.
    """
    # Get user id
    result = await db.execute(text(f"SELECT id FROM users WHERE email = '{EMAIL}'"))
    user_id = result.scalar_one()

    # Insert 3 books
    book_ids = []
    for i in range(3):
        bid = uuid.uuid4()
        book_ids.append(bid)
        await db.execute(
            text(
                "INSERT INTO books (id, open_library_id, title, author) "
                "VALUES (:id, :olid, :title, :author)"
            ),
            {
                "id": bid,
                "olid": f"OL_REC_{uuid.uuid4().hex}",
                "title": f"Test Book {i+1}",
                "author": f"Author {i+1}",
            },
        )
        await db.execute(
            text(
                "INSERT INTO shelf_entries (id, user_id, book_id, shelf) "
                "VALUES (:id, :uid, :bid, 'read')"
            ),
            {"id": uuid.uuid4(), "uid": user_id, "bid": bid},
        )
        await db.execute(
            text(
                "INSERT INTO reviews (id, user_id, book_id, rating) "
                "VALUES (:id, :uid, :bid, :rating)"
            ),
            {"id": uuid.uuid4(), "uid": user_id, "bid": bid, "rating": 4 + (i % 2)},
        )
    await db.commit()
    yield rec_token


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@patch("app.services.recommendation_service.get_recommendations", new_callable=AsyncMock)
async def test_create_session_returns_recs(mock_get_recs, client: AsyncClient, token_with_books: str):
    mock_get_recs.return_value = _MOCK_RECS

    resp = await client.post(
        "/api/v1/recommendations/sessions",
        json={"mood_prompt": "something adventurous"},
        headers={"Authorization": f"Bearer {token_with_books}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["mood_prompt"] == "something adventurous"
    assert len(data["items"]) == 5
    assert data["items"][0]["title"] == "Great Book 1"
    assert data["items"][0]["confidence"] == "high"
    assert "explanation" in data["items"][0]


@patch("app.services.recommendation_service.get_recommendations", new_callable=AsyncMock)
async def test_active_session_returned(mock_get_recs, client: AsyncClient, token_with_books: str):
    mock_get_recs.return_value = _MOCK_RECS

    # Create a session first
    await client.post(
        "/api/v1/recommendations/sessions",
        json={},
        headers={"Authorization": f"Bearer {token_with_books}"},
    )

    resp = await client.get(
        "/api/v1/recommendations/sessions/active",
        headers={"Authorization": f"Bearer {token_with_books}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data is not None
    assert len(data["items"]) == 5


async def test_active_session_null_when_none(client: AsyncClient, rec_token: str):
    resp = await client.get(
        "/api/v1/recommendations/sessions/active",
        headers={"Authorization": f"Bearer {rec_token}"},
    )
    assert resp.status_code == 200
    assert resp.json() is None


async def test_create_session_requires_auth(client: AsyncClient):
    resp = await client.post("/api/v1/recommendations/sessions", json={})
    assert resp.status_code == 401


@patch("app.services.recommendation_service.get_recommendations", new_callable=AsyncMock)
async def test_create_session_too_few_rated_books(mock_get_recs, client: AsyncClient, rec_token: str):
    # rec_token user has no books at all
    resp = await client.post(
        "/api/v1/recommendations/sessions",
        json={},
        headers={"Authorization": f"Bearer {rec_token}"},
    )
    assert resp.status_code == 422
    assert "Rate at least" in resp.json()["detail"]
    mock_get_recs.assert_not_called()
