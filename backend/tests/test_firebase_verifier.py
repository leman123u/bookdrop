"""Runs the real FirebaseVerifier.verify with the SDK call monkeypatched."""
import uuid

import firebase_admin
import pytest
from fastapi import HTTPException
from google.auth import exceptions as google_exceptions
from firebase_admin import auth, exceptions
from sqlalchemy import select

from app.core import firebase as fb
from app.core.config import settings
from app.core.firebase import FirebaseIdentity, FirebaseVerifier
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def raising(exc: Exception):
    def _raise(*args, **kwargs):
        raise exc

    return _raise


@pytest.fixture(autouse=True)
def fake_app(request, monkeypatch):
    # Tests that exercise the real _get_app opt out by requesting real_get_app.
    if "real_get_app" in request.fixturenames:
        return
    monkeypatch.setattr(fb, "_get_app", lambda: object())


async def verify_error(monkeypatch, exc: Exception) -> HTTPException:
    monkeypatch.setattr(fb.auth, "verify_id_token", raising(exc))
    with pytest.raises(HTTPException) as info:
        await FirebaseVerifier().verify("tok")
    return info.value


@pytest.mark.parametrize(
    "exc",
    [
        auth.InvalidIdTokenError("bad"),
        auth.ExpiredIdTokenError("expired", cause=None),
        auth.RevokedIdTokenError("revoked"),
        auth.UserNotFoundError("gone"),
        auth.UserDisabledError("disabled"),
        ValueError("malformed"),
    ],
)
async def test_token_problems_are_401(monkeypatch, exc):
    err = await verify_error(monkeypatch, exc)
    assert err.status_code == 401
    assert err.detail == "Invalid Firebase token"


@pytest.mark.parametrize(
    "exc",
    [
        auth.CertificateFetchError("certs", cause=None),
        exceptions.UnavailableError("down"),
    ],
)
async def test_service_problems_are_503(monkeypatch, exc):
    err = await verify_error(monkeypatch, exc)
    assert err.status_code == 503
    assert err.detail == "Firebase sign-in is temporarily unavailable"


async def test_other_firebase_error_is_503_not_500(monkeypatch):
    err = await verify_error(monkeypatch, exceptions.InternalError("boom"))
    assert err.status_code == 503


async def test_refresh_error_is_503_not_configured_and_logs_type_only(monkeypatch, caplog):
    err = await verify_error(monkeypatch, google_exceptions.RefreshError("SECRET-MARKER key revoked"))
    assert err.status_code == 503
    assert err.detail == "Firebase sign-in is not configured"
    assert "RefreshError" in caplog.text
    assert "SECRET-MARKER" not in caplog.text


async def test_transport_error_is_503_unavailable(monkeypatch):
    err = await verify_error(monkeypatch, google_exceptions.TransportError("oauth2 unreachable"))
    assert err.status_code == 503
    assert err.detail == "Firebase sign-in is temporarily unavailable"


async def test_missing_project_id_is_503_not_configured(monkeypatch):
    msg = "Failed to ascertain project ID from the credential or the environment. Project ID is required"
    err = await verify_error(monkeypatch, ValueError(msg))
    assert err.status_code == 503
    assert err.detail == "Firebase sign-in is not configured"


@pytest.mark.parametrize("claims_key", ["uid", "sub"])
async def test_claims_map_to_identity(monkeypatch, claims_key):
    claims = {
        claims_key: "abc",
        "email": "A@Example.com",
        "email_verified": True,
        "name": "Ann",
        "picture": "https://x.test/p.png",
    }
    monkeypatch.setattr(fb.auth, "verify_id_token", lambda *a, **k: claims)
    identity = await FirebaseVerifier().verify("tok")
    assert identity == FirebaseIdentity(
        uid="abc", email="A@Example.com", email_verified=True, name="Ann", picture="https://x.test/p.png"
    )


