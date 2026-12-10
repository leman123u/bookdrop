import uuid

import pytest

from app.core.config import settings
from app.core.firebase import FirebaseIdentity, get_firebase_verifier
from app.main import app
from fastapi import HTTPException


class FakeVerifier:
    def __init__(self, identity: FirebaseIdentity | None = None, error: HTTPException | None = None):
        self.identity = identity
        self.error = error

    async def verify(self, id_token: str) -> FirebaseIdentity:
        if self.error:
            raise self.error
        return self.identity


def use_verifier(verifier: FakeVerifier) -> None:
    app.dependency_overrides[get_firebase_verifier] = lambda: verifier


def make_identity(**overrides) -> FirebaseIdentity:
    suffix = uuid.uuid4().hex[:10]
    values = dict(
        uid=f"uid-{suffix}",
        email=f"google-{suffix}@example.com",
        email_verified=True,
        name="Gina Google",
        picture="https://lh3.googleusercontent.com/a/pic",
    )
    values.update(overrides)
    return FirebaseIdentity(**values)


async def post_token(client):
    return await client.post("/api/v1/auth/firebase", json={"id_token": "fake-token"})


async def test_new_user_created_and_jwt_works(client):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))

    resp = await post_token(client)
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == identity.email
    assert body["user"]["display_name"] == "Gina Google"

    me = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"}
    )
    assert me.status_code == 200
    assert me.json()["id"] == body["user"]["id"]


async def test_returning_user_gets_same_account(client):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))

    first = await post_token(client)
    second = await post_token(client)
    assert first.status_code == 200 and second.status_code == 200
    assert first.json()["user"]["id"] == second.json()["user"]["id"]


async def test_display_name_falls_back_to_email_local_part(client):
    identity = make_identity(name=None, email=f"fallback{uuid.uuid4().hex[:8]}@example.com")
    use_verifier(FakeVerifier(identity))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["display_name"] == identity.email.split("@")[0]


async def test_invalid_token_is_401(client):
    use_verifier(FakeVerifier(error=HTTPException(status_code=401, detail="Invalid Firebase token")))
    resp = await post_token(client)
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid Firebase token"


async def test_unverified_email_is_403(client):
    use_verifier(FakeVerifier(make_identity(email_verified=False)))
    resp = await post_token(client)
    assert resp.status_code == 403
    assert resp.json()["detail"] == "Email not verified"


async def test_missing_email_is_403(client):
    use_verifier(FakeVerifier(make_identity(email=None)))
    resp = await post_token(client)
    assert resp.status_code == 403


async def test_email_collision_with_password_account_is_409(client):
    email = f"pw-{uuid.uuid4().hex[:10]}@example.com"
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "password123", "display_name": "Pat"},
    )
    assert reg.status_code == 201

    use_verifier(FakeVerifier(make_identity(email=email)))
    resp = await post_token(client)
    assert resp.status_code == 409
    assert resp.json()["detail"] == (
        "An account with this email already exists. Sign in with your password."
    )


async def test_firebase_not_configured_is_503(client, monkeypatch):
    monkeypatch.setattr(settings, "firebase_credentials_path", "")
    resp = await post_token(client)
    assert resp.status_code == 503
    assert resp.json()["detail"] == "Firebase sign-in is not configured"


async def test_password_login_for_google_only_user_is_401(client):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 200

    resp = await client.post(
        "/api/v1/auth/login", json={"email": identity.email, "password": "anything123"}
    )
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid email or password"


@pytest.mark.parametrize("body", [{}, {"id_token": ""}, {"id_token": "x" * 4097}])
async def test_bad_body_is_422(client, body):
    use_verifier(FakeVerifier(make_identity()))
    resp = await client.post("/api/v1/auth/firebase", json=body)
    assert resp.status_code == 422
