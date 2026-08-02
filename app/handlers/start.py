from datetime import date, datetime
from html import escape
from typing import Any

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from app.database.session import AsyncSessionLocal
from app.dashboard.cache import dashboard_cache
from app.dashboard.keyboards import DashboardKeyboard
from app.dashboard.renderer import DashboardRenderer
from app.dashboard.service import DashboardService
from app.keyboards.user import (
    back_to_main_menu_keyboard,
    back_to_profile_keyboard,
    current_challenge_keyboard,
    main_menu_keyboard,
    missing_day_details_keyboard,
    missing_days_keyboard,
    profile_keyboard,
    leaderboard_period_keyboard,
    statistics_period_keyboard,
)
from app.services.challenge_service import ChallengeService
from app.services.analytics_service import AnalyticsService, Period
from app.services.achievement_service import AchievementService
from app.services.badge_service import BadgeService
from app.services.level_service import LevelService
from app.services.profile_service import ProfileService
from app.services.daily_post_service import DailyPostService
from app.services.reading_log_service import ReadingLogService
from app.services.notification_service import NotificationService
from app.services.progress_service import ProgressService
from app.services.user_service import UserService
from app.utils.time import get_today
from app.services.telegram_service import safe_answer, safe_edit


router = Router()


async def _build_dashboard(
    telegram_id: int,
    *,
    created: bool = False,
    force_refresh: bool = False,
):
    async with AsyncSessionLocal() as session:
        snapshot = await DashboardService(session).build_cached(
            telegram_id=telegram_id,
            force_refresh=force_refresh,
        )
    return (
        DashboardRenderer.render(snapshot, created=created),
        DashboardKeyboard.build(snapshot),
    )


async def _edit_message_safely(message: Any, text: str, reply_markup: Any) -> None:
    await safe_edit(message, text, reply_markup=reply_markup)



def main_menu_text(
    full_name: str,
    created: bool,
) -> str:
    welcome_text = (
        "يسعدنا انضمامك إلى مجتمع القراء."
        if created
        else "يسعدنا رؤيتك من جديد."
    )

    return (
        "🇩🇿 <b>الجزائر تقرأ</b>\n\n"
        f"مرحبًا يا <b>{full_name}</b> 👋\n"
        f"{welcome_text}\n\n"
        "📚 اقرأ كل يوم\n"
        "🏆 اجمع النقاط\n"
        "🔥 حافظ على سلسلة القراءة\n"
        "🥇 نافس القراء\n\n"
        "اختر ما تريد القيام به:"
    )


def build_progress_bar(
    current: int,
    target: int,
    slots: int = 10,
) -> str:
    if slots <= 0:
        return ""

    if target <= 0:
        return "░" * slots

    ratio = current / target
    ratio = min(max(ratio, 0), 1)

    filled_slots = int(ratio * slots)

    return (
        "█" * filled_slots
        + "░" * (slots - filled_slots)
    )


def profile_text(profile: Any) -> str:
    user = profile.user
    progress = profile.progress
    progress_bar = build_progress_bar(
        current=progress.current_level_xp,
        target=progress.level_span_xp,
    )
    username = f"@{user.username}" if user.username else "غير متوفر"
    rank_text = f"#{profile.weekly_rank}" if profile.weekly_rank is not None else "غير مصنف"
    recent_badges = " ".join(b.icon for b in profile.badges[-3:]) or "لا توجد أوسمة بعد"
    if progress.next_level_xp is None:
        progress_section = "<code>██████████</code>  <b>100%</b>\nبلغت أعلى مستوى متاح 🎉"
    else:
        progress_section = (
            f"<code>{progress_bar}</code>  <b>{progress.progress_percent}%</b>\n"
            f"<b>{progress.current_level_xp} / {progress.level_span_xp} XP</b>\n"
            f"متبقٍ <b>{progress.remaining_xp} XP</b> للمستوى التالي"
        )
    return (
        "━━━━━━━━━━━━━━━━━━\n"
        "👤 <b>بطاقة القارئ</b>\n\n"
        f"<b>{escape(user.full_name)}</b>\n"
        f"{username}\n\n"
        f"{progress.display_title}\n"
        f"⭐ المستوى <b>{progress.level}</b>\n"
        f"🏆 <b>{progress.total_xp} XP</b>\n\n"
        f"{progress_section}\n\n"
        f"🔥 السلسلة الحالية: <b>{user.current_streak}</b> يومًا\n"
        f"👑 أفضل سلسلة: <b>{user.best_streak}</b> يومًا\n"
        f"📖 إجمالي الصفحات: <b>{profile.total_pages}</b>\n"
        f"📅 أيام القراءة: <b>{profile.active_days}</b>\n"
        f"🏆 ترتيب الأسبوع: <b>{rank_text}</b>\n"
        f"⚡ نقاط الأسبوع: <b>{profile.weekly_score}</b>\n\n"
        f"🏅 آخر الأوسمة: {recent_badges}\n"
        "━━━━━━━━━━━━━━━━━━"
    )

