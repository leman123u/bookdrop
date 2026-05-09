import pytest
from httpx import AsyncClient


@pytest.fixture
async def registered_user(client: AsyncClient, db):
    response = await client.post("/api/v1/auth/register", json={
        "email": "fixture@example.com",
        "password": "SecurePass123!",
        "display_name": "Fixture User",
    })
    assert response.status_code == 201
    yield response.json()
    from sqlalchemy import text
    await db.execute(text("DELETE FROM users WHERE email = 'fixture@example.com'"))
    await db.commit()


@pytest.fixture
async def auth_token(client: AsyncClient, registered_user):
    response = await client.post("/api/v1/auth/login", json={
        "email": "fixture@example.com",
        "password": "SecurePass123!",
    })
    return response.json()["access_token"]


async def test_register(client: AsyncClient):
    response = await client.post("/api/v1/auth/register", json={
        "email": "new_user@example.com",
        "password": "SecurePass123!",
        "display_name": "New User",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new_user@example.com"
    assert data["display_name"] == "New User"
    assert "password" not in data
    assert "password_hash" not in data
    assert "id" in data


async def test_register_duplicate_email(client: AsyncClient):
    payload = {"email": "dup@example.com", "password": "Pass123!", "display_name": "Dup"}
    await client.post("/api/v1/auth/register", json=payload)
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400


async def test_login(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "email": "login_test@example.com",
        "password": "SecurePass123!",
        "display_name": "Login User",
    })
    response = await client.post("/api/v1/auth/login", json={
        "email": "login_test@example.com",
        "password": "SecurePass123!",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "login_test@example.com"


async def test_login_wrong_password(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "email": "wrongpass@example.com",
        "password": "CorrectPass123!",
        "display_name": "Wrong Pass User",
    })
    response = await client.post("/api/v1/auth/login", json={
        "email": "wrongpass@example.com",
        "password": "WrongPassword!",
    })
    assert response.status_code == 401


async def test_get_me(client: AsyncClient, auth_token: str):
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "fixture@example.com"


async def test_get_me_no_token(client: AsyncClient):
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


async def test_update_profile(client: AsyncClient, auth_token: str):
    response = await client.patch(
        "/api/v1/users/me",
        json={"display_name": "Updated Name", "bio": "My reading bio"},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["display_name"] == "Updated Name"
    assert data["bio"] == "My reading bio"


async def test_update_profile_no_token(client: AsyncClient):
    response = await client.patch("/api/v1/users/me", json={"display_name": "X"})
    assert response.status_code == 401
