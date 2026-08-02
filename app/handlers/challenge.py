from datetime import date, datetime

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import case, distinct, func, select

from app.database.session import AsyncSessionLocal
from app.keyboards.admin import (
    back_to_challenges_keyboard,
    cancel_challenge_keyboard,
    challenge_details_keyboard,
    challenges_list_keyboard,
    challenges_menu_keyboard,
    confirm_delete_challenge_keyboard,
    edit_challenge_keyboard,
    cancel_edit_challenge_keyboard,
    challenge_statistics_keyboard,
)
from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.services.challenge_service import ChallengeService
from app.states.challenge import CreateChallengeState, EditChallengeState
from app.utils.admin import is_admin
from app.utils.time import get_today


router = Router()


async def check_admin(telegram_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        return await is_admin(
            session=session,
            telegram_id=telegram_id,
        )


def extract_challenge_id(callback_data: str | None) -> int | None:
    if not callback_data:
        return None

    try:
        return int(callback_data.rsplit(":", maxsplit=1)[1])
    except (IndexError, ValueError):
        return None


def challenge_card_text(challenge: object) -> str:
    status_text = (
        "🟢 نشط"
        if challenge.is_active
        else "🔴 متوقف"
    )

    description_text = (
        challenge.description
        if challenge.description
        else "لم تتم إضافة وصف"
    )

    duration_days = (
        challenge.end_date - challenge.start_date
    ).days + 1

    return (
        f"📚 <b>{challenge.title}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 رقم التحدي: <code>#{challenge.id}</code>\n"
        f"📌 الحالة: {status_text}\n\n"
        "📝 <b>الوصف</b>\n"
        f"{description_text}\n\n"
        "🗓 <b>الفترة الزمنية</b>\n"
        f"البداية: <code>{challenge.start_date:%d/%m/%Y}</code>\n"
        f"النهاية: <code>{challenge.end_date:%d/%m/%Y}</code>\n"
        f"المدة: <b>{duration_days} يومًا</b>\n\n"
        "🏆 <b>نظام المكافآت</b>\n"
        f"المكافأة اليومية: <b>{challenge.daily_xp} XP</b>"
    )


@router.callback_query(F.data == "challenge:create")
async def start_create_challenge(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    await state.clear()
    await state.set_state(CreateChallengeState.title)

    if callback.message is not None:
        await callback.message.edit_text(
            "➕ <b>إنشاء تحدٍ جديد</b>\n\n"
            "أرسل عنوان التحدي.\n\n"
            "مثال:\n"
            "<code>تحدي القراءة الصيفي</code>",
            reply_markup=cancel_challenge_keyboard(),
        )

    await callback.answer()


@router.message(CreateChallengeState.title)
async def receive_challenge_title(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    if not await check_admin(message.from_user.id):
        await state.clear()
        return

    title = (message.text or "").strip()

    if not title:
        await message.answer(
            "⚠️ أرسل عنوانًا نصيًا صحيحًا.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    if len(title) > 150:
        await message.answer(
            "⚠️ العنوان طويل جدًا.\n"
            "يجب ألا يتجاوز 150 حرفًا.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    await state.update_data(title=title)
    await state.set_state(CreateChallengeState.description)

    await message.answer(
        "📖 أرسل وصف التحدي.\n\n"
        "أرسل علامة ناقص <code>-</code> إذا لم ترد إضافة وصف.",
        reply_markup=cancel_challenge_keyboard(),
    )


@router.message(CreateChallengeState.description)
async def receive_challenge_description(
    message: Message,
    state: FSMContext,
) -> None:
    description_text = (message.text or "").strip()

    if not description_text:
        await message.answer(
            "⚠️ أرسل الوصف أو علامة <code>-</code>.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    description = None if description_text == "-" else description_text

    await state.update_data(description=description)
    await state.set_state(CreateChallengeState.start_date)

    await message.answer(
        "📅 أرسل تاريخ بداية التحدي بهذا الشكل:\n\n"
        "<code>2026-08-01</code>",
        reply_markup=cancel_challenge_keyboard(),
    )


@router.message(CreateChallengeState.start_date)
async def receive_challenge_start_date(
    message: Message,
    state: FSMContext,
) -> None:
    text = (message.text or "").strip()

    try:
        start_date = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        await message.answer(
            "⚠️ صيغة التاريخ غير صحيحة.\n\n"
            "استخدم الشكل:\n"
            "<code>2026-08-01</code>",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    await state.update_data(start_date=start_date.isoformat())
    await state.set_state(CreateChallengeState.end_date)

    await message.answer(
        "📅 أرسل تاريخ نهاية التحدي بهذا الشكل:\n\n"
        "<code>2026-08-31</code>",
        reply_markup=cancel_challenge_keyboard(),
    )


@router.message(CreateChallengeState.end_date)
async def receive_challenge_end_date(
    message: Message,
    state: FSMContext,
) -> None:
    text = (message.text or "").strip()

    try:
        end_date = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        await message.answer(
            "⚠️ صيغة التاريخ غير صحيحة.\n\n"
            "استخدم الشكل:\n"
            "<code>2026-08-31</code>",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    data = await state.get_data()
    start_date = datetime.strptime(
        data["start_date"],
        "%Y-%m-%d",
    ).date()

    if end_date < start_date:
        await message.answer(
            "⚠️ تاريخ النهاية لا يمكن أن يكون قبل تاريخ البداية.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    await state.update_data(end_date=end_date.isoformat())
    await state.set_state(CreateChallengeState.daily_xp)

    await message.answer(
        "⭐ أرسل عدد نقاط XP اليومية.\n\n"
        "مثال:\n"
        "<code>10</code>",
        reply_markup=cancel_challenge_keyboard(),
    )


@router.message(CreateChallengeState.daily_xp)
async def receive_challenge_daily_xp(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    text = (message.text or "").strip()

    try:
        daily_xp = int(text)
    except ValueError:
        await message.answer(
            "⚠️ أرسل عددًا صحيحًا فقط.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    if daily_xp < 0:
        await message.answer(
            "⚠️ نقاط XP لا يمكن أن تكون سالبة.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    if daily_xp > 10_000:
        await message.answer(
            "⚠️ عدد نقاط XP كبير جدًا.",
            reply_markup=cancel_challenge_keyboard(),
        )
        return

    data = await state.get_data()
    start_date = datetime.strptime(
        data["start_date"],
        "%Y-%m-%d",
    ).date()
    end_date = datetime.strptime(
        data["end_date"],
        "%Y-%m-%d",
    ).date()

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.create_challenge(
                title=data["title"],
                description=data.get("description"),
                start_date=start_date,
                end_date=end_date,
                daily_xp=daily_xp,
            )
    except ValueError as error:
        await message.answer(
            f"⚠️ {error}",
            reply_markup=cancel_challenge_keyboard(),
        )
        return
    except Exception:
        await message.answer(
            "❌ حدث خطأ أثناء حفظ التحدي.\n"
            "تحقق من الطرفية ثم أعد المحاولة.",
            reply_markup=challenges_menu_keyboard(),
        )
        await state.clear()
        raise

    await state.clear()

    await message.answer(
        "✅ <b>تم إنشاء التحدي بنجاح</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"{challenge_card_text(challenge)}",
        reply_markup=back_to_challenges_keyboard(),
    )


@router.callback_query(F.data == "challenge:list")
async def list_challenges(
    callback: CallbackQuery,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    async with AsyncSessionLocal() as session:
        service = ChallengeService(session)
        challenges = await service.get_all_challenges()

    if not challenges:
        text = (
            "📚 <b>التحديات</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "لا توجد تحديات حتى الآن."
        )
    else:
        lines = [
            "📚 <b>التحديات</b>",
            "━━━━━━━━━━━━━━━━━━",
            "",
            "اختر التحدي الذي تريد إدارته:",
            "",
        ]

        for challenge in challenges:
            status_icon = "🟢" if challenge.is_active else "🔴"
            lines.extend(
                [
                    f"{status_icon} <b>#{challenge.id}</b>",
                    challenge.title,
                    (
                        f"{challenge.start_date:%d/%m}"
                        f" ← {challenge.end_date:%d/%m}"
                    ),
                    "",
                ]
            )

        text = "\n".join(lines).rstrip()

    if callback.message is not None:
        await callback.message.edit_text(
            text,
            reply_markup=challenges_list_keyboard(challenges),
        )

    await callback.answer()


@router.callback_query(F.data.startswith("challenge:view:"))
async def view_challenge(callback: CallbackQuery) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)

    if challenge_id is None:
        await callback.answer(
            "بيانات التحدي غير صالحة.",
            show_alert=True,
        )
        return

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.get_challenge(challenge_id)
    except ValueError:
        await callback.answer(
            "لم يتم العثور على التحدي.",
            show_alert=True,
        )
        return

    if callback.message is not None:
        await callback.message.edit_text(
            challenge_card_text(challenge),
            reply_markup=challenge_details_keyboard(
                challenge_id=challenge.id,
                is_active=challenge.is_active,
            ),
        )

    await callback.answer()


@router.callback_query(F.data.startswith("challenge:toggle:"))
async def toggle_challenge(callback: CallbackQuery) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)

    if challenge_id is None:
        await callback.answer(
            "بيانات التحدي غير صالحة.",
            show_alert=True,
        )
        return

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.get_challenge(challenge_id)

            if challenge.is_active:
                challenge = await service.deactivate_challenge(
                    challenge_id,
                )
                result_text = "⛔ تم إيقاف التحدي."
            else:
                challenge = await service.activate_challenge(
                    challenge_id,
                )
                result_text = "✅ تم تفعيل التحدي."
    except ValueError:
        await callback.answer(
            "لم يتم العثور على التحدي.",
            show_alert=True,
        )
        return
    except Exception:
        await callback.answer(
            "حدث خطأ أثناء تغيير حالة التحدي.",
            show_alert=True,
        )
        raise

    if callback.message is not None:
        await callback.message.edit_text(
            challenge_card_text(challenge),
            reply_markup=challenge_details_keyboard(
                challenge_id=challenge.id,
                is_active=challenge.is_active,
            ),
        )

    await callback.answer(result_text)


@router.callback_query(F.data.startswith("challenge:delete:"))
async def request_delete_challenge(
    callback: CallbackQuery,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)

    if challenge_id is None:
        await callback.answer(
            "بيانات التحدي غير صالحة.",
            show_alert=True,
        )
        return

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.get_challenge(challenge_id)
    except ValueError:
        await callback.answer(
            "لم يتم العثور على التحدي.",
            show_alert=True,
        )
        return

    if callback.message is not None:
        await callback.message.edit_text(
            "⚠️ <b>تأكيد حذف التحدي</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📚 <b>{challenge.title}</b>\n"
            f"🆔 رقم التحدي: <code>#{challenge.id}</code>\n\n"
            "هل أنت متأكد من حذف هذا التحدي؟\n\n"
            "❗ لا يمكن التراجع عن هذه العملية.",
            reply_markup=confirm_delete_challenge_keyboard(
                challenge.id,
            ),
        )

    await callback.answer()


@router.callback_query(
    F.data.startswith("challenge:delete_confirm:")
)
async def confirm_delete_challenge(
    callback: CallbackQuery,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)

    if challenge_id is None:
        await callback.answer(
            "بيانات التحدي غير صالحة.",
            show_alert=True,
        )
        return

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.get_challenge(challenge_id)
            challenge_title = challenge.title
            await service.delete_challenge(challenge_id)
    except ValueError:
        await callback.answer(
            "التحدي غير موجود أو تم حذفه مسبقًا.",
            show_alert=True,
        )
        return
    except Exception:
        await callback.answer(
            "تعذر حذف التحدي.",
            show_alert=True,
        )
        raise

    async with AsyncSessionLocal() as session:
        service = ChallengeService(session)
        challenges = await service.get_all_challenges()

    if callback.message is not None:
        await callback.message.edit_text(
            "✅ <b>تم حذف التحدي بنجاح</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📚 {challenge_title}\n"
            f"🆔 رقم التحدي: <code>#{challenge_id}</code>",
            reply_markup=challenges_list_keyboard(challenges),
        )

    await callback.answer("تم حذف التحدي.")


@router.callback_query(F.data.startswith("challenge:edit:"))
async def edit_challenge_menu(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)
    if challenge_id is None:
        await callback.answer("بيانات التحدي غير صالحة.", show_alert=True)
        return

    await state.clear()

    try:
        async with AsyncSessionLocal() as session:
            challenge = await ChallengeService(session).get_challenge(challenge_id)
    except ValueError:
        await callback.answer("لم يتم العثور على التحدي.", show_alert=True)
        return

    if callback.message is not None:
        await callback.message.edit_text(
            "✏️ <b>تعديل التحدي</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📚 <b>{challenge.title}</b>\n\n"
            "اختر الحقل الذي تريد تعديله:",
            reply_markup=edit_challenge_keyboard(challenge.id),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("challenge:edit_field:"))
async def choose_edit_field(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    parts = (callback.data or "").split(":")
    if len(parts) != 4:
        await callback.answer("بيانات التعديل غير صالحة.", show_alert=True)
        return

    try:
        challenge_id = int(parts[2])
    except ValueError:
        await callback.answer("رقم التحدي غير صالح.", show_alert=True)
        return

    field = parts[3]
    allowed = {"title", "description", "start_date", "end_date", "daily_xp"}
    if field not in allowed:
        await callback.answer("الحقل غير صالح.", show_alert=True)
        return

    try:
        async with AsyncSessionLocal() as session:
            challenge = await ChallengeService(session).get_challenge(challenge_id)
    except ValueError:
        await callback.answer("لم يتم العثور على التحدي.", show_alert=True)
        return

    current_values = {
        "title": challenge.title,
        "description": challenge.description or "لا يوجد وصف",
        "start_date": challenge.start_date.strftime("%Y-%m-%d"),
        "end_date": challenge.end_date.strftime("%Y-%m-%d"),
        "daily_xp": f"{challenge.daily_xp} XP",
    }
    prompts = {
        "title": "📝 أرسل العنوان الجديد.",
        "description": "📖 أرسل الوصف الجديد.\n\nأرسل <code>-</code> لحذف الوصف.",
        "start_date": "📅 أرسل تاريخ البداية الجديد بصيغة <code>YYYY-MM-DD</code>.",
        "end_date": "📅 أرسل تاريخ النهاية الجديد بصيغة <code>YYYY-MM-DD</code>.",
        "daily_xp": "⭐ أرسل عدد نقاط XP اليومية الجديدة.",
    }

    await state.set_state(EditChallengeState.value)
    await state.update_data(challenge_id=challenge_id, edit_field=field)

    if callback.message is not None:
        await callback.message.edit_text(
            f"{prompts[field]}\n\n"
            f"القيمة الحالية:\n<code>{current_values[field]}</code>",
            reply_markup=cancel_edit_challenge_keyboard(challenge_id),
        )
    await callback.answer()


@router.message(EditChallengeState.value)
async def receive_edit_value(message: Message, state: FSMContext) -> None:
    if message.from_user is None or not await check_admin(message.from_user.id):
        await state.clear()
        return

    data = await state.get_data()
    challenge_id = int(data["challenge_id"])
    field = data["edit_field"]
    value = (message.text or "").strip()

    if not value:
        await message.answer("⚠️ أرسل قيمة صحيحة.", reply_markup=cancel_edit_challenge_keyboard(challenge_id))
        return

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            if field == "title":
                challenge = await service.update_challenge(challenge_id=challenge_id, title=value)
            elif field == "description":
                challenge = await service.update_description(
                    challenge_id,
                    None if value == "-" else value,
                )
            elif field == "start_date":
                parsed = datetime.strptime(value, "%Y-%m-%d").date()
                challenge = await service.update_challenge(challenge_id=challenge_id, start_date=parsed)
            elif field == "end_date":
                parsed = datetime.strptime(value, "%Y-%m-%d").date()
                challenge = await service.update_challenge(challenge_id=challenge_id, end_date=parsed)
            else:
                xp = int(value)
                if xp > 10_000:
                    raise ValueError("عدد نقاط XP كبير جدًا.")
                challenge = await service.update_challenge(challenge_id=challenge_id, daily_xp=xp)
    except ValueError as error:
        await message.answer(
            f"⚠️ {error}",
            reply_markup=cancel_edit_challenge_keyboard(challenge_id),
        )
        return

    await state.clear()
    await message.answer(
        "✅ <b>تم تحديث التحدي بنجاح</b>\n\n" + challenge_card_text(challenge),
        reply_markup=challenge_details_keyboard(challenge.id, challenge.is_active),
    )


@router.callback_query(F.data.startswith("challenge:statistics:"))
async def challenge_statistics(callback: CallbackQuery) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    challenge_id = extract_challenge_id(callback.data)
    if challenge_id is None:
        await callback.answer("بيانات التحدي غير صالحة.", show_alert=True)
        return

    today = get_today()

    try:
        async with AsyncSessionLocal() as session:
            service = ChallengeService(session)
            challenge = await service.get_challenge(challenge_id)

            stats_result = await session.execute(
                select(
                    func.count(distinct(ReadingLog.user_id)),
                    func.count(ReadingLog.id),
                    func.coalesce(func.sum(ReadingLog.xp_earned), 0),
                    func.coalesce(
                        func.sum(
                            case(
                                (ReadingLog.is_late.is_(True), 1),
                                else_=0,
                            )
                        ),
                        0,
                    ),
                ).where(ReadingLog.challenge_id == challenge_id)
            )
            participants, completions, total_xp, late_count = stats_result.one()

            today_result = await session.execute(
                select(
                    func.count(distinct(ReadingLog.user_id)),
                    func.count(ReadingLog.id),
                    func.coalesce(func.sum(ReadingLog.xp_earned), 0),
                ).where(
                    ReadingLog.challenge_id == challenge_id,
                    ReadingLog.reading_date == today,
                )
            )
            today_participants, today_completions, today_xp = today_result.one()

            posts_result = await session.execute(
                select(func.count(DailyPost.id)).where(
                    DailyPost.challenge_id == challenge_id
                )
            )
            posts_count = posts_result.scalar_one()

            top_reader_result = await session.execute(
                select(
                    ReadingLog.user_id,
                    func.coalesce(
                        func.sum(ReadingLog.xp_earned),
                        0,
                    ).label("reader_xp"),
                    func.count(ReadingLog.id).label("reader_reads"),
                )
                .where(ReadingLog.challenge_id == challenge_id)
                .group_by(ReadingLog.user_id)
                .order_by(
                    func.sum(ReadingLog.xp_earned).desc(),
                    func.count(ReadingLog.id).desc(),
                    ReadingLog.user_id.asc(),
                )
                .limit(1)
            )
            top_reader = top_reader_result.one_or_none()
    except ValueError:
        await callback.answer(
            "لم يتم العثور على التحدي.",
            show_alert=True,
        )
        return
    except Exception:
        await callback.answer(
            "حدث خطأ أثناء تحميل الإحصائيات.",
            show_alert=True,
        )
        raise

    duration_days = max(
        (challenge.end_date - challenge.start_date).days + 1,
        1,
    )

    if today < challenge.start_date:
        elapsed_days = 0
        remaining_days = duration_days
        time_progress = 0.0
        period_status = "⏳ لم يبدأ بعد"
    elif today > challenge.end_date:
        elapsed_days = duration_days
        remaining_days = 0
        time_progress = 100.0
        period_status = "🏁 انتهى"
    else:
        elapsed_days = (today - challenge.start_date).days + 1
        remaining_days = max((challenge.end_date - today).days, 0)
        time_progress = min(
            (elapsed_days / duration_days) * 100,
            100.0,
        )
        period_status = "🟢 جارٍ الآن"

    daily_average = (
        completions / elapsed_days
        if elapsed_days > 0
        else 0.0
    )

    expected_completions = participants * posts_count
    completion_rate = (
        min((completions / expected_completions) * 100, 100.0)
        if expected_completions > 0
        else 0.0
    )

    if expected_completions == 0:
        completion_indicator = "⚪"
    elif completion_rate >= 80:
        completion_indicator = "🟢"
    elif completion_rate >= 50:
        completion_indicator = "🟡"
    else:
        completion_indicator = "🔴"

    if top_reader is None:
        top_reader_text = "لا يوجد حتى الآن"
    else:
        top_user_id, top_xp, top_reads = top_reader
        top_reader_text = (
            f"القارئ <code>#{top_user_id}</code> — "
            f"<b>{top_xp} XP</b> / {top_reads} قراءة"
        )

    progress_slots = 10
    filled_slots = min(
        int(round((time_progress / 100) * progress_slots)),
        progress_slots,
    )
    progress_bar = (
        "█" * filled_slots
        + "░" * (progress_slots - filled_slots)
    )

    refreshed_at = datetime.now().strftime("%H:%M:%S")

    text = (
        "📊 <b>إحصائيات التحدي</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📚 <b>{challenge.title}</b>\n"
        f"🆔 <code>#{challenge.id}</code>\n"
        f"📌 الحالة: {period_status}\n\n"
        "👥 <b>المشاركون</b>\n"
        f"• الإجمالي: <b>{participants}</b>\n"
        f"• اليوم: <b>{today_participants}</b>\n\n"
        "📖 <b>القراءة</b>\n"
        f"• العمليات: <b>{completions}</b>\n"
        f"• اليوم: <b>{today_completions}</b>\n"
        f"• المتأخرة: <b>{late_count}</b>\n"
        f"• متوسط اليوم: <b>{daily_average:.1f}</b>\n"
        f"• نسبة الإكمال: {completion_indicator} <b>{completion_rate:.1f}%</b>\n\n"
        "🏆 <b>النقاط</b>\n"
        f"• إجمالي XP: <b>{total_xp}</b>\n"
        f"• XP اليوم: <b>{today_xp}</b>\n\n"
        "🔥 <b>المتصدر</b>\n"
        f"{top_reader_text}\n\n"
        "🗓 <b>التحدي</b>\n"
        f"• المنشورات: <b>{posts_count}</b>\n"
        f"• المدة: <b>{duration_days}</b> يومًا\n"
        f"• المنقضي: <b>{elapsed_days}</b> يومًا\n"
        f"• المتبقي: <b>{remaining_days}</b> يومًا\n\n"
        "📈 <b>تقدم المدة</b>\n"
        f"<code>{progress_bar}</code> <b>{time_progress:.0f}%</b>\n\n"
        "🕒 <b>آخر تحديث</b>\n"
        f"<code>{refreshed_at}</code>"
    )

    if callback.message is not None:
        try:
            await callback.message.edit_text(
                text,
                reply_markup=challenge_statistics_keyboard(challenge_id),
            )
        except TelegramBadRequest as error:
            if "message is not modified" not in str(error):
                raise

    await callback.answer("تم تحديث الإحصائيات.")


@router.callback_query(F.data == "challenge:cancel")
async def cancel_challenge_process(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if not await check_admin(callback.from_user.id):
        await callback.answer("ليس لديك صلاحية.", show_alert=True)
        return

    await state.clear()

    if callback.message is not None:
        await callback.message.edit_text(
            "📚 <b>إدارة التحديات</b>\n\n"
            "تم إلغاء العملية.\n"
            "اختر العملية التي تريد تنفيذها:",
            reply_markup=challenges_menu_keyboard(),
        )

    await callback.answer("تم إلغاء العملية.")