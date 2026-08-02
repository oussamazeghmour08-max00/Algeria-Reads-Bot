from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reading_log import ReadingLog
from app.models.user import User
from app.repositories.daily_post_repository import DailyPostRepository
from app.repositories.reading_log_repository import ReadingLogRepository
from app.repositories.user_repository import UserRepository
from app.services.progress_service import ProgressService
from app.utils.time import get_now, get_today, is_late_completion



@dataclass(slots=True)
class ReadingCompletionResult:
    reading_log: ReadingLog
    user: User
    xp_earned: int
    previous_level: int
    new_level: int
    level_up: bool
    already_completed: bool = False
    challenge_completed_days: int = 0
    challenge_available_days: int = 0
    new_achievements: tuple[str, ...] = ()


class ReadingLogService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = ReadingLogRepository(session)
        self.user_repository = UserRepository(session)
        self.daily_post_repository = DailyPostRepository(session)

    async def has_completed_post(
        self,
        *,
        telegram_id: int,
        daily_post_id: int,
    ) -> bool:
        user = await self.user_repository.get_by_telegram_id(telegram_id)
        if user is None:
            return False

        existing_log = await self.repository.get_user_post_log(
            user_id=user.id,
            daily_post_id=daily_post_id,
        )
        return existing_log is not None


    async def get_missing_days(
        self,
        *,
        telegram_id: int,
        challenge_id: int,
    ):
        now = get_now()
        today = now.date()

        user = await self.user_repository.get_by_telegram_id(telegram_id)
        if user is None:
            raise ValueError("لم يتم تسجيلك بعد. أرسل /start أولًا.")

        return await self.repository.get_missing_posts(
            user_id=user.id,
            challenge_id=challenge_id,
            before_date=today,
        )

    async def count_completed_challenge_days(
        self,
        *,
        telegram_id: int,
        challenge_id: int,
    ) -> int:
        user = await self.user_repository.get_by_telegram_id(telegram_id)
        if user is None:
            return 0
        return await self.repository.count_completed_challenge_days(
            user_id=user.id,
            challenge_id=challenge_id,
        )

    async def complete_reading(
        self,
        *,
        telegram_id: int,
        daily_post_id: int,
        telegram_message_id: int | None = None,
    ) -> ReadingCompletionResult:
        now = get_now()
        today = now.date()

        user = await self.user_repository.get_by_telegram_id(telegram_id)
        if user is None:
            raise ValueError("لم يتم تسجيلك بعد. أرسل /start أولًا.")

        post = await self.daily_post_repository.get_by_id(daily_post_id)
        if post is None:
            raise ValueError("منشور القراءة غير موجود.")
        if not post.is_published:
            raise ValueError("منشور القراءة لم يُنشر بعد.")
        if not post.is_open:
            raise ValueError("انتهى وقت تسجيل قراءة هذا المنشور.")
        if post.reading_date > today:
            raise ValueError("لا يمكن تسجيل قراءة يوم قادم.")

        existing_log = await self.repository.get_user_post_log(
            user_id=user.id,
            daily_post_id=post.id,
        )
        if existing_log is not None:
            return self._already_completed_result(existing_log, user)

        previous_log = await self.repository.get_latest_reading_before(
            user_id=user.id,
            reading_date=post.reading_date,
        )
        already_read_on_date = await self.repository.has_reading_on_date(
            user_id=user.id,
            reading_date=post.reading_date,
        )

        base_xp = max(int(post.xp_reward), 0)
        # The scheduled day is on time from 00:00 through 23:59:59
        # in the configured timezone. At 00:00 of the next day it is late.
        is_late = is_late_completion(post.reading_date, now)

        if is_late and base_xp > 0:
            xp_earned = max(base_xp // 2, 1)
        else:
            xp_earned = base_xp

        previous_level = ProgressService.calculate_level(user.total_xp)
        previous_total_xp = max(int(user.total_xp), 0)
        previous_total_days = max(int(user.total_reading_days), 0)
        previous_best_streak = max(int(user.best_streak), 0)

        try:
            reading_log = await self.repository.create(
                user_id=user.id,
                challenge_id=post.challenge_id,
                daily_post_id=post.id,
                reading_date=post.reading_date,
                xp_earned=xp_earned,
                is_late=is_late,
                telegram_message_id=telegram_message_id,
            )

            user.total_xp = max(int(user.total_xp), 0) + xp_earned

            if not already_read_on_date:
                user.total_reading_days = (
                    max(int(user.total_reading_days), 0) + 1
                )

            if post.reading_date == today and not already_read_on_date:
                if (
                    previous_log is not None
                    and previous_log.reading_date == today - timedelta(days=1)
                ):
                    user.current_streak = (
                        max(int(user.current_streak), 0) + 1
                    )
                else:
                    user.current_streak = 1

                user.best_streak = max(
                    max(int(user.best_streak), 0),
                    int(user.current_streak),
                )

            user.level = ProgressService.calculate_level(user.total_xp)
            user.last_seen_at = datetime.utcnow()
            user.updated_at = datetime.utcnow()

            await self.session.commit()
            await self.session.refresh(reading_log)
            await self.session.refresh(user)

        except IntegrityError:
            await self.session.rollback()

            refreshed_user = await self.user_repository.get_by_telegram_id(
                telegram_id
            )
            if refreshed_user is None:
                raise ValueError("تعذر العثور على المستخدم.")

            existing_log = await self.repository.get_user_post_log(
                user_id=refreshed_user.id,
                daily_post_id=post.id,
            )
            if existing_log is None:
                raise

            return self._already_completed_result(
                existing_log,
                refreshed_user,
            )

        challenge_completed_days = (
            await self.repository.count_completed_challenge_days(
                user_id=user.id,
                challenge_id=post.challenge_id,
            )
        )
        challenge_available_days = (
            await self.repository.count_available_challenge_days(
                challenge_id=post.challenge_id,
                through_date=today,
            )
        )

        new_achievements: list[str] = []
        if previous_total_days < 1 <= int(user.total_reading_days):
            new_achievements.append("الخطوة الأولى")
        if previous_best_streak < 7 <= int(user.best_streak):
            new_achievements.append("قارئ مثابر")
        if previous_total_xp < 100 <= int(user.total_xp):
            new_achievements.append("بداية قوية")
        if previous_total_xp < 500 <= int(user.total_xp):
            new_achievements.append("قارئ متميز")
        if previous_total_days < 30 <= int(user.total_reading_days):
            new_achievements.append("رفيق الكتاب")

        return ReadingCompletionResult(
            reading_log=reading_log,
            user=user,
            xp_earned=xp_earned,
            previous_level=previous_level,
            new_level=user.level,
            level_up=user.level > previous_level,
            already_completed=False,
            challenge_completed_days=challenge_completed_days,
            challenge_available_days=challenge_available_days,
            new_achievements=tuple(new_achievements),
        )

    @staticmethod
    def calculate_level(total_xp: int) -> int:
        """Backward-compatible wrapper around the central progress engine."""
        return ProgressService.calculate_level(total_xp)

    @staticmethod
    def _already_completed_result(
        reading_log: ReadingLog,
        user: User,
    ) -> ReadingCompletionResult:
        current_level = ProgressService.calculate_level(user.total_xp)
        return ReadingCompletionResult(
            reading_log=reading_log,
            user=user,
            xp_earned=reading_log.xp_earned,
            previous_level=current_level,
            new_level=current_level,
            level_up=False,
            already_completed=True,
        )