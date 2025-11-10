from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Header
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.db.config import db_config

# Cache engines/sessionmakers per tenant to avoid recreating them on every request
_engine_cache: dict[Optional[str], tuple[object, async_sessionmaker]] = {}


def _get_sessionmaker_for_tenant(tenant: Optional[str]) -> async_sessionmaker:
    key = tenant or None
    if key in _engine_cache:
        return _engine_cache[key][1]

    db_config.set_tenant(tenant)

    url = db_config.primary_db_url()
    engine = create_async_engine(
        url,
        echo=settings.ENVIRONMENT == "development",
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=1800,
    )

    session_maker = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )

    _engine_cache[key] = (engine, session_maker)
    return session_maker


async def get_primary_db(x_tenant: Optional[str] = Header(default=None, alias="x-tenant")) -> AsyncGenerator[AsyncSession, None]:
    session_maker = _get_sessionmaker_for_tenant(x_tenant)
    async with session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

@asynccontextmanager
async def get_primary_db_session(x_tenant: Optional[str] = None) -> AsyncGenerator[AsyncSession, None]:
    session_maker = _get_sessionmaker_for_tenant(x_tenant)
    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
