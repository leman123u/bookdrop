from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.recommendation import RecommendationSessionCreate, RecommendationSessionRead
from app.services.recommendation_service import generate_recommendations, get_active_session

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("/sessions", response_model=RecommendationSessionRead, status_code=201)
async def create_recommendation_session(
    body: RecommendationSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await generate_recommendations(current_user.id, body.mood_prompt, db)
    return session


@router.get("/sessions/active", response_model=RecommendationSessionRead | None)
async def get_active_recommendation_session(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await get_active_session(current_user.id, db)
