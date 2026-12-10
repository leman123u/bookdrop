"""Tests for production hardening: rate limits, settings guards, docs exposure, input limits."""
import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from app.core.config import Settings
from app.core.rate_limit import limiter
from app.main import create_app
from app.schemas.review import ReviewUpdate

REAL_SECRET = "x" * 48 + "-test-only-secret"


def make_settings(**values) -> Settings:
    # _env_file=None keeps the real .env out of these tests.
    return Settings(_env_file=None, **values)


@pytest.fixture
def rate_limits_on():
    limiter.reset()
    limiter.enabled = True
    try:
        yield
    finally:
        limiter.enabled = False
        limiter.reset()


async def test_login_rate_limit_429_on_6th_request(client, rate_limits_on):
    body = {"email": f"rl-{uuid.uuid4().hex}@example.com", "password": "wrong-password"}
    codes = [(await client.post("/api/v1/auth/login", json=body)).status_code for _ in range(6)]
    assert codes[:5] == [401] * 5
    assert codes[5] == 429


async def test_register_rate_limit_429_on_11th_request(client, rate_limits_on):
    codes = []
    for _ in range(11):
        body = {
            "email": f"rl-{uuid.uuid4().hex}@example.com",
            "password": "password123",
            "display_name": "Rate",
        }
        codes.append((await client.post("/api/v1/auth/register", json=body)).status_code)
    assert codes[:10] == [201] * 10
    assert codes[10] == 429


def test_production_rejects_default_jwt_secret():
    with pytest.raises(ValidationError):
        make_settings(environment="production", anthropic_api_key="sk-test")


def test_production_rejects_empty_anthropic_key():
    with pytest.raises(ValidationError):
        make_settings(environment="production", jwt_secret_key=REAL_SECRET, anthropic_api_key="")


def test_production_with_real_secrets_constructs():
    s = make_settings(environment="production", jwt_secret_key=REAL_SECRET, anthropic_api_key="sk-test")
    assert s.is_production


@pytest.mark.parametrize("value", ["Production", " PRODUCTION ", "production"])
def test_environment_is_normalised_so_guards_cannot_be_skipped(value):
    with pytest.raises(ValidationError):
        make_settings(environment=value)
    s = make_settings(environment=value, jwt_secret_key=REAL_SECRET, anthropic_api_key="sk-test")
    assert s.environment == "production"
    assert s.is_production


@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
async def test_api_docs_are_off_in_production(path):
    prod = make_settings(environment="production", jwt_secret_key=REAL_SECRET, anthropic_api_key="sk-test")
    async with AsyncClient(transport=ASGITransport(app=create_app(prod)), base_url="http://test") as c:
        assert (await c.get(path)).status_code == 404


@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
async def test_api_docs_are_on_in_development(path):
    dev = make_settings(environment="development")
    async with AsyncClient(transport=ASGITransport(app=create_app(dev)), base_url="http://test") as c:
        assert (await c.get(path)).status_code == 200


def test_review_update_text_limit_is_500():
    assert ReviewUpdate(text="a" * 500).text == "a" * 500
    with pytest.raises(ValidationError):
        ReviewUpdate(text="a" * 501)


async def test_mixed_case_register_then_lowercase_login_and_stored_lowercase(client, db):
    from sqlalchemy import select

    from app.models.user import User

    suffix = uuid.uuid4().hex
    mixed = f"Case.{suffix}@Example.COM"
    reg = await client.post(
        "/api/v1/auth/register", json={"email": mixed, "password": "password123", "display_name": "Cas"}
    )
    assert reg.status_code == 201
    login = await client.post(
        "/api/v1/auth/login", json={"email": mixed.lower(), "password": "password123"}
    )
    assert login.status_code == 200
    stored = (await db.execute(select(User.email).where(User.email.ilike(f"case.{suffix}@%")))).scalar_one()
    assert stored == mixed.lower()


async def test_lowercase_register_then_mixed_case_login(client):
    email = f"lower.{uuid.uuid4().hex}@example.com"
    reg = await client.post(
        "/api/v1/auth/register", json={"email": email, "password": "password123", "display_name": "Low"}
    )
    assert reg.status_code == 201
    login = await client.post(
        "/api/v1/auth/login", json={"email": email.upper(), "password": "password123"}
    )
    assert login.status_code == 200
