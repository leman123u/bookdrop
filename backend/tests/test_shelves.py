import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.book_repository import BookRepository


@pytest.fixture
async def test_book(db: AsyncSession):
    repo = BookRepository(db)
    return await repo.create(
        open_library_id=f"OL_SHELF_{uuid.uuid4().hex[:12].upper()}",
        title="Test Shelf Book",
        author="Test Author",
    )


@pytest.fixture
async def auth_header(client: AsyncClient):
    email = f"shelf_{uuid.uuid4().hex[:8]}@example.com"
    await client.post("/api/v1/auth/register", json={
        "email": email, "password": "Pass123!", "display_name": "Shelf User",
    })
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "Pass123!"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def test_add_to_shelf(client: AsyncClient, auth_header, test_book):
    response = await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id),
        "shelf": "want_to_read",
    }, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["shelf"] == "want_to_read"
    assert data["book"]["id"] == str(test_book.id)
    assert data["review"] is None


async def test_add_duplicate_raises_409(client: AsyncClient, auth_header, test_book):
    await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "want_to_read",
    }, headers=auth_header)
    response = await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "read",
    }, headers=auth_header)
    assert response.status_code == 409


async def test_get_shelves(client: AsyncClient, auth_header, test_book):
    await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "read",
    }, headers=auth_header)

    response = await client.get("/api/v1/shelves/me", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert "read" in data
    assert "currently_reading" in data
    assert "want_to_read" in data
    book_ids = [e["book"]["id"] for e in data["read"]]
    assert str(test_book.id) in book_ids


async def test_move_between_shelves(client: AsyncClient, auth_header, test_book):
    add_resp = await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "want_to_read",
    }, headers=auth_header)
    entry_id = add_resp.json()["id"]

    move_resp = await client.patch(f"/api/v1/shelves/{entry_id}",
                                   json={"shelf": "currently_reading"},
                                   headers=auth_header)
    assert move_resp.status_code == 200
    assert move_resp.json()["shelf"] == "currently_reading"


async def test_remove_from_shelf(client: AsyncClient, auth_header, test_book):
    add_resp = await client.post("/api/v1/shelves", json={
        "book_id": str(test_book.id), "shelf": "read",
    }, headers=auth_header)
    entry_id = add_resp.json()["id"]

    del_resp = await client.delete(f"/api/v1/shelves/{entry_id}", headers=auth_header)
    assert del_resp.status_code == 204

    shelves = await client.get("/api/v1/shelves/me", headers=auth_header)
    all_ids = [e["book"]["id"] for shelf in shelves.json().values() for e in shelf]
    assert str(test_book.id) not in all_ids


async def test_shelves_requires_auth(client: AsyncClient):
    assert (await client.get("/api/v1/shelves/me")).status_code == 401
