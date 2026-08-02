from sqlalchemy.ext.asyncio import AsyncEngine

# مهم جداً: استيراد جميع الـ Models
from app.models import *
from app.database.base import Base


async def init_db(engine: AsyncEngine) -> None:
    """
    إنشاء جميع الجداول المعرفة في المشروع.
    """

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)