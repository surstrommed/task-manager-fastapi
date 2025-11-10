from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# async engine
engine = create_async_engine(settings.DATABASE_URL, echo=True, future=True)

# async session factory
async_session_maker = sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

# Dependency for FastAPI DI
async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        yield session
