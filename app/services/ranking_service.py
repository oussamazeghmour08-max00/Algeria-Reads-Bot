from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.analytics_service import AnalyticsService, Period


class RankingService:
    def __init__(self, session: AsyncSession) -> None:
        self.analytics = AnalyticsService(session)

    async def user_rank(self, telegram_id: int, period: Period, today: date):
        return await self.analytics.get_user_rank(
            telegram_id=telegram_id, period=period, today=today
        )

    async def leaderboard(self, period: Period, today: date, limit: int = 10):
        return await self.analytics.get_leaderboard(period=period, today=today, limit=limit)
