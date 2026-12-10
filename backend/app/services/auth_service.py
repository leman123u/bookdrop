from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.firebase import FirebaseIdentity
from app.core.security import verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def register(self, data: UserCreate) -> User:
        if await self.repo.get_by_email(data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        return await self.repo.create(data)

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.repo.get_by_email(email)
        if not user or not user.password_hash or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        return user

    async def sign_in_with_firebase(self, identity: FirebaseIdentity) -> User:
        # uid and email come only from the verified token.
        existing = await self.repo.get_by_firebase_uid(identity.uid)
        if existing:
            return existing

        if not identity.email or not identity.email_verified:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Email not verified",
            )

        collision = await self.repo.get_by_email(identity.email)
        if collision:
            raise self._email_conflict(collision)

        display_name = (identity.name or "").strip() or identity.email.split("@")[0]
        avatar_url = (
            identity.picture
            if identity.picture and identity.picture.startswith("https://")
            else None
        )
        try:
            return await self.repo.create_firebase_user(
                firebase_uid=identity.uid,
                email=identity.email,
                display_name=display_name[:100],
                avatar_url=avatar_url,
            )
        except IntegrityError:
            # A simultaneous first sign-in won the race for this uid or email.
            await self.repo.rollback()
            winner = await self.repo.get_by_firebase_uid(identity.uid)
            if winner:
                return winner
            raise self._email_conflict(await self.repo.get_by_email(identity.email))

    @staticmethod
    def _email_conflict(colliding: User | None) -> HTTPException:
        if colliding is not None and colliding.password_hash is None:
            detail = "An account with this email already exists."
        else:
            detail = "An account with this email already exists. Sign in with your password."
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
