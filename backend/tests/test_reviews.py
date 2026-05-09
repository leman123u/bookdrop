import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.book_repository import BookRepository


@pytest.fixture
async def test_book(db: AsyncSession):
    repo = BookRepository(db)
    return await repo.create(
        open_library_id=f"OL_REVIEW_{uuid.uuid4().hex[:12].upper()}",
        title="Test Review Book",
        author="Review Author",
    )


@pytest.fixture
async def auth_header(client: AsyncClient):
    email = f"review_{uuid.uuid4().hex[:8]}@example.com"
    await client.post("/api/v1/auth/register", json={
        "email": email, "password": "Pass123!", "display_name": "Review User",
    })
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "Pass123!"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture
async def book_on_read_shelf(client: AsyncClient, auth_header, test_book):
    await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "read",
    }, headers=auth_header)
    return test_book


async def test_create_review(client: AsyncClient, auth_header, book_on_read_shelf):
    response = await client.post("/api/v1/reviews", json={
        "book_id": str(book_on_read_shelf.id),
        "rating": 5,
        "text": "Absolutely brilliant.",
    }, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["rating"] == 5
    assert data["text"] == "Absolutely brilliant."


async def test_review_requires_read_shelf(client: AsyncClient, auth_header, test_book):
    """Book not on shelf at all — should 422."""
    response = await client.post("/api/v1/reviews", json={
        "book_id": str(test_book.id),
        "rating": 4,
    }, headers=auth_header)
    assert response.status_code == 422


async def test_review_requires_read_not_other_shelf(client: AsyncClient, auth_header, test_book):
    """Book on want_to_read shelf — should still 422."""
    await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "want_to_read",
    }, headers=auth_header)
    response = await client.post("/api/v1/reviews", json={
        "book_id": str(test_book.id), "rating": 3,
    }, headers=auth_header)
    assert response.status_code == 422


async def test_duplicate_review_raises_409(client: AsyncClient, auth_header, book_on_read_shelf):
    payload = {"book_id": str(book_on_read_shelf.id), "rating": 4}
    await client.post("/api/v1/reviews", json=payload, headers=auth_header)
    response = await client.post("/api/v1/reviews", json=payload, headers=auth_header)
    assert response.status_code == 409


async def test_update_review(client: AsyncClient, auth_header, book_on_read_shelf):
    create_resp = await client.post("/api/v1/reviews", json={
        "book_id": str(book_on_read_shelf.id), "rating": 3,
    }, headers=auth_header)
    review_id = create_resp.json()["id"]

    update_resp = await client.patch(f"/api/v1/reviews/{review_id}",
                                     json={"rating": 5, "text": "Changed my mind!"},
                                     headers=auth_header)
    assert update_resp.status_code == 200
    assert update_resp.json()["rating"] == 5
    assert update_resp.json()["text"] == "Changed my mind!"


async def test_delete_review(client: AsyncClient, auth_header, book_on_read_shelf):
    create_resp = await client.post("/api/v1/reviews", json={
        "book_id": str(book_on_read_shelf.id), "rating": 2,
    }, headers=auth_header)
    review_id = create_resp.json()["id"]

    del_resp = await client.delete(f"/api/v1/reviews/{review_id}", headers=auth_header)
    assert del_resp.status_code == 204


async def test_review_appears_on_shelf(client: AsyncClient, auth_header, book_on_read_shelf):
    """Review should be embedded in GET /shelves/me under the read shelf."""
    await client.post("/api/v1/reviews", json={
        "book_id": str(book_on_read_shelf.id), "rating": 4, "text": "Great read",
    }, headers=auth_header)

    shelves = await client.get("/api/v1/shelves/me", headers=auth_header)
    read_entries = shelves.json()["read"]
    entry = next((e for e in read_entries if e["book"]["id"] == str(book_on_read_shelf.id)), None)
    assert entry is not None
    assert entry["review"]["rating"] == 4
    assert entry["review"]["text"] == "Great read"
