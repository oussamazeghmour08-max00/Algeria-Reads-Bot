from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def reading_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ إنشاء قراءة", callback_data="admin:reading:create")],
        [InlineKeyboardButton(text="📤 القراءة الحالية", callback_data="admin:reading:current")],
        [InlineKeyboardButton(text="📝 المسودات", callback_data="admin:reading:drafts"), InlineKeyboardButton(text="📚 الأرشيف", callback_data="admin:reading:archive")],
        [InlineKeyboardButton(text="⬅️ لوحة الإدارة", callback_data="admin:back")],
    ])


def challenge_picker_keyboard(challenges) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for challenge in challenges:
        builder.row(InlineKeyboardButton(text=f"📚 {challenge.title}", callback_data=f"challenge:daily_post:{challenge.id}"))
    builder.row(InlineKeyboardButton(text="⬅️ إدارة القراءات", callback_data="admin:daily_posts"))
    return builder.as_markup()


def posts_keyboard(posts, *, archive: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for post in posts:
        status = "✅" if post.is_published else "📝"
        builder.row(InlineKeyboardButton(text=f"{status} اليوم {post.day_number} — {post.reading_date}", callback_data=f"admin:reading:view:{post.id}"))
    builder.row(InlineKeyboardButton(text="⬅️ إدارة القراءات", callback_data="admin:daily_posts"))
    return builder.as_markup()


def post_actions_keyboard(post) -> InlineKeyboardMarkup:
    rows = []
    if not post.is_published:
        rows.append([InlineKeyboardButton(text="📤 نشر الآن", callback_data=f"daily_post:publish:{post.id}")])
        rows.append([InlineKeyboardButton(text="🗑 حذف المسودة", callback_data=f"admin:reading:delete_confirm:{post.id}")])
    else:
        rows.append([InlineKeyboardButton(text="🔒 إغلاق الإكمالات" if post.is_open else "🔓 فتح الإكمالات", callback_data=f"admin:reading:toggle:{post.id}")])
        rows.append([InlineKeyboardButton(text="📊 التقرير", callback_data=f"admin:reading:report:{post.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ إدارة القراءات", callback_data="admin:daily_posts")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def delete_confirm_keyboard(post_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ نعم، احذف", callback_data=f"admin:reading:delete:{post_id}")],
        [InlineKeyboardButton(text="❌ إلغاء", callback_data=f"admin:reading:view:{post_id}")],
    ])
