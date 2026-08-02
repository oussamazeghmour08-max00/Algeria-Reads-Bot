from collections.abc import Sequence
from typing import Any

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="📚 التحديات",
            callback_data="admin:challenges",
        ),
        InlineKeyboardButton(
            text="🗓 المنشورات",
            callback_data="admin:daily_posts",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="👥 المستخدمون",
            callback_data="admin:users",
        ),
        InlineKeyboardButton(
            text="📊 الإحصائيات",
            callback_data="admin:statistics",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="⚙️ الإعدادات",
            callback_data="admin:settings",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✖️ إغلاق اللوحة",
            callback_data="admin:close",
        )
    )

    return builder.as_markup()


def challenges_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="➕ تحدٍ جديد",
            callback_data="challenge:create",
        ),
        InlineKeyboardButton(
            text="📋 عرض التحديات",
            callback_data="challenge:list",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="🏠 الرئيسية",
            callback_data="admin:back",
        )
    )

    return builder.as_markup()


def cancel_challenge_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="❌ إلغاء العملية",
            callback_data="challenge:cancel",
        )
    )

    return builder.as_markup()


def back_to_challenges_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="📋 عرض التحديات",
            callback_data="challenge:list",
        ),
        InlineKeyboardButton(
            text="➕ تحدٍ جديد",
            callback_data="challenge:create",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ إدارة التحديات",
            callback_data="admin:challenges",
        )
    )

    return builder.as_markup()


def challenges_list_keyboard(
    challenges: Sequence[Any],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for challenge in challenges:
        status_icon = "🟢" if challenge.is_active else "🔴"
        title = challenge.title.strip()

        if len(title) > 32:
            title = f"{title[:29]}..."

        builder.row(
            InlineKeyboardButton(
                text=f"{status_icon} #{challenge.id} — {title}",
                callback_data=f"challenge:view:{challenge.id}",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="➕ إنشاء تحدٍ جديد",
            callback_data="challenge:create",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔄 تحديث القائمة",
            callback_data="challenge:list",
        ),
        InlineKeyboardButton(
            text="⬅️ رجوع",
            callback_data="admin:challenges",
        ),
    )

    return builder.as_markup()


def challenge_details_keyboard(
    challenge_id: int,
    is_active: bool,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✏️ تعديل",
            callback_data=f"challenge:edit:{challenge_id}",
        ),
        InlineKeyboardButton(
            text="📅 إنشاء منشور اليوم",
            callback_data=f"challenge:daily_post:{challenge_id}",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="📊 الإحصائيات",
            callback_data=f"challenge:statistics:{challenge_id}",
        ),
        InlineKeyboardButton(
            text=(
                "⛔ إيقاف التحدي"
                if is_active
                else "✅ تفعيل التحدي"
            ),
            callback_data=f"challenge:toggle:{challenge_id}",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text="🗑 حذف التحدي",
            callback_data=f"challenge:delete:{challenge_id}",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ رجوع إلى القائمة",
            callback_data="challenge:list",
        )
    )

    return builder.as_markup()


def confirm_delete_challenge_keyboard(
    challenge_id: int,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✅ نعم، احذف التحدي",
            callback_data=f"challenge:delete_confirm:{challenge_id}",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="❌ إلغاء",
            callback_data=f"challenge:view:{challenge_id}",
        )
    )

    return builder.as_markup()


def edit_challenge_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📝 العنوان", callback_data=f"challenge:edit_field:{challenge_id}:title"),
        InlineKeyboardButton(text="📖 الوصف", callback_data=f"challenge:edit_field:{challenge_id}:description"),
    )
    builder.row(
        InlineKeyboardButton(text="📅 تاريخ البداية", callback_data=f"challenge:edit_field:{challenge_id}:start_date"),
        InlineKeyboardButton(text="📅 تاريخ النهاية", callback_data=f"challenge:edit_field:{challenge_id}:end_date"),
    )
    builder.row(
        InlineKeyboardButton(text="⭐ نقاط XP", callback_data=f"challenge:edit_field:{challenge_id}:daily_xp")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"challenge:view:{challenge_id}")
    )
    return builder.as_markup()


def cancel_edit_challenge_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ إلغاء التعديل", callback_data=f"challenge:edit:{challenge_id}")
    )
    return builder.as_markup()


def challenge_statistics_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📈 تحديث الإحصائيات", callback_data=f"challenge:statistics:{challenge_id}")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"challenge:view:{challenge_id}")
    )
    return builder.as_markup()