def reader_journey_text(user: Any) -> str:
    progress = ProgressService.get_progress(user.total_xp)
    next_stage, remaining = LevelService.next_stage(user.total_xp)
    lines = [
        "🗺️ <b>رحلة القارئ</b>",
        "",
        f"موقعك الحالي: {progress.display_title}",
        f"المستوى: <b>{progress.level}</b>",
        "",
        *ProgressService.journey_lines(progress.level),
    ]
    if next_stage is None:
        lines.extend(["", "🎉 وصلت إلى آخر مرحلة في رحلة القارئ."])
    else:
        lines.extend([
            "",
            f"المرحلة القادمة: {next_stage.icon} <b>{next_stage.title}</b>",
            f"يتبقى <b>{remaining} XP</b> لفتحها.",
        ])
    return "\n".join(lines)

def achievements_text(badges: list[Any]) -> str:
    lines = ["🏅 <b>أوسمتي</b>", ""]
    if not badges:
        return "\n".join(lines + [
            "لم تحصل على أي وسام بعد.",
            "الأوسمة غير المكتسبة مخفية حتى تحقق شروطها.",
        ])
    category_names = {
        "reading": "📚 القراءة",
        "streak": "🔥 الاستمرارية",
        "progress": "⭐ التقدم",
        "competition": "🏆 المنافسة",
        "special": "🌟 الإنجازات الخاصة",
    }
    grouped: dict[str, list[Any]] = {}
    for badge in badges:
        grouped.setdefault(badge.category, []).append(badge)
    lines.append(f"حصلت على <b>{len(badges)}</b> وسامًا مكتسبًا فقط.")
    for category, items in grouped.items():
        lines.extend(["", f"<b>{category_names.get(category, category)}</b>"])
        for badge in items:
            lines.append(f"{badge.icon} <b>{escape(badge.title)}</b> — {escape(badge.rarity)}")
            lines.append(f"   {escape(badge.description)}")
    return "\n".join(lines)


def achievement_hall_text(hall: Any) -> str:
    rank = f"#{hall.best_rank}" if hall.best_rank is not None else "لا يوجد بعد"
    first = hall.first_reading_date.strftime("%Y-%m-%d") if hall.first_reading_date else "لم تبدأ بعد"
    rarest = escape(hall.rarest_badge) if hall.rarest_badge else "لا يوجد بعد"
    return (
        "🏆 <b>قاعة الإنجازات</b>\n\n"
        f"🥇 أفضل ترتيب حالي: <b>{rank}</b>\n"
        f"🔥 أطول سلسلة: <b>{hall.longest_streak}</b> يومًا\n"
        f"📖 أكبر قراءة في يوم: <b>{hall.max_pages_day}</b> صفحة\n"
        f"📅 أول قراءة: <b>{first}</b>\n"
        f"🏅 عدد الأوسمة: <b>{hall.badge_count}</b>\n"
        f"💎 أندر وسام: <b>{rarest}</b>\n"
        f"👑 مرات الصدارة الحالية: <b>{hall.top_finishes}</b>"
    )

def activity_text(user: Any) -> str:
    if user.total_reading_days == 0:
        status_text = (
            "لم تسجل أي قراءة بعد.\n"
            "ابدأ مع أول منشور يومي في التحدي."
        )
    elif user.current_streak > 0:
        status_text = (
            "أنت نشط حاليًا.\n"
            "واصل القراءة للحفاظ على سلسلتك."
        )
    else:
        status_text = (
            "لديك قراءات سابقة.\n"
            "أكمل قراءة اليوم لبدء سلسلة جديدة."
        )

    return (
        "📈 <b>نشاطك</b>\n\n"
        "📖 <b>أيام القراءة</b>\n"
        f"<b>{user.total_reading_days}</b> يومًا\n\n"
        "🔥 <b>السلسلة الحالية</b>\n"
        f"<b>{user.current_streak}</b> يومًا\n\n"
        "🏆 <b>أفضل سلسلة</b>\n"
        f"<b>{user.best_streak}</b> يومًا\n\n"
        "⭐ <b>مجموع النقاط</b>\n"
        f"<b>{user.total_xp} XP</b>\n\n"
        "💡 <b>حالتك</b>\n"
        f"{status_text}"
    )


