from __future__ import annotations

import html
from datetime import date

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from app.core.config import settings
from app.database.session import AsyncSessionLocal
from app.keyboards.daily_post import (
    cancel_daily_post_keyboard,
    draft_actions_keyboard,
    image_keyboard,
    preview_keyboard,
    resources_keyboard,
    skip_discussion_keyboard,
    xp_keyboard,
)
from app.services.challenge_service import ChallengeService
from app.services.daily_post_service import DailyPostService
from app.states.daily_post import CreateDailyPostState
from app.utils.admin import is_admin
from app.utils.time import get_today

router = Router()


async def check_admin(telegram_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        return await is_admin(session=session, telegram_id=telegram_id)


def extract_last_int(callback_data: str | None) -> int | None:
    if not callback_data:
        return None
    try:
        return int(callback_data.rsplit(":", maxsplit=1)[1])
    except (ValueError, IndexError):
        return None


def preview_text(data: dict[str, object]) -> str:
    pages_from = data.get("pages_from")
    pages_to = data.get("pages_to")
    pages_text = (
        f"{pages_from} - {pages_to}"
        if pages_from is not None and pages_to is not None
        else "غير محددة"
    )
    question = data.get("discussion_question") or "لا يوجد"
    resources_text = data.get("resources_text")
    resources_file_type = data.get("resources_file_type")
    if resources_file_type == "document":
        resources_summary = "ملف / PDF"
    elif resources_file_type == "photo":
        resources_summary = "صورة"
    elif resources_text:
        resources_summary = str(resources_text)
    else:
        resources_summary = "لا توجد"

    return (
        "👁 <b>معاينة منشور اليوم</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📚 <b>{html.escape(str(data['challenge_title']))}</b>\n"
        f"📅 <code>{html.escape(str(data['reading_date']))}</code>\n\n"
        f"📝 <b>{html.escape(str(data['title']))}</b>\n\n"
        f"{html.escape(str(data['content']))}\n\n"
        f"📖 <b>الصفحات:</b> {pages_text}\n"
        f"🏆 <b>المكافأة:</b> {int(data['xp_reward'])} XP\n\n"
        "❓ <b>سؤال النقاش</b>\n"
        f"{html.escape(str(question))}\n\n"
        "📚 <b>الموارد</b>\n"
        f"{html.escape(resources_summary)}\n\n"
        "اختر حفظ المنشور كمسودة أو نشره الآن."
    )


def public_post_text(post: object, challenge_title: str) -> str:
    pages_text = (
        f"{post.pages_from} - {post.pages_to}"
        if post.pages_from is not None and post.pages_to is not None
        else "غير محددة"
    )

    parts = [
        f"📚 <b>{html.escape(challenge_title)}</b>",
        f"📅 <code>{post.reading_date:%d/%m/%Y}</code>",
        "",
        f"📝 <b>{html.escape(post.title or 'منشور اليوم')}</b>",
        "",
        html.escape(post.content),
        "",
        f"📖 <b>الصفحات:</b> {pages_text}",
        f"🏆 <b>المكافأة:</b> {post.xp_reward} XP",
    ]


    return "\n".join(parts)


def telegram_message_url(message: Message) -> str | None:
    username = getattr(message.chat, "username", None)
    if username:
        return f"https://t.me/{username}/{message.message_id}"

    chat_id = str(message.chat.id)
    if chat_id.startswith("-100"):
        return f"https://t.me/c/{chat_id[4:]}/{message.message_id}"

    return None


def published_post_keyboard(
    post_id: int,
    discussion_url: str | None = None,
    resources_url: str | None = None,
) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text="✅ أنهيت القراءة",
                callback_data=f"user:reading:complete:{post_id}",
            )
        ]
    ]


    if resources_url:
        rows.append(
            [
                InlineKeyboardButton(
                    text="📚 مصادر اليوم",
                    url=resources_url,
                )
            ]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_target_chat_id(setting_name: str, env_name: str) -> int:
    value = getattr(settings, setting_name, None)
    if value is None:
        raise ValueError(f"أضف {env_name} إلى ملف .env.")
    try:
        return int(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"قيمة {env_name} غير صحيحة.") from error


async def begin_wizard(
    callback: CallbackQuery,
    state: FSMContext,
    challenge_id: int,
) -> None:
    try:
        async with AsyncSessionLocal() as session:
            challenge = await ChallengeService(session).get_challenge(challenge_id)
            existing = await DailyPostService(session).get_today_post(challenge_id)
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return

    if not challenge.is_active:
        await callback.answer("لا يمكن إنشاء منشور لتحدٍ متوقف.", show_alert=True)
        return

    today = get_today()
    if not challenge.start_date <= today <= challenge.end_date:
        await callback.answer("اليوم خارج فترة هذا التحدي.", show_alert=True)
        return

    if existing is not None:
        status = "منشور" if existing.is_published else "مسودة"
        await callback.answer(
            f"توجد {status} لهذا التحدي اليوم بالفعل.",
            show_alert=True,
        )
        return

    await state.clear()
    await state.update_data(
        challenge_id=challenge.id,
        challenge_title=challenge.title,
        reading_date=today.isoformat(),
        default_xp=challenge.daily_xp,
    )
    await state.set_state(CreateDailyPostState.title)

    if callback.message is not None:
        await callback.message.edit_text(
            "📅 <b>إنشاء منشور اليوم</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📚 <b>{html.escape(challenge.title)}</b>\n\n"
            "أرسل عنوان المنشور.",
            reply_markup=cancel_daily_post_keyboard(challenge.id),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("challenge:daily_post:"))
async def start_daily_post(callback: CallbackQuery, state: FSMContext) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_last_int(callback.data)
    if challenge_id is None:
        await callback.answer("بيانات التحدي غير صالحة.", show_alert=True)
        return

    await begin_wizard(callback, state, challenge_id)


@router.callback_query(F.data.startswith("daily_post:restart:"))
async def restart_daily_post(callback: CallbackQuery, state: FSMContext) -> None:
    challenge_id = extract_last_int(callback.data)
    if challenge_id is None:
        await callback.answer("بيانات التحدي غير صالحة.", show_alert=True)
        return
    await begin_wizard(callback, state, challenge_id)


@router.message(CreateDailyPostState.title)
async def receive_title(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])

    if not value or len(value) > 200:
        await message.answer(
            "⚠️ أرسل عنوانًا من 1 إلى 200 حرف.",
            reply_markup=cancel_daily_post_keyboard(challenge_id),
        )
        return

    await state.update_data(title=value)
    await state.set_state(CreateDailyPostState.content)
    await message.answer(
        "📖 أرسل نص المنشور.",
        reply_markup=cancel_daily_post_keyboard(challenge_id),
    )


