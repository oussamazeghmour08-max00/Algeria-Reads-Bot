from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def cancel_daily_post_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                )
            ]
        ]
    )


def skip_discussion_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⏭ بدون سؤال",
                    callback_data=f"daily_post:skip_discussion:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                )
            ],
        ]
    )


def xp_keyboard(challenge_id: int, default_xp: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"⭐ استخدام {default_xp} XP",
                    callback_data=f"daily_post:default_xp:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                )
            ],
        ]
    )


def image_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⏭ بدون صورة",
                    callback_data=f"daily_post:skip_image:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                )
            ],
        ]
    )


def resources_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⏭ بدون موارد",
                    callback_data=f"daily_post:skip_resources:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                )
            ],
        ]
    )


def preview_keyboard(challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ حفظ ونشر",
                    callback_data=f"daily_post:publish_preview:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="💾 حفظ كمسودة",
                    callback_data=f"daily_post:save:{challenge_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔁 إعادة الإدخال",
                    callback_data=f"daily_post:restart:{challenge_id}",
                ),
                InlineKeyboardButton(
                    text="❌ إلغاء",
                    callback_data=f"daily_post:cancel:{challenge_id}",
                ),
            ],
        ]
    )


def draft_actions_keyboard(post_id: int, challenge_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 نشر المسودة",
                    callback_data=f"daily_post:publish:{post_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ العودة إلى التحدي",
                    callback_data=f"challenge:view:{challenge_id}",
                )
            ],
        ]
    )


def reader_keyboard(post_id: int, has_discussion: bool) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text="✅ أنهيت القراءة",
                callback_data=f"user:reading:complete:{post_id}",
            )
        ]
    ]
    if has_discussion:
        rows.append(
            [
                InlineKeyboardButton(
                    text="💬 سؤال النقاش",
                    callback_data=f"reading:discussion:{post_id}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)