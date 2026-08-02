from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import func, select

from app.admin.keyboards.main import (
    admin_dashboard_keyboard,
    admin_detail_keyboard,
    admins_keyboard,
    back_keyboard,
    cancel_keyboard,
    delete_confirm_keyboard,
    maintenance_keyboard,
    health_keyboard,
    roles_keyboard,
    settings_categories_keyboard,
    settings_items_keyboard,
)
from app.admin.services.admin_service import AdminService, ROLE_LABELS
from app.admin.services.audit_log_service import AuditLogService
from app.admin.services.permission_service import PermissionService, ROLE_PERMISSIONS
from app.admin.services.settings_service import SettingsService
from app.admin.services.health_service import HealthService, render_health_report
from app.admin.services.smoke_test_service import SmokeTestService, render_smoke_report
from app.admin.states.main import AdminAddState, SettingEditState
from app.database.session import AsyncSessionLocal
from app.keyboards.admin import challenges_menu_keyboard
from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.utils.time import get_today
from app.models.user import User

router = Router()

PERMISSION_LABELS = {
    "manage_readings": "إدارة القراءات",
    "manage_sources": "إدارة المصادر",
    "manage_users": "إدارة المستخدمين",
    "manage_admins": "إدارة المشرفين",
    "manage_settings": "تعديل الإعدادات",
    "manage_notifications": "إدارة الإشعارات",
    "manage_points": "إدارة النقاط",
    "manage_maintenance": "إدارة الصيانة",
    "view_statistics": "عرض الإحصائيات",
    "create_backups": "إنشاء النسخ الاحتياطية",
    "restore_backups": "استعادة النسخ الاحتياطية",
    "view_logs": "عرض السجلات",
}


