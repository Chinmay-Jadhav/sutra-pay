from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from ..core.config import Config

engine = create_async_engine(
    url=Config.DATABASE_URL,
    echo = True,
    # future = True
    )

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
    )

@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None] :
    session = AsyncSessionLocal()

    try : 
        yield session
    
    except Exception :
        await session.rollback()
        raise

    finally :
        await session.close()

