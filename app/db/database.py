"""Database connection and session management"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from app.core.config import settings
from typing import AsyncGenerator
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Create async engine based on database URL
# For SQLite, we need a special prefix and absolute paths
database_url = settings.database_url
if database_url.startswith("sqlite"):
    # Convert relative paths to absolute
    db_path = database_url.replace("sqlite:///./", "")
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), db_path)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    database_url = f"sqlite+aiosqlite:///{db_path}"

engine = create_async_engine(
    database_url,
    echo=settings.fastapi_env == "development",
    pool_pre_ping=True,
    poolclass=NullPool if "sqlite" in database_url else None,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injection for database sessions"""
    async with async_session_maker() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        from app.db.models import Base
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables initialized")


async def close_db():
    """Close database connections"""
    await engine.dispose()
    logger.info("Database connections closed")
