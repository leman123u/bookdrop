from fastapi import APIRouter

from app.api.v1.routes.auth import router as auth_router
from app.api.v1.routes.books import router as books_router
from app.api.v1.routes.recommendations import router as recommendations_router
from app.api.v1.routes.reviews import router as reviews_router
from app.api.v1.routes.shelves import router as shelves_router
from app.api.v1.routes.users import router as users_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(books_router)
api_router.include_router(shelves_router)
api_router.include_router(reviews_router)
api_router.include_router(recommendations_router)
