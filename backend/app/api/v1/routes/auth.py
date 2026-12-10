from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.firebase import FirebaseVerifier, get_firebase_verifier
from app.core.rate_limit import limiter
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.auth import FirebaseSignInRequest, LoginRequest, Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
@limiter.limit("10/minute")
async def register(request: Request, data: UserCreate, db: AsyncSession = Depends(get_db)):
    return await AuthService(db).register(data)


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(request: Request, data: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await AuthService(db).authenticate(data.email, data.password)
    return Token(
        access_token=create_access_token(str(user.id)),
        token_type="bearer",
        user=user,
    )


@router.post("/firebase", response_model=Token)
@limiter.limit("10/minute")
async def firebase_sign_in(
    request: Request,
    data: FirebaseSignInRequest,
    db: AsyncSession = Depends(get_db),
    verifier: FirebaseVerifier = Depends(get_firebase_verifier),
):
    identity = await verifier.verify(data.id_token)
    user = await AuthService(db).sign_in_with_firebase(identity)
    return Token(
        access_token=create_access_token(str(user.id)),
        token_type="bearer",
        user=user,
    )


@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user
