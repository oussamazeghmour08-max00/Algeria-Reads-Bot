from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.admin.services.admin_service import ROLE_LABELS


CATEGORY_LABELS = {
    "reading": "📖 إعدادات القراءة",
    "points": "🏆 إعدادات النقاط",
    "notifications": "🔔 إعدادات الإشعارات",
    "system": "🛠 إعدادات النظام",
}


def admin_dashboard_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📖 إدارة القراءات", callback_data="admin:daily_posts"), InlineKeyboardButton(text="📚 إدارة المصادر", callback_data="admin:sources"))
    builder.row(InlineKeyboardButton(text="👥 المستخدمون", callback_data="admin:users"), InlineKeyboardButton(text="👮 المشرفون", callback_data="admin:admins"))
    builder.row(InlineKeyboardButton(text="🏆 النقاط والتفاعل", callback_data="admin:points"), InlineKeyboardButton(text="🔔 الإشعارات", callback_data="admin:notifications"))
    builder.row(InlineKeyboardButton(text="🔗 القنوات والروابط", callback_data="admin:channels"), InlineKeyboardButton(text="⚙️ إعدادات البوت", callback_data="admin:settings"))
    builder.row(InlineKeyboardButton(text="🩺 فحص النظام", callback_data="admin:health"), InlineKeyboardButton(text="🛠 الصيانة", callback_data="admin:maintenance"))
    builder.row(InlineKeyboardButton(text="📊 الإحصائيات", callback_data="admin:statistics"), InlineKeyboardButton(text="💾 النسخ الاحتياطي", callback_data="admin:backups"))
    builder.row(InlineKeyboardButton(text="📚 التحديات", callback_data="admin:challenges"))
    builder.row(InlineKeyboardButton(text="🔄 تحديث اللوحة", callback_data="admin:back"), InlineKeyboardButton(text="✖️ إغلاق اللوحة", callback_data="admin:close"))
    return builder.as_markup()


def settings_categories_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category, label in CATEGORY_LABELS.items():
        builder.row(InlineKeyboardButton(text=label, callback_data=f"admin:settings:category:{category}"))
    builder.row(InlineKeyboardButton(text="⬅️ العودة للوحة الإدارة", callback_data="admin:back"))
    return builder.as_markup()


def settings_items_keyboard(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        if item.value_type == "bool":
            state = "✅" if item.value.lower() == "true" else "❌"
            builder.row(InlineKeyboardButton(text=f"{state} {item.label}", callback_data=f"admin:setting:toggle:{item.key}"))
        else:
            builder.row(InlineKeyboardButton(text=f"✏️ {item.label}: {item.value}", callback_data=f"admin:setting:edit:{item.key}"))
    builder.row(InlineKeyboardButton(text="⬅️ فئات الإعدادات", callback_data="admin:settings"))
    return builder.as_markup()


def admins_keyboard(admins) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ إضافة مشرف", callback_data="admin:admin:add"))
    for admin in admins:
        icon = "🟢" if admin.is_active else "🔴"
        builder.row(InlineKeyboardButton(text=f"{icon} {admin.full_name}", callback_data=f"admin:admin:view:{admin.id}"))
    builder.row(InlineKeyboardButton(text="⬅️ العودة للوحة الإدارة", callback_data="admin:back"))
    return builder.as_markup()


def admin_detail_keyboard(admin) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if admin.role != "owner":
        builder.row(InlineKeyboardButton(text="✏️ تغيير الرتبة", callback_data=f"admin:admin:roles:{admin.id}"))
        builder.row(InlineKeyboardButton(text="🔒 تعطيل" if admin.is_active else "✅ تفعيل", callback_data=f"admin:admin:toggle:{admin.id}"))
        builder.row(InlineKeyboardButton(text="🗑 حذف المشرف", callback_data=f"admin:admin:delete_confirm:{admin.id}"))
    builder.row(InlineKeyboardButton(text="🛡 عرض الصلاحيات", callback_data=f"admin:admin:permissions:{admin.id}"))
    builder.row(InlineKeyboardButton(text="⬅️ قائمة المشرفين", callback_data="admin:admins"))
    return builder.as_markup()


def roles_keyboard(prefix: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for role, label in ROLE_LABELS.items():
        if role == "owner":
            continue
        builder.row(InlineKeyboardButton(text=label, callback_data=f"{prefix}:{role}"))
    builder.row(InlineKeyboardButton(text="❌ إلغاء", callback_data="admin:admins"))
    return builder.as_markup()


def delete_confirm_keyboard(admin_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ نعم، احذف", callback_data=f"admin:admin:delete:{admin_id}")],
        [InlineKeyboardButton(text="❌ إلغاء", callback_data=f"admin:admin:view:{admin_id}")],
    ])


def maintenance_keyboard(enabled: bool) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔴 إيقاف الصيانة" if enabled else "🟢 تشغيل الصيانة", callback_data="admin:maintenance:toggle")],
        [InlineKeyboardButton(text="⬅️ العودة للوحة الإدارة", callback_data="admin:back")],
    ])


def cancel_keyboard(target: str = "admin:back") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="❌ إلغاء", callback_data=target)]])


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅️ العودة للوحة الإدارة", callback_data="admin:back")]])


def health_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 فحص الآن", callback_data="admin:health:run")],
        [InlineKeyboardButton(text="🧪 اختبارات الاستقرار", callback_data="admin:smoke_tests")],
        [InlineKeyboardButton(text="⬅️ العودة للوحة الإدارة", callback_data="admin:back")],
    ])
