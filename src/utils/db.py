from collections.abc import AsyncGenerator
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import AsyncSession,async_sessionmaker,create_async_engine
from src.utils.settings import settings

engine=create_async_engine(url=settings.DB_CONNECTION,echo=True)

class Base(DeclarativeBase):
    pass

AsyncLocalSession=async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)

async def get_db()->AsyncGenerator[AsyncSession,None]:

     session= AsyncLocalSession()

     try:
        yield session

     finally:
        await session.close()