@router.message(CreateDailyPostState.content)
async def receive_content(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])

    if not value:
        await message.answer(
            "⚠️ نص المنشور مطلوب.",
            reply_markup=cancel_daily_post_keyboard(challenge_id),
        )
        return

    await state.update_data(content=value)
    await state.set_state(CreateDailyPostState.pages_from)
    await message.answer(
        "📖 أرسل رقم صفحة البداية.\n\n"
        "أرسل <code>-</code> إذا لم تكن هناك صفحات محددة.",
        reply_markup=cancel_daily_post_keyboard(challenge_id),
    )


@router.message(CreateDailyPostState.pages_from)
async def receive_pages_from(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])

    if value == "-":
        await state.update_data(pages_from=None, pages_to=None)
        await state.set_state(CreateDailyPostState.discussion_question)
        await message.answer(
            "❓ أرسل سؤال النقاش، أو اضغط بدون سؤال.",
            reply_markup=skip_discussion_keyboard(challenge_id),
        )
        return

    try:
        pages_from = int(value)
        if pages_from < 0:
            raise ValueError
    except ValueError:
        await message.answer(
            "⚠️ أرسل رقم صفحة صحيحًا أو <code>-</code>.",
            reply_markup=cancel_daily_post_keyboard(challenge_id),
        )
        return

    await state.update_data(pages_from=pages_from)
    await state.set_state(CreateDailyPostState.pages_to)
    await message.answer(
        "📖 أرسل رقم صفحة النهاية.",
        reply_markup=cancel_daily_post_keyboard(challenge_id),
    )