def statistics_text(
    user: Any,
    period: str,
    stats: Any,
    rank: int | None,
    total_pages: int,
) -> str:
    period_names = {
        "daily": "اليوم",
        "weekly": "هذا الأسبوع",
        "monthly": "هذا الشهر",
    }
    rank_text = f"#{rank}" if rank is not None else "غير مصنف بعد"
    return (
        "📊 <b>إحصائياتك</b>\n\n"
        f"🗓 <b>{period_names.get(period, 'الفترة')}</b>\n"
        f"✅ القراءات المكتملة: <b>{stats.readings}</b>\n"
        f"📖 الصفحات المقروءة: <b>{stats.pages}</b>\n"
        f"⭐ النقاط المكتسبة: <b>{stats.xp} XP</b>\n"
        f"⚡ نقاط التفاعل: <b>{stats.score}</b>\n"
        f"🏆 ترتيبك: <b>{rank_text}</b>\n\n"
        "📚 <b>الإجمالي</b>\n"
        f"أيام القراءة: <b>{user.total_reading_days}</b>\n"
        f"إجمالي الصفحات: <b>{total_pages}</b>\n"
        f"إجمالي XP: <b>{user.total_xp}</b>\n"
        f"🔥 السلسلة الحالية: <b>{user.current_streak}</b> يومًا\n"
        f"🏅 أفضل سلسلة: <b>{user.best_streak}</b> يومًا"
    )


def leaderboard_text(
    period: str,
    entries: list[Any],
    user_rank: int | None,
    user_stats: Any,
) -> str:
    titles = {
        "daily": "متصدرو اليوم",
        "weekly": "متصدرو الأسبوع",
        "monthly": "متصدرو الشهر",
    }
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    lines = [f"🏆 <b>{titles.get(period, 'لوحة الصدارة')}</b>", ""]
    if not entries:
        lines.extend(["لا توجد قراءات مسجلة في هذه الفترة بعد.", ""])
    else:
        for entry in entries:
            marker = medals.get(entry.position, f"{entry.position}️⃣")
            name = escape(entry.full_name)
            lines.append(
                f"{marker} <b>{name}</b> — {entry.score} نقطة\n"
                f"   {entry.title_icon} {escape(entry.title)} • المستوى {entry.level} "
                f"• {entry.readings} قراءة • {entry.pages} صفحة"
            )
        lines.append("")
    rank_text = f"#{user_rank}" if user_rank is not None else "غير مصنف بعد"
    lines.extend([
        f"📍 ترتيبك: <b>{rank_text}</b>",
        f"⚡ نقاط تفاعلك: <b>{user_stats.score}</b>",
        "",
        "يُحسب الترتيب من XP، عدد القراءات، وعدد الصفحات.",
    ])
    return "\n".join(lines)



async def get_registered_user(
    telegram_id: int,
) -> Any | None:
    async with AsyncSessionLocal() as session:
        service = UserService(session)

        return await service.get_user_by_telegram_id(
            telegram_id=telegram_id,
        )


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    if message.from_user is None:
        return

    async with AsyncSessionLocal() as session:
        service = UserService(session)

        user, created = await service.register_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
        )

    dashboard_text, keyboard = await _build_dashboard(
        message.from_user.id,
        created=created,
    )
    await message.answer(dashboard_text, reply_markup=keyboard)


@router.message(Command("profile"))
async def profile_handler(message: Message) -> None:
    if message.from_user is None:
        return

    user = await get_registered_user(
        telegram_id=message.from_user.id,
    )

    if user is None:
        await message.answer(
            "⚠️ لم يتم تسجيلك بعد.\n"
            "أرسل /start أولًا."
        )
        return

    async with AsyncSessionLocal() as session:
        profile = await ProfileService(session).get_profile(
            telegram_id=message.from_user.id, today=get_today()
        )
    await message.answer(
        profile_text(profile),
        reply_markup=profile_keyboard(),
    )


@router.callback_query(F.data == "user:home")
async def user_home_callback(
    callback: CallbackQuery,
) -> None:
    user = await get_registered_user(
        telegram_id=callback.from_user.id,
    )

    if user is None:
        await NotificationService.warning(
            callback,
            "أرسل /start أولًا",
        )
        return

    dashboard_text, keyboard = await _build_dashboard(
        callback.from_user.id,
        force_refresh=True,
    )
    if callback.message is not None:
        await _edit_message_safely(
            callback.message,
            dashboard_text,
            keyboard,
        )

    await safe_answer(callback)


