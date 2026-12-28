from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from .config import settings

# Async engine with connection pooling
engine: AsyncEngine = create_async_engine(
    settings.POSTGRES_DSN,
    echo=False,
    pool_size=20,
    max_overflow=0,
    future=True,
)

# Session factory
async_session_factory = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

async def get_db() -> AsyncSession:
    """Dependency to get a DB session."""
    async with async_session_factory() as session:
        yield session
