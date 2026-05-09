from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# psycopg3 async driver: postgresql+psycopg_async://
_async_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql+psycopg_async://")
if not _async_url.startswith("postgresql+psycopg"):
    _async_url = _async_url.replace("postgresql://", "postgresql+psycopg_async://")

engine = create_async_engine(_async_url, pool_size=20, max_overflow=0)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