@router.callback_query(F.data == "user:profile")
async def user_profile_callback(
    callback: CallbackQuery,
) -> None:
    async with AsyncSessionLocal() as session:
        try:
            profile = await ProfileService(session).get_profile(
                telegram_id=callback.from_user.id, today=get_today()
            )
        except ValueError:
            await NotificationService.warning(callback, "أرسل /start أولًا")
            return

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                profile_text(profile),
                reply_markup=profile_keyboard(),
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise

            await NotificationService.info(
                callback,
                "بياناتك محدثة بالفعل",
            )
            return

    await NotificationService.success(
        callback,
        "تم تحديث ملفك الشخصي",
    )


@router.callback_query(F.data == "user:achievements")
async def user_achievements_callback(
    callback: CallbackQuery,
) -> None:
    async with AsyncSessionLocal() as session:
        service = BadgeService(session)
        try:
            badges = await service.get_earned_badges(
                callback.from_user.id,
            )
        except ValueError as error:
            await NotificationService.warning(callback, str(error))
            return

    if callback.message is not None:
        await callback.message.edit_text(
            achievements_text(badges),
            reply_markup=back_to_profile_keyboard(),
        )

    await safe_answer(callback)


@router.callback_query(F.data == "user:achievement_hall")
async def user_achievement_hall_callback(callback: CallbackQuery) -> None:
    async with AsyncSessionLocal() as session:
        try:
            hall = await AchievementService(session).get_hall(
                callback.from_user.id, get_today()
            )
        except ValueError as error:
            await NotificationService.warning(callback, str(error))
            return
    if callback.message is not None:
        await callback.message.edit_text(
            achievement_hall_text(hall), reply_markup=back_to_profile_keyboard()
        )
    await safe_answer(callback)


@router.callback_query(F.data == "user:journey")
async def user_journey_callback(callback: CallbackQuery) -> None:
    user = await get_registered_user(telegram_id=callback.from_user.id)
    if user is None:
        await NotificationService.warning(callback, "أرسل /start أولًا")
        return
    if callback.message is not None:
        await callback.message.edit_text(
            reader_journey_text(user),
            reply_markup=back_to_profile_keyboard(),
        )
    await safe_answer(callback)


@router.callback_query(F.data == "user:activity")
async def user_activity_callback(
    callback: CallbackQuery,
) -> None:
    user = await get_registered_user(
        telegram_id=callback.from_user.id,
    )

    if user is None:
        await NotificationService.warning(
            callback,
            "أرسل /start أولًا",
        )
        return

    if callback.message is not None:
        await callback.message.edit_text(
            activity_text(user),
            reply_markup=back_to_profile_keyboard(),
        )

    await safe_answer(callback)


@router.callback_query(F.data == "user:statistics")
@router.callback_query(F.data.startswith("user:statistics:"))
async def user_statistics_callback(
    callback: CallbackQuery,
) -> None:
    data = callback.data or "user:statistics:weekly"
    period = data.rsplit(":", 1)[-1] if data.count(":") >= 2 else "weekly"
    if period not in {"daily", "weekly", "monthly"}:
        period = "weekly"

    async with AsyncSessionLocal() as session:
        user = await UserService(session).get_user_by_telegram_id(
            callback.from_user.id
        )
        if user is None:
            await NotificationService.warning(callback, "أرسل /start أولًا")
            return
        analytics = AnalyticsService(session)
        rank, stats = await analytics.get_user_rank(
            telegram_id=callback.from_user.id,
            period=period,
            today=get_today(),
        )
        total_pages = await analytics.get_total_pages(
            telegram_id=callback.from_user.id
        )

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                statistics_text(user, period, stats, rank, total_pages),
                reply_markup=statistics_period_keyboard(period),
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise
    await safe_answer(callback)


@router.callback_query(F.data == "user:settings")
async def user_settings_callback(
    callback: CallbackQuery,
) -> None:
    user = await get_registered_user(
        telegram_id=callback.from_user.id,
    )

    if user is None:
        await NotificationService.warning(
            callback,
            "أرسل /start أولًا",
        )
        return

    text = (
        "⚙️ <b>الإعدادات</b>\n\n"
        "🔔 <b>التذكيرات اليومية</b>\n"
        "قريبًا ستتمكن من اختيار وقت التذكير.\n\n"
        "🌐 <b>اللغة</b>\n"
        "العربية 🇩🇿\n\n"
        "🕒 <b>المنطقة الزمنية</b>\n"
        "الجزائر — UTC+1\n\n"
        "📢 <b>الإشعارات</b>\n"
        "سيتم إضافة التحكم بها في مرحلة لاحقة."
    )

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                text,
                reply_markup=back_to_profile_keyboard(),
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise

    await safe_answer(callback)


