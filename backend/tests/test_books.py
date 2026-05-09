import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import AsyncClient

from app.core.deps import get_http_client
from app.main import app


MOCK_OL_RESPONSE = {
    "docs": [
        {
            "key": "/works/OL27258W",
            "title": "The Great Gatsby",
            "author_name": ["F. Scott Fitzgerald"],
            "first_publish_year": 1925,
            "number_of_pages_median": 180,
            "cover_i": 7897615,
            "subject": ["fiction", "american literature"],
        }
    ]
}


@pytest.fixture
def mock_http_client():
    mock_response = MagicMock()
    mock_response.json.return_value = MOCK_OL_RESPONSE
    mock_response.raise_for_status = MagicMock()

    client = MagicMock()
    client.get = AsyncMock(return_value=mock_response)
    return client


@pytest.fixture
async def auth_token(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "email": "books_user@example.com",
        "password": "Pass123!",
        "display_name": "Books User",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "books_user@example.com",
        "password": "Pass123!",
    })
    return resp.json()["access_token"]


async def test_search_books(client: AsyncClient, auth_token: str, mock_http_client):
    app.dependency_overrides[get_http_client] = lambda: mock_http_client

    response = await client.get(
        "/api/v1/books/search",
        params={"q": "gatsby"},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    app.dependency_overrides.pop(get_http_client, None)

    assert response.status_code == 200
    books = response.json()
    assert len(books) == 1
    assert books[0]["title"] == "The Great Gatsby"
    assert books[0]["author"] == "F. Scott Fitzgerald"
    assert books[0]["open_library_id"] == "OL27258W"


async def test_search_caches_book(client: AsyncClient, auth_token: str, mock_http_client):
    """Second search for same book should not re-insert it."""
    app.dependency_overrides[get_http_client] = lambda: mock_http_client

    r1 = await client.get("/api/v1/books/search", params={"q": "gatsby2"},
                          headers={"Authorization": f"Bearer {auth_token}"})
    r2 = await client.get("/api/v1/books/search", params={"q": "gatsby_again"},
                          headers={"Authorization": f"Bearer {auth_token}"})
    app.dependency_overrides.pop(get_http_client, None)

    assert r1.status_code == 200
    assert r2.status_code == 200
    # Both should return the same book ID (cached)
    assert r1.json()[0]["id"] == r2.json()[0]["id"]


async def test_get_book_not_found(client: AsyncClient, auth_token: str):
    response = await client.get(
        f"/api/v1/books/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 404


async def test_search_requires_auth(client: AsyncClient):
    response = await client.get("/api/v1/books/search", params={"q": "test"})
    assert response.status_code == 401
