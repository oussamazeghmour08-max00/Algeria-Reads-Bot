from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.winner_award import WinnerAward
from app.services.analytics_service import AnalyticsService

BadgeCategory = Literal["reading", "streak", "progress", "competition", "special"]


@dataclass(frozen=True, slots=True)
class EarnedBadge:
    code: str
    icon: str
    title: str
    description: str
    category: BadgeCategory
    rarity: str


class BadgeService:
    """Returns earned badges only. Locked badges are deliberately hidden."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.analytics = AnalyticsService(session)

    async def get_earned_badges(self, telegram_id: int) -> list[EarnedBadge]:
        user = await self.session.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            raise ValueError("لم يتم العثور على المستخدم.")

        pages = await self.analytics.get_total_pages(telegram_id=telegram_id)
        readings = max(int(user.total_reading_days or 0), 0)
        xp = max(int(user.total_xp or 0), 0)
        streak = max(int(user.best_streak or 0), 0)
        award_rows = await self.session.execute(
            select(WinnerAward.period, WinnerAward.position, func.count(WinnerAward.id))
            .where(WinnerAward.user_id == user.id)
            .group_by(WinnerAward.period, WinnerAward.position)
        )
        awards = {(period, position): int(count) for period, position, count in award_rows.all()}
        top10_count = sum(awards.values())
        first_place_count = sum(count for (period, position), count in awards.items() if position == 1)
        weekly_first = awards.get(("weekly", 1), 0)
        monthly_first = awards.get(("monthly", 1), 0)

        definitions = (
            ("first_read", "🌱", "الخطوة الأولى", "أكملت أول قراءة.", "reading", "شائع", readings, 1),
            ("reader_10", "📚", "قارئ نشيط", "أكملت 10 قراءات.", "reading", "غير شائع", readings, 10),
            ("reader_50", "🏆", "قارئ محترف", "أكملت 50 قراءة.", "reading", "نادر", readings, 50),
            ("pages_100", "📖", "مئة صفحة", "قرأت 100 صفحة.", "reading", "شائع", pages, 100),
            ("pages_500", "📘", "خمسمئة صفحة", "قرأت 500 صفحة.", "reading", "غير شائع", pages, 500),
            ("pages_1000", "📙", "ألف صفحة", "قرأت 1000 صفحة.", "reading", "نادر", pages, 1000),
            ("pages_5000", "📚", "موسوعة القراءة", "قرأت 5000 صفحة.", "reading", "ملحمي", pages, 5000),
            ("streak_3", "🔥", "بداية ثابتة", "حافظت على سلسلة 3 أيام.", "streak", "شائع", streak, 3),
            ("streak_7", "🔥", "قارئ مثابر", "حافظت على سلسلة 7 أيام.", "streak", "غير شائع", streak, 7),
            ("streak_30", "👑", "سلسلة أسطورية", "حافظت على سلسلة 30 يومًا.", "streak", "ملحمي", streak, 30),
            ("streak_100", "💎", "لا يعرف الانقطاع", "حافظت على سلسلة 100 يوم.", "streak", "أسطوري", streak, 100),
            ("xp_100", "⭐", "بداية قوية", "جمعت 100 XP.", "progress", "شائع", xp, 100),
            ("xp_500", "🌟", "قارئ متميز", "جمعت 500 XP.", "progress", "غير شائع", xp, 500),
            ("xp_1000", "💎", "جامع النقاط", "جمعت 1000 XP.", "progress", "نادر", xp, 1000),
            ("xp_5000", "👑", "نخبة القراء", "جمعت 5000 XP.", "progress", "ملحمي", xp, 5000),
            ("top10_first", "🏅", "بين العشرة الأوائل", "دخلت قائمة أفضل 10 لأول مرة.", "competition", "غير شائع", top10_count, 1),
            ("podium_first", "🥇", "صاحب الصدارة", "حققت المركز الأول لأول مرة.", "competition", "نادر", first_place_count, 1),
            ("weekly_champion", "🏆", "بطل الأسبوع", "حققت المركز الأول أسبوعيًا.", "competition", "ملحمي", weekly_first, 1),
            ("monthly_champion", "👑", "بطل الشهر", "حققت المركز الأول شهريًا.", "competition", "أسطوري", monthly_first, 1),
        )
        return [
            EarnedBadge(code, icon, title, description, category, rarity)
            for code, icon, title, description, category, rarity, value, target in definitions
            if value >= target
        ]