def build_message_url(
    chat_id: int | None,
    message_id: int | None,
) -> str | None:
    if chat_id is None or message_id is None:
        return None

    chat_id_text = str(chat_id)
    if not chat_id_text.startswith("-100"):
        return None

    internal_chat_id = chat_id_text[4:]
    return f"https://t.me/c/{internal_chat_id}/{message_id}"


def current_challenge_text(
    challenge: Any,
    post: Any,
    current_date: date,
    already_completed: bool,
) -> str:
    total_days = max(
        (challenge.end_date - challenge.start_date).days + 1,
        1,
    )
    current_day = (
        current_date - challenge.start_date
    ).days + 1
    current_day = max(1, min(current_day, total_days))

    progress_bar = build_progress_bar(
        current=current_day,
        target=total_days,
    )
    remaining_days = max(
        (challenge.end_date - current_date).days,
        0,
    )

    if post.pages_from is not None and post.pages_to is not None:
        pages_text = (
            f"من الصفحة <b>{post.pages_from}</b> "
            f"إلى الصفحة <b>{post.pages_to}</b>"
        )
    elif post.pages_from is not None:
        pages_text = f"ابدأ من الصفحة <b>{post.pages_from}</b>"
    elif post.pages_to is not None:
        pages_text = f"حتى الصفحة <b>{post.pages_to}</b>"
    else:
        pages_text = "راجع محتوى منشور اليوم."

    completion_text = (
        "✅ <b>تم تسجيل قراءتك لهذا اليوم</b>"
        if already_completed
        else "⏳ لم تسجل قراءة اليوم بعد."
    )

    question_text = ""
    if post.discussion_question:
        question_text = (
            "\n\n❓ <b>سؤال المناقشة</b>\n"
            f"{escape(post.discussion_question)}"
        )

    return (
        "📖 <b>التحدي الحالي</b>\n\n"
        f"📚 <b>{escape(challenge.title)}</b>\n"
        f"📅 اليوم <b>{current_day}</b> من <b>{total_days}</b>\n\n"
        f"<code>{progress_bar}</code>\n\n"
        f"📌 <b>{escape(post.title or 'قراءة اليوم')}</b>\n"
        f"{escape(post.content)}\n\n"
        "📄 <b>قراءة اليوم</b>\n"
        f"{pages_text}\n\n"
        "🏆 <b>المكافأة</b>\n"
        f"<b>+{max(int(post.xp_reward), 0)} XP</b>\n\n"
        "⏳ <b>المتبقي في التحدي</b>\n"
        f"<b>{remaining_days}</b> يومًا\n\n"
        f"{completion_text}"
        f"{question_text}"
    )


@router.callback_query(F.data == "user:challenge")
async def user_challenge_callback(
    callback: CallbackQuery,
) -> None:
    current_date = get_today()

    async with AsyncSessionLocal() as session:
        challenge_service = ChallengeService(session)
        daily_post_service = DailyPostService(session)
        reading_service = ReadingLogService(session)

        challenge = await challenge_service.get_current_challenge(
            current_date
        )

        if challenge is None:
            if callback.message is not None:
                await callback.message.edit_text(
                    "📖 <b>التحدي الحالي</b>\n\n"
                    "لا يوجد تحدٍ نشط في الوقت الحالي.\n\n"
                    "سيتم إعلامك عند انطلاق التحدي القادم.",
                    reply_markup=back_to_main_menu_keyboard(),
                )
            await safe_answer(callback)
            return

        post = await daily_post_service.get_post_by_date(
            challenge.id,
            current_date,
        )

        if post is None or not post.is_published:
            if callback.message is not None:
                await callback.message.edit_text(
                    "📖 <b>التحدي الحالي</b>\n\n"
                    f"📚 <b>{escape(challenge.title)}</b>\n\n"
                    "لم يتم نشر قراءة اليوم بعد.\n"
                    "عد لاحقًا للاطلاع عليها.",
                    reply_markup=back_to_main_menu_keyboard(),
                )
            await safe_answer(callback)
            return

        already_completed = await reading_service.has_completed_post(
            telegram_id=callback.from_user.id,
            daily_post_id=post.id,
        )
        missing_posts = await reading_service.get_missing_days(
            telegram_id=callback.from_user.id,
            challenge_id=challenge.id,
        )

        print("========== DEBUG ==========")
        print("Current date:", current_date)
        print("Challenge ID:", challenge.id)
        print("Telegram ID:", callback.from_user.id)
        print("Missing days:", len(missing_posts))

        for debug_post in missing_posts:
            print(
                f"Post {debug_post.id} | {debug_post.reading_date} | "
                f"published={debug_post.is_published} | "
                f"open={debug_post.is_open}"
            )

        print("===========================")
        discussion_url = build_message_url(
            post.chat_id,
            post.message_id,
        )
        resources_url = build_message_url(
            post.resources_chat_id,
            post.resources_message_id,
        )
        text = current_challenge_text(
            challenge=challenge,
            post=post,
            current_date=current_date,
            already_completed=already_completed,
        )
        keyboard = current_challenge_keyboard(
            daily_post_id=post.id,
            discussion_url=discussion_url,
            resources_url=resources_url,
            already_completed=already_completed,
            missing_days_count=len(missing_posts),
        )

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                text,
                reply_markup=keyboard,
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise

    await safe_answer(callback)