async def _is_admin(telegram_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        return await AdminService(session).is_admin(telegram_id)


async def _allowed(telegram_id: int, permission: str) -> bool:
    async with AsyncSessionLocal() as session:
        return await PermissionService(session).has_permission(telegram_id, permission)


async def _dashboard_text(full_name: str) -> str:
    async with AsyncSessionLocal() as session:
        users = int((await session.execute(select(func.count(User.id)))).scalar_one())
        today_post = (await session.execute(select(DailyPost).where(DailyPost.reading_date == get_today()).order_by(DailyPost.id.desc()))).scalars().first()
        completions = int((await session.execute(select(func.count(ReadingLog.id)).where(ReadingLog.reading_date == get_today()))).scalar_one())
        maintenance = bool(await SettingsService(session).get("maintenance_mode", False))
    post_status = "منشورة" if today_post and today_post.is_published else "غير منشورة"
    return (
        "⚙️ <b>لوحة إدارة الجزائر تقرأ</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 المشرف: <b>{full_name}</b>\n"
        f"🟢 حالة البوت: <b>{'صيانة' if maintenance else 'يعمل'}</b>\n"
        f"👥 المستخدمون: <b>{users:,}</b>\n"
        f"📚 قراءة اليوم: <b>{post_status}</b>\n"
        f"🔥 الإكمالات اليوم: <b>{completions:,}</b>\n"
        f"🛠 الصيانة: <b>{'مفعّلة' if maintenance else 'متوقفة'}</b>\n\n"
        "اختر القسم الذي تريد إدارته."
    )


async def _deny(callback: CallbackQuery, permission: str | None = None) -> bool:
    allowed = await (_allowed(callback.from_user.id, permission) if permission else _is_admin(callback.from_user.id))
    if not allowed:
        await callback.answer("ليس لديك الصلاحية المطلوبة.", show_alert=True)
        return True
    return False


@router.message(Command("admin"))
async def open_dashboard(message: Message, state: FSMContext) -> None:
    await state.clear()
    if message.from_user is None or not await _is_admin(message.from_user.id):
        await message.answer("⛔ ليس لديك صلاحية الوصول إلى لوحة الإدارة.")
        return
    await message.answer(await _dashboard_text(message.from_user.full_name), reply_markup=admin_dashboard_keyboard())


@router.callback_query(F.data == "admin:back")
async def back_dashboard(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if await _deny(callback):
        return
    if callback.message:
        await callback.message.edit_text(await _dashboard_text(callback.from_user.full_name), reply_markup=admin_dashboard_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin:settings")
async def settings_page(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if await _deny(callback, "manage_settings"):
        return
    if callback.message:
        await callback.message.edit_text("⚙️ <b>إعدادات البوت</b>\n━━━━━━━━━━━━━━━━━━\n\nاختر فئة الإعدادات:", reply_markup=settings_categories_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:settings:category:"))
async def settings_category(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_settings"):
        return
    category = callback.data.rsplit(":", 1)[-1]
    async with AsyncSessionLocal() as session:
        items = await SettingsService(session).list_by_category(category)
    lines = ["⚙️ <b>إعدادات البوت</b>", "━━━━━━━━━━━━━━━━━━", ""]
    for item in items:
        shown = "مفعّل" if item.value_type == "bool" and item.value.lower() == "true" else "معطّل" if item.value_type == "bool" else item.value
        lines.append(f"• <b>{item.label}</b>: <code>{shown}</code>")
    if callback.message:
        await callback.message.edit_text("\n".join(lines), reply_markup=settings_items_keyboard(items))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:setting:toggle:"))
async def toggle_setting(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_settings"):
        return
    key = callback.data.rsplit(":", 1)[-1]
    async with AsyncSessionLocal() as session:
        service = SettingsService(session)
        setting = await service.get_model(key)
        if setting is None:
            await callback.answer("الإعداد غير موجود.", show_alert=True)
            return
        old = setting.value
        setting = await service.toggle_bool(key)
        await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="setting_updated", target_type="bot_setting", target_id=key, old_data=old, new_data=setting.value)
        items = await service.list_by_category(setting.category)
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=settings_items_keyboard(items))
    await callback.answer("تم تحديث الإعداد.")


@router.callback_query(F.data.startswith("admin:setting:edit:"))
async def begin_setting_edit(callback: CallbackQuery, state: FSMContext) -> None:
    if await _deny(callback, "manage_settings"):
        return
    key = callback.data.rsplit(":", 1)[-1]
    async with AsyncSessionLocal() as session:
        setting = await SettingsService(session).get_model(key)
    if setting is None:
        await callback.answer("الإعداد غير موجود.", show_alert=True)
        return
    await state.set_state(SettingEditState.waiting_value)
    await state.update_data(setting_key=key, setting_category=setting.category)
    if callback.message:
        await callback.message.edit_text(
            f"✏️ <b>تعديل {setting.label}</b>\n\nالقيمة الحالية: <code>{setting.value}</code>\n{setting.description or ''}\n\nأرسل القيمة الجديدة الآن.",
            reply_markup=cancel_keyboard("admin:settings"),
        )
    await callback.answer()


@router.message(SettingEditState.waiting_value)
async def save_setting_value(message: Message, state: FSMContext) -> None:
    if message.from_user is None or not await _allowed(message.from_user.id, "manage_settings"):
        await state.clear()
        return
    data = await state.get_data()
    key = data["setting_key"]
    async with AsyncSessionLocal() as session:
        service = SettingsService(session)
        setting = await service.get_model(key)
        if setting is None:
            await state.clear()
            await message.answer("الإعداد غير موجود.")
            return
        old = setting.value
        try:
            updated = await service.set_value(key, message.text or "")
        except (ValueError, TypeError) as error:
            await message.answer(f"⚠️ {error}\nأرسل قيمة صحيحة أو اضغط إلغاء.", reply_markup=cancel_keyboard("admin:settings"))
            return
        await AuditLogService(session).record(actor_telegram_id=message.from_user.id, action="setting_updated", target_type="bot_setting", target_id=key, old_data=old, new_data=updated.value)
    await state.clear()
    await message.answer(f"✅ تم تحديث <b>{updated.label}</b> إلى <code>{updated.value}</code>.", reply_markup=settings_categories_keyboard())


@router.callback_query(F.data == "admin:admins")
async def admins_page(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if await _deny(callback, "manage_admins"):
        return
    async with AsyncSessionLocal() as session:
        admins = await AdminService(session).list_admins()
    active = sum(1 for item in admins if item.is_active)
    text = f"👮 <b>إدارة المشرفين</b>\n━━━━━━━━━━━━━━━━━━\n\nإجمالي المشرفين: <b>{len(admins)}</b>\nالنشطون: <b>{active}</b>\n\nاختر مشرفًا لعرض التفاصيل أو أضف مشرفًا جديدًا."
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admins_keyboard(admins))
    await callback.answer()


@router.callback_query(F.data == "admin:admin:add")
async def begin_add_admin(callback: CallbackQuery, state: FSMContext) -> None:
    if await _deny(callback, "manage_admins"):
        return
    await state.set_state(AdminAddState.waiting_telegram_id)
    if callback.message:
        await callback.message.edit_text("➕ <b>إضافة مشرف</b>\n\nأرسل معرف Telegram الرقمي للمشرف الجديد.", reply_markup=cancel_keyboard("admin:admins"))
    await callback.answer()


@router.message(AdminAddState.waiting_telegram_id)
async def add_admin_id(message: Message, state: FSMContext) -> None:
    if message.from_user is None or not await _allowed(message.from_user.id, "manage_admins"):
        await state.clear()
        return
    try:
        telegram_id = int((message.text or "").strip())
        if telegram_id <= 0:
            raise ValueError
    except ValueError:
        await message.answer("⚠️ أرسل رقم Telegram ID صحيحًا.", reply_markup=cancel_keyboard("admin:admins"))
        return
    await state.update_data(new_admin_telegram_id=telegram_id)
    await state.set_state(AdminAddState.waiting_full_name)
    await message.answer("أرسل الاسم الذي سيظهر للمشرف داخل لوحة الإدارة.", reply_markup=cancel_keyboard("admin:admins"))


@router.message(AdminAddState.waiting_full_name)
async def add_admin_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if len(name) < 2 or len(name) > 128:
        await message.answer("⚠️ الاسم يجب أن يكون بين حرفين و128 حرفًا.")
        return
    await state.update_data(new_admin_full_name=name)
    await state.set_state(AdminAddState.waiting_role)
    await message.answer("اختر رتبة المشرف:", reply_markup=roles_keyboard("admin:admin:add_role"))


@router.callback_query(AdminAddState.waiting_role, F.data.startswith("admin:admin:add_role:"))
async def finish_add_admin(callback: CallbackQuery, state: FSMContext) -> None:
    if await _deny(callback, "manage_admins"):
        await state.clear()
        return
    role = callback.data.rsplit(":", 1)[-1]
    data = await state.get_data()
    try:
        async with AsyncSessionLocal() as session:
            admin = await AdminService(session).add_admin(telegram_id=data["new_admin_telegram_id"], full_name=data["new_admin_full_name"], role=role, added_by=callback.from_user.id)
            await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="admin_added", target_type="admin", target_id=str(admin.telegram_id), new_data={"name": admin.full_name, "role": admin.role})
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await state.clear()
    if callback.message:
        await callback.message.edit_text(f"✅ تمت إضافة <b>{admin.full_name}</b> برتبة {ROLE_LABELS[admin.role]}.", reply_markup=back_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:admin:view:"))
async def admin_detail(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        admin = await AdminService(session).get_by_id(admin_id)
    if admin is None:
        await callback.answer("المشرف غير موجود.", show_alert=True)
        return
    status = "🟢 نشط" if admin.is_active else "🔴 معطّل"
    text = f"👮 <b>{admin.full_name}</b>\n━━━━━━━━━━━━━━━━━━\n\n🆔 <code>{admin.telegram_id}</code>\n🏷 الرتبة: {ROLE_LABELS.get(admin.role, admin.role)}\n📌 الحالة: {status}\n📅 أضيف في: <code>{admin.created_at:%Y-%m-%d}</code>"
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_detail_keyboard(admin))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:admin:roles:"))
async def choose_admin_role(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    if callback.message:
        await callback.message.edit_text("اختر الرتبة الجديدة:", reply_markup=roles_keyboard(f"admin:admin:set_role:{admin_id}"))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:admin:set_role:"))
async def set_admin_role(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    parts = callback.data.split(":")
    admin_id, role = int(parts[3]), parts[4]
    try:
        async with AsyncSessionLocal() as session:
            service = AdminService(session)
            admin = await service.get_by_id(admin_id)
            old = admin.role if admin else None
            admin = await service.change_role(admin_id, role)
            await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="admin_role_changed", target_type="admin", target_id=str(admin.telegram_id), old_data=old, new_data=admin.role)
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer("تم تغيير الرتبة.")
    if callback.message:
        await callback.message.edit_text(f"✅ أصبحت رتبة <b>{admin.full_name}</b>: {ROLE_LABELS[admin.role]}", reply_markup=admin_detail_keyboard(admin))


@router.callback_query(F.data.startswith("admin:admin:toggle:"))
async def toggle_admin(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    try:
        async with AsyncSessionLocal() as session:
            admin = await AdminService(session).toggle_active(admin_id)
            await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="admin_status_changed", target_type="admin", target_id=str(admin.telegram_id), new_data={"is_active": admin.is_active})
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer("تم تحديث حالة المشرف.")
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=admin_detail_keyboard(admin))


@router.callback_query(F.data.startswith("admin:admin:delete_confirm:"))
async def confirm_delete_admin(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    if callback.message:
        await callback.message.edit_text("⚠️ هل أنت متأكد من حذف هذا المشرف؟ لا يمكن التراجع عن العملية.", reply_markup=delete_confirm_keyboard(admin_id))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:admin:delete:"))
async def delete_admin(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    try:
        async with AsyncSessionLocal() as session:
            admin = await AdminService(session).remove_admin(admin_id)
            await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="admin_removed", target_type="admin", target_id=str(admin.telegram_id), old_data={"name": admin.full_name, "role": admin.role})
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return
    await callback.answer("تم حذف المشرف.")
    if callback.message:
        await callback.message.edit_text(f"✅ تم حذف <b>{admin.full_name}</b> من المشرفين.", reply_markup=back_keyboard())


@router.callback_query(F.data.startswith("admin:admin:permissions:"))
async def show_permissions(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_admins"):
        return
    admin_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        admin = await AdminService(session).get_by_id(admin_id)
    if admin is None:
        await callback.answer("المشرف غير موجود.", show_alert=True)
        return
    permissions = ROLE_PERMISSIONS.get(admin.role, set())
    lines = [f"🛡 <b>صلاحيات {admin.full_name}</b>", "━━━━━━━━━━━━━━━━━━", ""]
    if "*" in permissions:
        lines.append("✅ جميع الصلاحيات — مالك النظام")
    else:
        for key, label in PERMISSION_LABELS.items():
            lines.append(f"{'✅' if key in permissions else '❌'} {label}")
    if callback.message:
        await callback.message.edit_text("\n".join(lines), reply_markup=admin_detail_keyboard(admin))
    await callback.answer()


@router.callback_query(F.data.in_({"admin:health", "admin:health:run"}))
async def health_page(callback: CallbackQuery) -> None:
    if await _deny(callback, "view_statistics"):
        return
    await callback.answer("جارٍ فحص النظام...")
    if callback.message:
        await callback.message.edit_text("🩺 <b>جارٍ فحص النظام الآن...</b>\n\nقد يستغرق ذلك بضع ثوانٍ.")
    report = await HealthService(callback.bot).run()
    if callback.message:
        await callback.message.edit_text(render_health_report(report), reply_markup=health_keyboard())


@router.callback_query(F.data == "admin:smoke_tests")
async def smoke_tests_page(callback: CallbackQuery) -> None:
    if await _deny(callback, "view_statistics"):
        return
    await callback.answer("جارٍ تشغيل الاختبارات...")
    if callback.message:
        await callback.message.edit_text("🧪 <b>جارٍ تشغيل اختبارات الاستقرار...</b>")
    report = await SmokeTestService().run()
    if callback.message:
        await callback.message.edit_text(render_smoke_report(report), reply_markup=health_keyboard())


@router.callback_query(F.data == "admin:maintenance")
async def maintenance_page(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_maintenance"):
        return
    async with AsyncSessionLocal() as session:
        enabled = bool(await SettingsService(session).get("maintenance_mode", False))
    text = f"🛠 <b>وضع الصيانة</b>\n━━━━━━━━━━━━━━━━━━\n\nالحالة الحالية: <b>{'مفعّل 🔴' if enabled else 'متوقف 🟢'}</b>\n\nعند تفعيله سيبقى المشرفون قادرين على استخدام لوحة الإدارة."
    if callback.message:
        await callback.message.edit_text(text, reply_markup=maintenance_keyboard(enabled))
    await callback.answer()


@router.callback_query(F.data == "admin:maintenance:toggle")
async def toggle_maintenance(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_maintenance"):
        return
    async with AsyncSessionLocal() as session:
        service = SettingsService(session)
        old = await service.get("maintenance_mode", False)
        setting = await service.toggle_bool("maintenance_mode")
        enabled = setting.value.lower() == "true"
        await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="maintenance_toggled", target_type="system", target_id="maintenance_mode", old_data=old, new_data=enabled)
    if callback.message:
        await callback.message.edit_text(f"🛠 <b>وضع الصيانة</b>\n━━━━━━━━━━━━━━━━━━\n\nالحالة الحالية: <b>{'مفعّل 🔴' if enabled else 'متوقف 🟢'}</b>", reply_markup=maintenance_keyboard(enabled))
    await callback.answer("تم تحديث وضع الصيانة.")


@router.callback_query(F.data == "admin:challenges")
async def challenges_page(callback: CallbackQuery) -> None:
    if await _deny(callback, "manage_readings"):
        return
    if callback.message:
        await callback.message.edit_text("📚 <b>مركز إدارة التحديات</b>\n━━━━━━━━━━━━━━━━━━\n\nأنشئ تحديات القراءة وتابعها وعدّل بياناتها من هنا.", reply_markup=challenges_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin:close")
async def close_dashboard(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if await _deny(callback):
        return
    if callback.message:
        await callback.message.edit_text("✅ تم إغلاق لوحة الإدارة.\n\nيمكن فتحها مجددًا بالأمر /admin")
    await callback.answer()


@router.callback_query(F.data.in_({"admin:daily_posts", "admin:sources", "admin:users", "admin:points", "admin:notifications", "admin:channels", "admin:statistics", "admin:backups"}))
async def placeholder(callback: CallbackQuery) -> None:
    if await _deny(callback):
        return
    await callback.answer("سيتم تنفيذ هذا القسم في خطوته المخصصة.", show_alert=True)
