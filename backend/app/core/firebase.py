import logging
from dataclasses import dataclass

import firebase_admin
from fastapi import HTTPException, status
from firebase_admin import auth, credentials, exceptions
from google.auth import exceptions as google_exceptions
from starlette.concurrency import run_in_threadpool

from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FirebaseIdentity:
    uid: str
    email: str | None
    email_verified: bool
    name: str | None
    picture: str | None


# The SDK raises a plain ValueError with this text when no project ID is configured.
_PROJECT_ID_ERROR = "Failed to ascertain project ID"


class FirebaseNotConfigured(Exception):
    """The credential file or Firebase app could not be set up."""


def _get_app() -> firebase_admin.App:
    """Create the Firebase app on first use. Nothing runs at import time."""
    try:
        return firebase_admin.get_app()
    except ValueError:
        pass
    try:
        cred = credentials.Certificate(settings.firebase_credentials_path)
        options = {"projectId": settings.firebase_project_id} if settings.firebase_project_id else None
        return firebase_admin.initialize_app(cred, options)
    except Exception as exc:
        try:
            # Another request may have created the app first.
            return firebase_admin.get_app()
        except ValueError:
            pass
        # Log only the exception type: messages can echo credential file contents.
        logger.error("Firebase credentials/app setup failed: %s", type(exc).__name__)
        raise FirebaseNotConfigured from exc


def _verify_sync(id_token: str) -> dict:
    return auth.verify_id_token(id_token, app=_get_app(), check_revoked=True)


class FirebaseVerifier:
    async def verify(self, id_token: str) -> FirebaseIdentity:
        try:
            claims = await run_in_threadpool(_verify_sync, id_token)
        except FirebaseNotConfigured:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase sign-in is not configured",
            )
        except google_exceptions.RefreshError as exc:
            # Service-account key deleted/revoked or clock skew: a server misconfiguration.
            # Log only the type: the message can echo credential details.
            logger.error("Firebase service-account token refresh failed: %s", type(exc).__name__)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase sign-in is not configured",
            )
        except google_exceptions.TransportError as exc:
            # oauth2.googleapis.com unreachable while check_revoked fetches the user.
            logger.warning("Firebase OAuth transport failed: %s", type(exc).__name__)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase sign-in is temporarily unavailable",
            )
        except (
            auth.InvalidIdTokenError,  # also Expired and Revoked
            auth.UserDisabledError,
            auth.UserNotFoundError,  # user deleted in Firebase (check_revoked)
            ValueError,
        ) as exc:
            if isinstance(exc, ValueError) and _PROJECT_ID_ERROR in str(exc):
                logger.error("Firebase project ID could not be determined")
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Firebase sign-in is not configured",
                )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Firebase token",
            )
        except exceptions.FirebaseError as exc:
            # CertificateFetchError, UnavailableError and any other SDK failure.
            logger.warning("Firebase verification unavailable: %s", type(exc).__name__)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase sign-in is temporarily unavailable",
            )
        uid = claims.get("uid") or claims.get("sub")
        if not uid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Firebase token",
            )
        return FirebaseIdentity(
            uid=uid,
            email=claims.get("email"),
            email_verified=claims.get("email_verified") is True,
            name=claims.get("name"),
            picture=claims.get("picture"),
        )


def get_firebase_verifier() -> FirebaseVerifier:
    if not settings.firebase_credentials_path:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase sign-in is not configured",
        )
    return FirebaseVerifier()