@router.callback_query(F.data.startswith("user:reading:complete:"))
async def complete_reading_callback(
    callback: CallbackQuery,
) -> None:
    callback_data = callback.data or ""

    try:
        daily_post_id = int(callback_data.rsplit(":", 1)[-1])
    except ValueError:
        await NotificationService.warning(
            callback,
            "بيانات منشور القراءة غير صحيحة",
        )
        return

    remaining_posts: list[Any] = []
    challenge: Any | None = None
    challenge_text: str | None = None
    challenge_keyboard: Any | None = None

    try:
        async with AsyncSessionLocal() as session:
            service = ReadingLogService(session)
            result = await service.complete_reading(
                telegram_id=callback.from_user.id,
                daily_post_id=daily_post_id,
                telegram_message_id=(
                    callback.message.message_id
                    if callback.message is not None
                    else None
                ),
            )

            if not result.already_completed and result.reading_log.is_late:
                challenge = await ChallengeService(session).get_challenge(
                    result.reading_log.challenge_id
                )
                remaining_posts = await service.get_missing_days(
                    telegram_id=callback.from_user.id,
                    challenge_id=result.reading_log.challenge_id,
                )

                if not remaining_posts:
                    current_date = get_today()
                    current_challenge = (
                        await ChallengeService(session).get_current_challenge(
                            current_date
                        )
                    )
                    if current_challenge is not None:
                        current_post = (
                            await DailyPostService(session).get_post_by_date(
                                current_challenge.id,
                                current_date,
                            )
                        )
                        if current_post is not None and current_post.is_published:
                            already_completed = await service.has_completed_post(
                                telegram_id=callback.from_user.id,
                                daily_post_id=current_post.id,
                            )
                            discussion_url = build_message_url(
                                current_post.chat_id,
                                current_post.message_id,
                            )
                            resources_url = build_message_url(
                                current_post.resources_chat_id,
                                current_post.resources_message_id,
                            )
                            challenge_text = current_challenge_text(
                                challenge=current_challenge,
                                post=current_post,
                                current_date=current_date,
                                already_completed=already_completed,
                            )
                            challenge_keyboard = current_challenge_keyboard(
                                daily_post_id=current_post.id,
                                discussion_url=discussion_url,
                                resources_url=resources_url,
                                already_completed=already_completed,
                                missing_days_count=0,
                            )
    except ValueError as error:
        await NotificationService.warning(callback, str(error))
        return

    if result.already_completed:
        await NotificationService.already_completed(callback)
        return

    if result.reading_log.is_late and callback.message is not None:
        if remaining_posts and challenge is not None:
            lines = [
                "📚 <b>الأيام السابقة</b>",
                "",
                f"بقي لديك <b>{len(remaining_posts)}</b> يومًا غير مكتمل.",
                "",
                "اختر اليوم الذي تريد إكماله:",
            ]
            try:
                await callback.message.edit_text(
                    "\n".join(lines),
                    reply_markup=missing_days_keyboard(
                        remaining_posts[:20],
                        challenge.start_date,
                    ),
                )
            except TelegramBadRequest as error:
                if "message is not modified" not in str(error):
                    raise
        elif challenge_text is not None and challenge_keyboard is not None:
            try:
                await callback.message.edit_text(
                    challenge_text,
                    reply_markup=challenge_keyboard,
                )
            except TelegramBadRequest as error:
                if "message is not modified" not in str(error):
                    raise

    if result.reading_log.is_late and not remaining_posts:
        lines = [
            "لقد أكملت جميع الأيام السابقة.",
            f"🏆 +{max(int(result.xp_earned), 0)} XP",
            "يمكنك الآن التركيز على القراءة اليومية.",
        ]
        if result.level_up:
            lines.append(
                f"⭐ وصلت إلى المستوى {max(int(result.new_level), 1)}"
            )
        await NotificationService.important_event(
            callback,
            title="رائع!",
            lines=lines,
        )
        return

    if callback.message is not None and not result.reading_log.is_late:
        dashboard_cache.invalidate(callback.from_user.id)
        dashboard_text, keyboard = await _build_dashboard(
            callback.from_user.id,
            force_refresh=True,
        )
        await _edit_message_safely(callback.message, dashboard_text, keyboard)

    await NotificationService.reading_success(
        callback,
        xp_earned=result.xp_earned,
        current_streak=result.user.current_streak,
        is_late=result.reading_log.is_late,
        level_up=result.level_up,
        new_level=result.new_level,
    )


