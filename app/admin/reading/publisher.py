import html

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.core.config import settings
from app.database.session import AsyncSessionLocal
from app.models.daily_post import DailyPost
from app.services.daily_post_service import DailyPostService


def _text(post: DailyPost) -> str:
    lines = ["📖 <b>قراءة اليوم</b>", "━━━━━━━━━━━━━━━━━━", "", f"<b>{html.escape(post.title or 'قراءة اليوم')}</b>", "", html.escape(post.content)]
    if post.pages_from is not None or post.pages_to is not None:
        pages = f"{post.pages_from or ''} - {post.pages_to or ''}".strip(" -")
        lines += ["", f"📄 الصفحات: <b>{pages}</b>"]
    lines += ["", f"⏱ المدة: <b>{post.duration_minutes} دقيقة</b>", f"⭐ المكافأة: <b>{post.xp_reward} XP</b>"]
    return "\n".join(lines)


def _message_url(chat_id: int, message_id: int) -> str | None:
    raw = str(chat_id)
    if raw.startswith("-100"):
        return f"https://t.me/c/{raw[4:]}/{message_id}"
    return None


async def publish_reading(bot: Bot, post_id: int) -> DailyPost:
    async with AsyncSessionLocal() as session:
        service = DailyPostService(session)
        post = await service.get_post(post_id)
        if post.is_published:
            return post
        text = _text(post)
        if post.image_file_id and len(text) <= 1024:
            sent = await bot.send_photo(settings.daily_post_chat_id, photo=post.image_file_id, caption=text)
        elif post.image_file_id:
            await bot.send_photo(settings.daily_post_chat_id, photo=post.image_file_id)
            sent = await bot.send_message(settings.daily_post_chat_id, text)
        else:
            sent = await bot.send_message(settings.daily_post_chat_id, text)
        await service.mark_published(post.id, chat_id=sent.chat.id, message_id=sent.message_id)

    resources_url = None
    if post.resources_text:
        resource_msg = await bot.send_message(settings.resources_chat_id, f"📚 <b>مصادر اليوم</b>\n━━━━━━━━━━━━━━━━━━\n\n{html.escape(post.resources_text)}")
        resources_url = _message_url(resource_msg.chat.id, resource_msg.message_id)
        async with AsyncSessionLocal() as session:
            await DailyPostService(session).mark_resources_published(post.id, resources_chat_id=resource_msg.chat.id, resources_message_id=resource_msg.message_id)

    rows = [[InlineKeyboardButton(text="✅ أنهيت القراءة", callback_data=f"user:reading:complete:{post.id}")]]
    if resources_url:
        rows.append([InlineKeyboardButton(text="📚 المصادر", url=resources_url)])
    await bot.send_message(settings.daily_post_chat_id, "📌 <b>أدوات قراءة اليوم</b>", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    return post