@router.message(CreateDailyPostState.pages_to)
async def receive_pages_to(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    pages_from = int(data["pages_from"])

    try:
        pages_to = int((message.text or "").strip())
        if pages_to < pages_from:
            raise ValueError
    except ValueError:
        await message.answer(
            "⚠️ صفحة النهاية يجب أن تكون رقمًا مساويًا لصفحة البداية أو أكبر منها.",
            reply_markup=cancel_daily_post_keyboard(challenge_id),
        )
        return

    await state.update_data(pages_to=pages_to)
    await state.set_state(CreateDailyPostState.discussion_question)
    await message.answer(
        "❓ أرسل سؤال النقاش، أو اضغط بدون سؤال.",
        reply_markup=skip_discussion_keyboard(challenge_id),
    )


@router.message(CreateDailyPostState.discussion_question)
async def receive_discussion_question(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    await state.update_data(
        discussion_question=(message.text or "").strip() or None
    )
    await state.set_state(CreateDailyPostState.xp_reward)
    await message.answer(
        "🏆 أرسل عدد نقاط XP، أو استخدم القيمة الافتراضية.",
        reply_markup=xp_keyboard(challenge_id, int(data["default_xp"])),
    )


@router.callback_query(F.data.startswith("daily_post:skip_discussion:"))
async def skip_discussion(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    await state.update_data(discussion_question=None)
    await state.set_state(CreateDailyPostState.xp_reward)

    if callback.message is not None:
        await callback.message.edit_text(
            "🏆 أرسل عدد نقاط XP، أو استخدم القيمة الافتراضية.",
            reply_markup=xp_keyboard(challenge_id, int(data["default_xp"])),
        )
    await callback.answer()


@router.message(CreateDailyPostState.xp_reward)
async def receive_xp(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])

    try:
        xp_reward = int((message.text or "").strip())
        if not 0 <= xp_reward <= 10_000:
            raise ValueError
    except ValueError:
        await message.answer(
            "⚠️ أرسل عددًا صحيحًا بين 0 و10000.",
            reply_markup=xp_keyboard(challenge_id, int(data["default_xp"])),
        )
        return

    await state.update_data(xp_reward=xp_reward)
    await state.set_state(CreateDailyPostState.image)
    await message.answer(
        "🖼 أرسل صورة المنشور، أو اضغط بدون صورة.",
        reply_markup=image_keyboard(challenge_id),
    )


@router.callback_query(F.data.startswith("daily_post:default_xp:"))
async def use_default_xp(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    await state.update_data(xp_reward=int(data["default_xp"]))
    await state.set_state(CreateDailyPostState.image)

    if callback.message is not None:
        await callback.message.edit_text(
            "🖼 أرسل صورة المنشور، أو اضغط بدون صورة.",
            reply_markup=image_keyboard(challenge_id),
        )
    await callback.answer()


@router.message(CreateDailyPostState.image, F.photo)
async def receive_image(message: Message, state: FSMContext) -> None:
    await state.update_data(image_file_id=message.photo[-1].file_id)
    await ask_for_resources(message, state)


@router.message(CreateDailyPostState.image)
async def reject_non_image(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await message.answer(
        "⚠️ أرسل صورة أو اضغط بدون صورة.",
        reply_markup=image_keyboard(int(data["challenge_id"])),
    )


@router.callback_query(F.data.startswith("daily_post:skip_image:"))
async def skip_image(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(image_file_id=None)
    if callback.message is not None:
        await ask_for_resources(callback.message, state)
    await callback.answer()


async def ask_for_resources(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    await state.set_state(CreateDailyPostState.resources)
    await message.answer(
        "📚 أرسل موارد اليوم كرابط أو نص أو ملف PDF/مستند أو صورة.\n\n"
        "يمكنك أيضًا المتابعة بدون موارد.",
        reply_markup=resources_keyboard(challenge_id),
    )


@router.message(CreateDailyPostState.resources, F.document)
async def receive_resources_document(message: Message, state: FSMContext) -> None:
    await state.update_data(
        resources_text=(message.caption or "").strip() or None,
        resources_file_id=message.document.file_id,
        resources_file_type="document",
    )
    await show_preview(message, state)


@router.message(CreateDailyPostState.resources, F.photo)
async def receive_resources_photo(message: Message, state: FSMContext) -> None:
    await state.update_data(
        resources_text=(message.caption or "").strip() or None,
        resources_file_id=message.photo[-1].file_id,
        resources_file_type="photo",
    )
    await show_preview(message, state)


@router.message(CreateDailyPostState.resources, F.text)
async def receive_resources_text(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    if not value:
        return
    await state.update_data(
        resources_text=value,
        resources_file_id=None,
        resources_file_type=None,
    )
    await show_preview(message, state)


@router.message(CreateDailyPostState.resources)
async def reject_resources(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await message.answer(
        "⚠️ أرسل نصًا أو رابطًا أو مستندًا أو صورة، أو اضغط بدون موارد.",
        reply_markup=resources_keyboard(int(data["challenge_id"])),
    )


@router.callback_query(F.data.startswith("daily_post:skip_resources:"))
async def skip_resources(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(
        resources_text=None,
        resources_file_id=None,
        resources_file_type=None,
    )
    if callback.message is not None:
        await show_preview(callback.message, state)
    await callback.answer()


async def show_preview(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await state.set_state(CreateDailyPostState.preview)
    await message.answer(
        preview_text(data),
        reply_markup=preview_keyboard(int(data["challenge_id"])),
    )


async def create_draft_from_state(state: FSMContext):
    data = await state.get_data()
    async with AsyncSessionLocal() as session:
        return await DailyPostService(session).create_draft(
            challenge_id=int(data["challenge_id"]),
            reading_date=date.fromisoformat(str(data["reading_date"])),
            title=str(data["title"]),
            content=str(data["content"]),
            pages_from=data.get("pages_from"),
            pages_to=data.get("pages_to"),
            discussion_question=data.get("discussion_question"),
            xp_reward=int(data["xp_reward"]),
            image_file_id=data.get("image_file_id"),
            resources_text=data.get("resources_text"),
            resources_file_id=data.get("resources_file_id"),
            resources_file_type=data.get("resources_file_type"),
        )


@router.callback_query(F.data.startswith("daily_post:save:"))
async def save_draft(callback: CallbackQuery, state: FSMContext) -> None:
    try:
        post = await create_draft_from_state(state)
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return

    challenge_id = post.challenge_id
    await state.clear()
    if callback.message is not None:
        await callback.message.edit_text(
            "✅ <b>تم حفظ المسودة</b>\n\n"
            f"🆔 رقم المنشور: <code>#{post.id}</code>\n"
            f"📅 التاريخ: <code>{post.reading_date}</code>",
            reply_markup=draft_actions_keyboard(post.id, challenge_id),
        )
    await callback.answer("تم حفظ المسودة.")


async def publish_existing_post(
    callback: CallbackQuery,
    bot: Bot,
    post_id: int,
) -> None:
    try:
        target_chat_id = get_target_chat_id("daily_post_chat_id", "DAILY_POST_CHAT_ID")
        resources_chat_id = get_target_chat_id("resources_chat_id", "RESOURCES_CHAT_ID")
        async with AsyncSessionLocal() as session:
            service = DailyPostService(session)
            post = await service.get_post(post_id)
            challenge = await ChallengeService(session).get_challenge(
                post.challenge_id
            )
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return

    if post.is_published:
        await callback.answer("تم نشر هذا المنشور مسبقًا.", show_alert=True)
        return

    text = public_post_text(post, challenge.title)

    # ننشر منشور القراءة من دون Inline Keyboard حتى يعرض تيليجرام
    # شريط التعليقات الأصلي أسفل المنشور تلقائيًا.
    if post.image_file_id and len(text) <= 1024:
        sent = await bot.send_photo(
            target_chat_id,
            photo=post.image_file_id,
            caption=text,
        )
    elif post.image_file_id:
        await bot.send_photo(target_chat_id, photo=post.image_file_id)
        sent = await bot.send_message(
            target_chat_id,
            text,
        )
    else:
        sent = await bot.send_message(
            target_chat_id,
            text,
        )

    async with AsyncSessionLocal() as session:
        await DailyPostService(session).mark_published(
            post.id,
            chat_id=sent.chat.id,
            message_id=sent.message_id,
        )

    # زر المناقشة يفتح منشور القراءة نفسه؛ ومنه تظهر تعليقات المنشور
    # المرتبطة تلقائيًا بمجموعة المناقشة في تيليجرام.
    discussion_url = telegram_message_url(sent)
    resources_sent = None
    resources_url = None

    if post.resources_text or post.resources_file_id:
        resources_caption = (
            "📚 <b>مصادر اليوم</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📝 <b>{html.escape(post.title or 'قراءة اليوم')}</b>"
        )
        if post.resources_text:
            resources_caption += f"\n\n{html.escape(post.resources_text)}"

        if post.resources_file_type == "document" and post.resources_file_id:
            resources_sent = await bot.send_document(
                resources_chat_id,
                document=post.resources_file_id,
                caption=resources_caption[:1024],
            )
        elif post.resources_file_type == "photo" and post.resources_file_id:
            resources_sent = await bot.send_photo(
                resources_chat_id,
                photo=post.resources_file_id,
                caption=resources_caption[:1024],
            )
        else:
            resources_sent = await bot.send_message(
                resources_chat_id,
                resources_caption,
            )

        resources_url = telegram_message_url(resources_sent)
        async with AsyncSessionLocal() as session:
            await DailyPostService(session).mark_resources_published(
                post.id,
                resources_chat_id=resources_sent.chat.id,
                resources_message_id=resources_sent.message_id,
            )

    # نرسل أدوات القراءة في رسالة مستقلة حتى يبقى زر التعليقات الأصلي
    # ظاهرًا أسفل منشور القراءة.
    await bot.send_message(
        target_chat_id,
        "📌 <b>أدوات قراءة اليوم</b>",
        reply_markup=published_post_keyboard(
            post.id,
            resources_url=resources_url,
        ),
    )

    if callback.message is not None:
        await callback.message.edit_text(
            "✅ <b>تم نشر منشور اليوم بنجاح</b>\n\n"
            f"📚 {html.escape(challenge.title)}\n"
            f"🆔 رقم المنشور: <code>#{post.id}</code>\n"
            + (
                "📚 تم نشر الموارد وربط الزر بها."
                if resources_sent is not None
                else "📚 لا توجد موارد لهذا اليوم."
            ),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="⬅️ العودة إلى التحدي",
                            callback_data=f"challenge:view:{post.challenge_id}",
                        )
                    ]
                ]
            ),
        )
    await callback.answer("تم النشر.")


@router.callback_query(F.data.startswith("daily_post:publish_preview:"))
async def publish_preview(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
) -> None:
    try:
        post = await create_draft_from_state(state)
    except ValueError as error:
        await callback.answer(str(error), show_alert=True)
        return

    await state.clear()
    await publish_existing_post(callback, bot, post.id)


@router.callback_query(F.data.startswith("daily_post:publish:"))
async def publish_draft(callback: CallbackQuery, bot: Bot) -> None:
    post_id = extract_last_int(callback.data)
    if post_id is None:
        await callback.answer("بيانات المنشور غير صالحة.", show_alert=True)
        return

    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    await publish_existing_post(callback, bot, post_id)


@router.callback_query(F.data.startswith("daily_post:cancel:"))
async def cancel_daily_post(callback: CallbackQuery, state: FSMContext) -> None:
    challenge_id = extract_last_int(callback.data)
    await state.clear()

    if callback.message is not None and challenge_id is not None:
        await callback.message.edit_text(
            "❌ تم إلغاء إنشاء منشور اليوم.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="⬅️ العودة إلى التحدي",
                            callback_data=f"challenge:view:{challenge_id}",
                        )
                    ]
                ]
            ),
        )
    await callback.answer("تم الإلغاء.")