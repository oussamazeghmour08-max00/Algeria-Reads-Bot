from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.dashboard.models import DashboardSnapshot, DashboardStatus


class DashboardKeyboard:
    """Build the dashboard keyboard from snapshot state."""

    @staticmethod
    def build(snapshot: DashboardSnapshot) -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()

        if snapshot.status == DashboardStatus.AVAILABLE and snapshot.reading is not None:
            builder.row(
                InlineKeyboardButton(text="📖 قراءة اليوم", callback_data="user:challenge"),
                InlineKeyboardButton(
                    text="✅ أتممت القراءة",
                    callback_data=f"user:reading:complete:{snapshot.reading.id}",
                ),
            )
        elif snapshot.status == DashboardStatus.COMPLETED:
            builder.row(
                InlineKeyboardButton(text="📖 قراءة اليوم", callback_data="user:challenge"),
                InlineKeyboardButton(text="✅ تم إكمال اليوم", callback_data="user:reading:completed"),
            )
        elif snapshot.challenge is not None:
            builder.row(InlineKeyboardButton(text="📚 التحدي الحالي", callback_data="user:challenge"))

        builder.row(
            InlineKeyboardButton(text="👤 ملفي", callback_data="user:profile"),
            InlineKeyboardButton(text="📊 إحصائياتي", callback_data="user:statistics"),
        )
        builder.row(
            InlineKeyboardButton(text="🏆 الترتيب", callback_data="user:leaderboard"),
            InlineKeyboardButton(text="🏅 إنجازاتي", callback_data="user:achievements"),
        )

        if snapshot.missing_days_count:
            builder.row(
                InlineKeyboardButton(
                    text=f"📅 الأيام السابقة ({snapshot.missing_days_count})",
                    callback_data="user:missing:list",
                )
            )

        builder.row(
            InlineKeyboardButton(text="🎓 شهاداتي", callback_data="user:certificates"),
            InlineKeyboardButton(text="📬 صندوق الوارد", callback_data="user:inbox"),
        )
        builder.row(
            InlineKeyboardButton(text="💡 المجتمع", callback_data="user:community"),
            InlineKeyboardButton(text="⚙️ الإعدادات", callback_data="user:settings"),
        )
        builder.row(
            InlineKeyboardButton(text="🔄 تحديث", callback_data="user:home"),
            InlineKeyboardButton(text="ℹ️ عن المبادرة", callback_data="user:about"),
        )
        return builder.as_markup()


def dashboard_keyboard(snapshot: DashboardSnapshot) -> InlineKeyboardMarkup:
    """Backward-compatible functional keyboard builder."""
    return DashboardKeyboard.build(snapshot)
