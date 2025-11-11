from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# 建立異步引擎
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True,
)

# 建立異步 session
AsyncSessionLocal = sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# 基底類別，所有 Model 都要繼承
Base = declarative_base()

async def get_db():
    """依賴注入：取得資料庫 Session"""
    async with AsyncSessionLocal() as session:
        yield session
