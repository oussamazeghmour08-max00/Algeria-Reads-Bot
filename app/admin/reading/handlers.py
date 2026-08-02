import html

from aiogram import F, Router
from aiogram.types import CallbackQuery

from app.admin.reading.keyboards import challenge_picker_keyboard, delete_confirm_keyboard, post_actions_keyboard, posts_keyboard, reading_menu_keyboard
from app.admin.reading.service import AdminReadingService
from app.admin.services.audit_log_service import AuditLogService
from app.admin.services.permission_service import PermissionService
from app.database.session import AsyncSessionLocal

router = Router()


async def allowed(user_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        return await PermissionService(session).has_permission(user_id, "manage_readings")


async def guard(callback: CallbackQuery) -> bool:
    if not await allowed(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية إدارة القراءات.", show_alert=True)
        return False
    return True


def post_text(post) -> str:
    status = "منشورة" if post.is_published else "مسودة"
    open_status = "مفتوحة" if post.is_open else "مغلقة"
    pages = "غير محددة"
    if post.pages_from is not None and post.pages_to is not None:
        pages = f"{post.pages_from} - {post.pages_to}"
    return (
        "📖 <b>تفاصيل القراءة</b>\n━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 <code>#{post.id}</code>\n"
        f"📝 <b>{html.escape(post.title or 'قراءة بلا عنوان')}</b>\n"
        f"📅 اليوم {post.day_number} — {post.reading_date}\n📄 الصفحات: {pages}\n"
        f"🏆 XP: {post.xp_reward}\n📌 الحالة: {status}\n✅ الإكمالات: {open_status}"
    )


@router.callback_query(F.data == "admin:daily_posts")
async def menu(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    if callback.message:
        await callback.message.edit_text("📖 <b>إدارة القراءات</b>\n━━━━━━━━━━━━━━━━━━\n\nأنشئ قراءة جديدة أو تابع القراءات الحالية والمسودات.", reply_markup=reading_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin:reading:create")
async def create(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    async with AsyncSessionLocal() as session:
        challenges = await AdminReadingService(session).active_challenges()
    if callback.message:
        if challenges:
            await callback.message.edit_text("➕ <b>إنشاء قراءة</b>\n\nاختر التحدي المرتبط بالقراءة:", reply_markup=challenge_picker_keyboard(challenges))
        else:
            await callback.message.edit_text("⚠️ لا يوجد تحدٍ نشط. أنشئ أو فعّل تحديًا أولًا.", reply_markup=reading_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data.in_({"admin:reading:current", "admin:reading:drafts", "admin:reading:archive"}))
async def listing(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    async with AsyncSessionLocal() as session:
        service = AdminReadingService(session)
        if callback.data == "admin:reading:current":
            current = await service.current()
            posts = [current] if current else []
            title = "📤 القراءة الحالية"
        elif callback.data == "admin:reading:drafts":
            posts = await service.drafts(); title = "📝 المسودات"
        else:
            posts = await service.archive(); title = "📚 أرشيف القراءات"
    if callback.message:
        await callback.message.edit_text(f"{title}\n━━━━━━━━━━━━━━━━━━\n\n" + ("اختر قراءة لعرض التفاصيل." if posts else "لا توجد قراءات هنا بعد."), reply_markup=posts_keyboard(posts))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:reading:view:"))
async def view(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    post_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        post = await AdminReadingService(session).get(post_id)
    if post is None:
        await callback.answer("القراءة غير موجودة.", show_alert=True); return
    if callback.message:
        await callback.message.edit_text(post_text(post), reply_markup=post_actions_keyboard(post))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:reading:toggle:"))
async def toggle(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    post_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        service = AdminReadingService(session)
        try: post = await service.toggle_open(post_id)
        except ValueError as error:
            await callback.answer(str(error), show_alert=True); return
        await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="reading_toggled", target_type="daily_post", target_id=str(post_id), new_data=str(post.is_open))
    if callback.message:
        await callback.message.edit_text(post_text(post), reply_markup=post_actions_keyboard(post))
    await callback.answer("تم تحديث حالة القراءة.")


@router.callback_query(F.data.startswith("admin:reading:report:"))
async def report(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    post_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        service = AdminReadingService(session); post = await service.get(post_id)
        if post is None:
            await callback.answer("القراءة غير موجودة.", show_alert=True); return
        data = await service.report(post_id)
    text = post_text(post) + f"\n\n📊 <b>التقرير</b>\n✅ المكتملون: <b>{data['completed']}</b>\n⭐ XP الموزعة: <b>{data['xp']}</b>"
    if callback.message: await callback.message.edit_text(text, reply_markup=post_actions_keyboard(post))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:reading:delete_confirm:"))
async def delete_confirm(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    post_id = int(callback.data.rsplit(":", 1)[-1])
    if callback.message: await callback.message.edit_text("⚠️ هل تريد حذف هذه المسودة نهائيًا؟", reply_markup=delete_confirm_keyboard(post_id))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:reading:delete:"))
async def delete(callback: CallbackQuery) -> None:
    if not await guard(callback): return
    post_id = int(callback.data.rsplit(":", 1)[-1])
    async with AsyncSessionLocal() as session:
        try: await AdminReadingService(session).delete_draft(post_id)
        except ValueError as error:
            await callback.answer(str(error), show_alert=True); return
        await AuditLogService(session).record(actor_telegram_id=callback.from_user.id, action="reading_draft_deleted", target_type="daily_post", target_id=str(post_id))
    if callback.message: await callback.message.edit_text("✅ تم حذف المسودة.", reply_markup=reading_menu_keyboard())
    await callback.answer("تم الحذف.")
