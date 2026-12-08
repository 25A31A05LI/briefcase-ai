"""
Database engine and session factory (Neon serverless Postgres, async).

Senior detail: connections are created per-session, pooled lightly,
and the engine is a module-level singleton (created once, reused).
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(
    settings.database_url,
    echo=False,          # set True temporarily to debug raw SQL
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,  # drops dead connections before use (Neon idles!)
)

SessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Declarative base all ORM models inherit from."""


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yields a session, always closes it."""
    async with SessionFactory() as session:
        yield session


async def init_db() -> None:
    """Create all tables. Called once at app startup (lifespan)."""
    from app.db import models  # noqa: F401 — ensures tables are registered

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)