@router.callback_query(F.data == "user:reading:completed")
async def reading_already_completed_callback(
    callback: CallbackQuery,
) -> None:
    await NotificationService.already_completed(callback)


@router.callback_query(F.data == "user:discussion:unavailable")
async def discussion_unavailable_callback(
    callback: CallbackQuery,
) -> None:
    await NotificationService.info(
        callback,
        "لم يتم فتح مناقشة اليوم بعد",
    )


@router.callback_query(F.data == "user:leaderboard")
@router.callback_query(F.data.startswith("user:leaderboard:"))
async def user_leaderboard_callback(
    callback: CallbackQuery,
) -> None:
    data = callback.data or "user:leaderboard:weekly"
    period = data.rsplit(":", 1)[-1] if data.count(":") >= 2 else "weekly"
    if period not in {"daily", "weekly", "monthly"}:
        period = "weekly"

    async with AsyncSessionLocal() as session:
        analytics = AnalyticsService(session)
        entries = await analytics.get_leaderboard(
            period=period,
            today=get_today(),
            limit=10,
        )
        rank, stats = await analytics.get_user_rank(
            telegram_id=callback.from_user.id,
            period=period,
            today=get_today(),
        )

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                leaderboard_text(period, entries, rank, stats),
                reply_markup=leaderboard_period_keyboard(period),
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise
    await safe_answer(callback)


@router.callback_query(F.data.in_({"user:certificates", "user:inbox", "user:community"}))
async def user_dashboard_placeholder_callback(callback: CallbackQuery) -> None:
    labels = {
        "user:certificates": ("🎓", "شهاداتي", "ستُضاف الشهادات الشخصية في مرحلة نهاية التحدي."),
        "user:inbox": ("📬", "صندوق الوارد", "سيحفظ هذا القسم الإشعارات والجوائز والرسائل المهمة."),
        "user:community": ("💡", "مركز المجتمع", "سيضم الاقتراحات والأسئلة والدعم والتصويت."),
    }
    icon, title, description = labels[callback.data or "user:inbox"]
    if callback.message is not None:
        await _edit_message_safely(
            callback.message,
            f"{icon} <b>{title}</b>\n\n{description}\n\nهذا القسم ضمن الخطة المعتمدة وسيتم تفعيله في مرحلته.",
            back_to_main_menu_keyboard(),
        )
    await safe_answer(callback)


@router.callback_query(F.data == "user:about")
async def user_about_callback(
    callback: CallbackQuery,
) -> None:
    if callback.message is not None:
        await callback.message.edit_text(
            "🇩🇿 <b>الجزائر تقرأ</b>\n\n"
            "مبادرة تهدف إلى تشجيع القراءة اليومية "
            "وبناء مجتمع جزائري يحب الكتب والمعرفة.\n\n"
            "📚 اقرأ باستمرار\n"
            "🔥 حافظ على نشاطك\n"
            "🏆 اجمع النقاط\n"
            "🥇 نافس بقية القراء\n\n"
            "الإصدار التجريبي\n"
            "<code>v1.0</code>",
            reply_markup=back_to_main_menu_keyboard(),
        )

    await safe_answer(callback)

