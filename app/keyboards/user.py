from datetime import date
from typing import Any

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📖 التحدي الحالي", callback_data="user:challenge"))
    builder.row(
        InlineKeyboardButton(text="👤 ملفي الشخصي", callback_data="user:profile"),
        InlineKeyboardButton(text="🏆 لوحة الصدارة", callback_data="user:leaderboard"),
    )
    builder.row(
        InlineKeyboardButton(text="📊 إحصائياتي", callback_data="user:statistics"),
        InlineKeyboardButton(text="🏅 الإنجازات", callback_data="user:achievements"),
    )
    builder.row(InlineKeyboardButton(text="ℹ️ حول المشروع", callback_data="user:about"))
    return builder.as_markup()


def profile_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📈 نشاطي", callback_data="user:activity"),
        InlineKeyboardButton(text="🏅 الإنجازات", callback_data="user:achievements"),
    )
    builder.row(
        InlineKeyboardButton(text="📊 إحصائياتي", callback_data="user:statistics"),
        InlineKeyboardButton(text="🗺️ رحلة القارئ", callback_data="user:journey"),
    )
    builder.row(
        InlineKeyboardButton(text="🏆 قاعة الإنجازات", callback_data="user:achievement_hall"),
    )
    builder.row(InlineKeyboardButton(text="🔄 تحديث", callback_data="user:profile"))
    builder.row(InlineKeyboardButton(text="⚙️ الإعدادات", callback_data="user:settings"))
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def settings_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔔 التذكيرات اليومية", callback_data="user:settings:reminders"))
    builder.row(
        InlineKeyboardButton(text="🌐 اللغة", callback_data="user:settings:language"),
        InlineKeyboardButton(text="🕒 المنطقة الزمنية", callback_data="user:settings:timezone"),
    )
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى ملفي", callback_data="user:profile"))
    return builder.as_markup()


def reminders_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✅ تفعيل التذكيرات", callback_data="user:settings:reminders:enable"))
    builder.row(InlineKeyboardButton(text="🕘 تغيير وقت التذكير", callback_data="user:settings:reminders:time"))
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى الإعدادات", callback_data="user:settings"))
    return builder.as_markup()


def language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🇩🇿 العربية", callback_data="user:settings:language:ar"))
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى الإعدادات", callback_data="user:settings"))
    return builder.as_markup()


def timezone_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🇩🇿 الجزائر — UTC+1", callback_data="user:settings:timezone:algeria"))
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى الإعدادات", callback_data="user:settings"))
    return builder.as_markup()


def back_to_profile_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى ملفي", callback_data="user:profile"))
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def back_to_main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def coming_soon_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⬅️ رجوع", callback_data="user:home"))
    return builder.as_markup()


def current_challenge_keyboard(
    *,
    daily_post_id: int,
    discussion_url: str | None = None,
    resources_url: str | None = None,
    already_completed: bool = False,
    missing_days_count: int = 0,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if already_completed:
        builder.row(
            InlineKeyboardButton(
                text="✅ تم تسجيل القراءة",
                callback_data="user:reading:completed",
            )
        )
    else:
        builder.row(
            InlineKeyboardButton(
                text="✅ أنهيت القراءة",
                callback_data=f"user:reading:complete:{daily_post_id}",
            )
        )

    if missing_days_count > 0:
        builder.row(
            InlineKeyboardButton(
                text=f"📚 الأيام السابقة ({missing_days_count})",
                callback_data="user:missing:list",
            )
        )

    if discussion_url:
        builder.row(InlineKeyboardButton(text="💬 مناقشة اليوم", url=discussion_url))
    else:
        builder.row(
            InlineKeyboardButton(
                text="💬 مناقشة اليوم",
                callback_data="user:discussion:unavailable",
            )
        )

    if resources_url:
        builder.row(InlineKeyboardButton(text="📚 مصادر اليوم", url=resources_url))

    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def missing_days_keyboard(
    posts: list[Any],
    challenge_start_date: date,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for post in posts:
        day_number = (post.reading_date - challenge_start_date).days + 1
        title = (post.title or "قراءة اليوم").strip()
        if len(title) > 28:
            title = title[:27] + "…"
        builder.row(
            InlineKeyboardButton(
                text=f"📕 اليوم {day_number} • {title}",
                callback_data=f"user:missing:post:{post.id}",
            )
        )

    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى التحدي", callback_data="user:challenge"))
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def missing_day_details_keyboard(
    post_id: int,
    discussion_url: str | None = None,
    resources_url: str | None = None,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✅ أنهيت القراءة",
            callback_data=f"user:reading:complete:{post_id}",
        )
    )

    if discussion_url:
        builder.row(
            InlineKeyboardButton(
                text="💬 مناقشة هذا اليوم",
                url=discussion_url,
            )
        )
    else:
        builder.row(
            InlineKeyboardButton(
                text="💬 مناقشة هذا اليوم",
                callback_data="user:discussion:unavailable",
            )
        )

    if resources_url:
        builder.row(
            InlineKeyboardButton(
                text="📚 مصادر هذا اليوم",
                url=resources_url,
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="⬅️ الأيام السابقة",
            callback_data="user:missing:list",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🏠 الصفحة الرئيسية",
            callback_data="user:home",
        )
    )
    return builder.as_markup()


def after_reading_keyboard(has_missing_days: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if has_missing_days:
        builder.row(
            InlineKeyboardButton(
                text="📚 متابعة الأيام السابقة",
                callback_data="user:missing:list",
            )
        )
    builder.row(InlineKeyboardButton(text="📖 التحدي الحالي", callback_data="user:challenge"))
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()

def leaderboard_period_keyboard(active_period: str = "weekly") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    labels = (
        ("daily", "📅 اليوم"),
        ("weekly", "📆 الأسبوع"),
        ("monthly", "🗓 الشهر"),
    )
    buttons = []
    for period, label in labels:
        prefix = "• " if period == active_period else ""
        buttons.append(
            InlineKeyboardButton(
                text=f"{prefix}{label}",
                callback_data=f"user:leaderboard:{period}",
            )
        )
    builder.row(*buttons)
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()


def statistics_period_keyboard(active_period: str = "weekly") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    labels = (
        ("daily", "📅 اليوم"),
        ("weekly", "📆 الأسبوع"),
        ("monthly", "🗓 الشهر"),
    )
    buttons = []
    for period, label in labels:
        prefix = "• " if period == active_period else ""
        buttons.append(
            InlineKeyboardButton(
                text=f"{prefix}{label}",
                callback_data=f"user:statistics:{period}",
            )
        )
    builder.row(*buttons)
    builder.row(InlineKeyboardButton(text="⬅️ العودة إلى ملفي", callback_data="user:profile"))
    builder.row(InlineKeyboardButton(text="🏠 الصفحة الرئيسية", callback_data="user:home"))
    return builder.as_markup()