@pytest.mark.parametrize("value", ["true", 1, None])
async def test_email_verified_must_be_strictly_true(monkeypatch, value):
    claims = {"uid": "abc", "email": "a@example.com", "email_verified": value}
    monkeypatch.setattr(fb.auth, "verify_id_token", lambda *a, **k: claims)
    assert (await FirebaseVerifier().verify("tok")).email_verified is False


async def test_missing_uid_is_401(monkeypatch):
    monkeypatch.setattr(fb.auth, "verify_id_token", lambda *a, **k: {"email": "a@b.co"})
    with pytest.raises(HTTPException) as info:
        await FirebaseVerifier().verify("tok")
    assert info.value.status_code == 401


# --- credential / config problems: use the real _get_app ---


@pytest.fixture
def real_get_app(monkeypatch):
    """Marker fixture: fake_app skips itself, so the real _get_app runs with no existing app."""

    def no_app(*a, **k):
        raise ValueError("no app")

    monkeypatch.setattr(firebase_admin, "get_app", no_app)


async def test_missing_credentials_file_is_503(real_get_app, monkeypatch):
    monkeypatch.setattr(settings, "firebase_credentials_path", "C:/does/not/exist.json")
    with pytest.raises(HTTPException) as info:
        await FirebaseVerifier().verify("tok")
    assert info.value.status_code == 503
    assert info.value.detail == "Firebase sign-in is not configured"


async def test_malformed_credentials_file_is_503_and_content_not_logged(
    real_get_app, monkeypatch, tmp_path, caplog
):
    bad = tmp_path / "cred.json"
    bad.write_text('{"SECRET-MARKER": 1', encoding="utf-8")
    monkeypatch.setattr(settings, "firebase_credentials_path", str(bad))
    with pytest.raises(HTTPException) as info:
        await FirebaseVerifier().verify("tok")
    assert info.value.status_code == 503
    assert info.value.detail == "Firebase sign-in is not configured"
    assert "SECRET-MARKER" not in caplog.text


async def test_initialize_app_failure_is_503(real_get_app, monkeypatch):
    monkeypatch.setattr(settings, "firebase_credentials_path", "ignored.json")
    monkeypatch.setattr(fb.credentials, "Certificate", lambda path: object())
    monkeypatch.setattr(fb.firebase_admin, "initialize_app", raising(ValueError("init failed")))
    with pytest.raises(HTTPException) as info:
        await FirebaseVerifier().verify("tok")
    assert info.value.status_code == 503
    assert info.value.detail == "Firebase sign-in is not configured"


# --- first sign-in race ---


def identity(**kw) -> FirebaseIdentity:
    s = uuid.uuid4().hex[:10]
    values = dict(uid=f"uid-{s}", email=f"race-{s}@example.com", email_verified=True, name="Rae", picture=None)
    values.update(kw)
    return FirebaseIdentity(**values)


async def test_race_same_uid_returns_existing_user(db, monkeypatch):
    ident = identity()
    winner = await UserRepository(db).create_firebase_user(ident.uid, ident.email, "Rae", None)

    real = UserRepository.get_by_firebase_uid
    calls = {"n": 0}

    async def miss_first(self, uid):
        calls["n"] += 1
        return None if calls["n"] == 1 else await real(self, uid)

    monkeypatch.setattr(UserRepository, "get_by_firebase_uid", miss_first)
    monkeypatch.setattr(UserRepository, "get_by_email", lambda self, e: _none())
    user = await AuthService(db).sign_in_with_firebase(ident)
    assert user.id == winner.id


async def _none():
    return None


async def test_race_same_email_other_uid_is_409(db, monkeypatch):
    first = identity()
    await UserRepository(db).create_firebase_user(first.uid, first.email, "Rae", None)
    other = identity(email=first.email)
    monkeypatch.setattr(UserRepository, "get_by_email", lambda self, e: _none())
    with pytest.raises(HTTPException) as info:
        await AuthService(db).sign_in_with_firebase(other)
    assert info.value.status_code == 409
    # session is still usable after the rollback
    assert (await db.execute(select(User).where(User.firebase_uid == first.uid))).scalar_one()