@router.callback_query(F.data == "user:missing:list")
async def missing_days_list_callback(callback: CallbackQuery) -> None:
    current_date = get_today()

    try:
        async with AsyncSessionLocal() as session:
            challenge = await ChallengeService(session).get_current_challenge(
                current_date
            )
            if challenge is None:
                raise ValueError("لا يوجد تحدٍ نشط في الوقت الحالي.")

            missing_posts = await ReadingLogService(session).get_missing_days(
                telegram_id=callback.from_user.id,
                challenge_id=challenge.id,
            )
    except ValueError as error:
        await NotificationService.warning(callback, str(error))
        return

    if not missing_posts:
        text = (
            "🎉 <b>أحسنت!</b>\n\n"
            "لا توجد أيام سابقة غير مكتملة.\n"
            "لقد أكملت جميع القراءات المنشورة حتى الآن."
        )
        keyboard = back_to_main_menu_keyboard()
    else:
        lines = [
            "📚 <b>الأيام غير المكتملة</b>",
            "",
            f"لديك <b>{len(missing_posts)}</b> يومًا يمكنك إكماله بنصف المكافأة.",
            "",
        ]

        for post in missing_posts[:20]:
            day_number = post.day_number
            base_xp = max(int(post.xp_reward), 0)
            late_xp = max(base_xp // 2, 1) if base_xp > 0 else 0
            lines.extend(
                [
                    f"📕 <b>اليوم {day_number}</b> — {escape(post.title or 'قراءة اليوم')}",
                    f"🏆 {base_xp} XP ← <b>{late_xp} XP</b>",
                    "",
                ]
            )

        if len(missing_posts) > 20:
            lines.append("يتم عرض أول 20 يومًا فقط.")

        lines.append("اختر اليوم الذي تريد إكماله:")
        text = "\n".join(lines)
        keyboard = missing_days_keyboard(
            missing_posts[:20],
            challenge.start_date,
        )

    if callback.message is not None:
        try:
            await callback.message.edit_text(text, reply_markup=keyboard)
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise

    await safe_answer(callback)


@router.callback_query(F.data.startswith("user:missing:post:"))
async def missing_day_details_callback(callback: CallbackQuery) -> None:
    try:
        post_id = int((callback.data or "").rsplit(":", 1)[-1])
    except ValueError:
        await NotificationService.warning(
            callback,
            "بيانات اليوم غير صحيحة",
        )
        return

    current_date = get_today()

    try:
        async with AsyncSessionLocal() as session:
            post = await DailyPostService(session).get_post(post_id)
            challenge = await ChallengeService(session).get_challenge(
                post.challenge_id
            )
            reading_service = ReadingLogService(session)

            if post.reading_date >= current_date:
                raise ValueError("هذا اليوم ليس قراءة سابقة.")
            if not post.is_published or not post.is_open:
                raise ValueError("هذا المنشور غير متاح للتسجيل.")
            if await reading_service.has_completed_post(
                telegram_id=callback.from_user.id,
                daily_post_id=post.id,
            ):
                raise ValueError("سجلت قراءة هذا اليوم مسبقًا.")
    except ValueError as error:
        await NotificationService.warning(callback, str(error))
        return

    day_number = post.day_number
    base_xp = max(int(post.xp_reward), 0)
    late_xp = max(base_xp // 2, 1) if base_xp > 0 else 0

    if post.pages_from is not None and post.pages_to is not None:
        pages_text = f"من الصفحة <b>{post.pages_from}</b> إلى الصفحة <b>{post.pages_to}</b>"
    elif post.pages_from is not None:
        pages_text = f"ابدأ من الصفحة <b>{post.pages_from}</b>"
    elif post.pages_to is not None:
        pages_text = f"حتى الصفحة <b>{post.pages_to}</b>"
    else:
        pages_text = "لا توجد صفحات محددة."

    question_text = ""
    if post.discussion_question:
        question_text = (
            "\n\n❓ <b>سؤال المناقشة</b>\n"
            f"{escape(post.discussion_question)}"
        )

    text = (
        f"📕 <b>اليوم {day_number} — قراءة سابقة</b>\n\n"
        f"📌 <b>{escape(post.title or 'قراءة اليوم')}</b>\n"
        f"{escape(post.content)}\n\n"
        f"📄 <b>الصفحات</b>\n{pages_text}\n\n"
        f"🏆 <b>مكافأة القراءة المتأخرة</b>\n"
        f"<s>{base_xp} XP</s> ← <b>+{late_xp} XP</b>"
        f"{question_text}"
    )

    discussion_url = build_message_url(
        post.chat_id,
        post.message_id,
    )
    resources_url = build_message_url(
        post.resources_chat_id,
        post.resources_message_id,
    )

    if callback.message is not None:
        await callback.message.edit_text(
            text,
            reply_markup=missing_day_details_keyboard(
                post.id,
                discussion_url=discussion_url,
                resources_url=resources_url,
            ),
        )

    await safe_answer(callback)