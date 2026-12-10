import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.core.firebase import FirebaseIdentity, get_firebase_verifier
from app.core.rate_limit import limiter
from app.main import app
from app.models.user import User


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
        email=f"edge-{suffix}@example.com",
        email_verified=True,
        name="Edgar Edge",
        picture="https://lh3.googleusercontent.com/a/pic",
    )
    values.update(overrides)
    return FirebaseIdentity(**values)


async def post_token(client, token: str = "fake-token"):
    return await client.post("/api/v1/auth/firebase", json={"id_token": token})


async def get_row(db, email: str) -> User | None:
    res = await db.execute(select(User).where(User.email == email.lower()))
    return res.scalar_one_or_none()


async def test_db_row_has_uid_and_null_password_hash(client, db):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 200
    row = await get_row(db, identity.email)
    assert row.firebase_uid == identity.uid
    assert row.password_hash is None


async def test_token_email_is_stored_lowercased(client, db):
    suffix = uuid.uuid4().hex[:10]
    identity = make_identity(email=f"Mixed.{suffix}@Example.COM")
    use_verifier(FakeVerifier(identity))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == identity.email.lower()
    assert (await get_row(db, identity.email)).firebase_uid == identity.uid


async def test_uppercase_token_email_collides_with_password_account(client):
    suffix = uuid.uuid4().hex[:10]
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": f"case-{suffix}@example.com", "password": "password123", "display_name": "Pat"},
    )
    assert reg.status_code == 201
    use_verifier(FakeVerifier(make_identity(email=f"CASE-{suffix}@EXAMPLE.com")))
    resp = await post_token(client)
    assert resp.status_code == 409


async def test_no_account_linking_on_409(client, db):
    email = f"nolink-{uuid.uuid4().hex[:10]}@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "password123", "display_name": "Pat"},
    )
    identity = make_identity(email=email)
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 409
    row = await get_row(db, email)
    assert row.firebase_uid is None
    assert row.password_hash is not None


async def test_second_uid_with_existing_google_email_is_409(client, db):
    first = make_identity()
    use_verifier(FakeVerifier(first))
    assert (await post_token(client)).status_code == 200

    second = make_identity(email=first.email)
    use_verifier(FakeVerifier(second))
    resp = await post_token(client)
    assert resp.status_code == 409
    assert resp.json()["detail"] == "An account with this email already exists."
    assert (await get_row(db, first.email)).firebase_uid == first.uid


async def test_register_same_email_after_google_account_is_400(client):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 200
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": identity.email.upper(), "password": "password123", "display_name": "X"},
    )
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Email already registered"


async def test_unverified_email_creates_no_row(client, db):
    identity = make_identity(email_verified=False)
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 403
    assert await get_row(db, identity.email) is None


async def test_missing_email_creates_no_row(client, db):
    identity = make_identity(email=None)
    use_verifier(FakeVerifier(identity))
    assert (await post_token(client)).status_code == 403
    res = await db.execute(select(User).where(User.firebase_uid == identity.uid))
    assert res.scalar_one_or_none() is None


async def test_password_login_google_only_user_never_500_with_empty_password(client):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))
    await post_token(client)
    for pw in ["", " ", "x" * 5000]:
        resp = await client.post(
            "/api/v1/auth/login", json={"email": identity.email, "password": pw}
        )
        assert resp.status_code == 401


async def test_password_register_and_login_unchanged(client):
    email = f"pw-{uuid.uuid4().hex[:10]}@example.com"
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "password123", "display_name": "Pat"},
    )
    assert reg.status_code == 201
    ok = await client.post("/api/v1/auth/login", json={"email": email, "password": "password123"})
    assert ok.status_code == 200
    bad = await client.post("/api/v1/auth/login", json={"email": email, "password": "wrong-pass"})
    assert bad.status_code == 401


@pytest.mark.parametrize(
    "name",
    [None, "", "   ", "\t\n"],
)
async def test_blank_names_fall_back_to_email_local_part(client, name):
    suffix = uuid.uuid4().hex[:10]
    identity = make_identity(name=name, email=f"blank{suffix}@example.com")
    use_verifier(FakeVerifier(identity))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["display_name"] == f"blank{suffix}"


async def test_very_long_name_is_truncated_to_100(client):
    use_verifier(FakeVerifier(make_identity(name="N" * 500)))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["display_name"] == "N" * 100


async def test_unicode_and_html_name_stored_verbatim(client):
    name = "<script>alert(1)</script> Zoë 日本語 🎉"
    use_verifier(FakeVerifier(make_identity(name=name)))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["display_name"] == name


@pytest.mark.parametrize(
    "picture", ["http://example.com/a.png", "javascript:alert(1)", "data:image/png;base64,AAAA", "", None]
)
async def test_non_https_picture_is_dropped(client, picture):
    use_verifier(FakeVerifier(make_identity(picture=picture)))
    resp = await post_token(client)
    assert resp.status_code == 200
    assert resp.json()["user"]["avatar_url"] is None


async def test_https_picture_is_kept(client):
    use_verifier(FakeVerifier(make_identity(picture="https://example.com/a.png")))
    resp = await post_token(client)
    assert resp.json()["user"]["avatar_url"] == "https://example.com/a.png"


async def test_picture_scheme_must_be_https_slash_slash(client):
    use_verifier(FakeVerifier(make_identity(picture="https-evil.example/a.png")))
    resp = await post_token(client)
    assert resp.json()["user"]["avatar_url"] is None


@pytest.mark.parametrize("length,expected", [(0, 422), (1, 200), (4096, 200), (4097, 422)])
async def test_id_token_length_limits(client, length, expected):
    use_verifier(FakeVerifier(make_identity()))
    resp = await post_token(client, "x" * length)
    assert resp.status_code == expected


async def test_id_token_wrong_type_is_422(client):
    use_verifier(FakeVerifier(make_identity()))
    for body in [{"id_token": 123}, {"id_token": None}, {"id_token": ["a"]}]:
        assert (await client.post("/api/v1/auth/firebase", json=body)).status_code == 422


async def test_body_uid_and_email_are_ignored(client, db):
    identity = make_identity()
    use_verifier(FakeVerifier(identity))
    resp = await client.post(
        "/api/v1/auth/firebase",
        json={"id_token": "t", "email": "attacker@example.com", "uid": "evil", "email_verified": True},
    )
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == identity.email
    assert await get_row(db, "attacker@example.com") is None


async def test_firebase_endpoint_rate_limit_triggers_after_10(client):
    limiter.reset()
    limiter.enabled = True
    try:
        use_verifier(FakeVerifier(make_identity()))
        codes = [(await post_token(client)).status_code for _ in range(11)]
    finally:
        limiter.enabled = False
        limiter.reset()
    assert codes[:10] == [200] * 10
    assert codes[10] == 429


async def test_firebase_error_503_unavailable_passes_through(client):
    use_verifier(
        FakeVerifier(error=HTTPException(status_code=503, detail="Firebase sign-in is temporarily unavailable"))
    )
    resp = await post_token(client)
    assert resp.status_code == 503
