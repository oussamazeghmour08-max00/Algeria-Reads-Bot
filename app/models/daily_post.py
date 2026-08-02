from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class DailyPost(Base):
    __tablename__ = "daily_posts"

    __table_args__ = (
        UniqueConstraint(
            "challenge_id",
            "reading_date",
            name="uq_daily_posts_challenge_date",
        ),
        UniqueConstraint(
            "challenge_id",
            "day_number",
            name="uq_daily_posts_challenge_day",
        ),
        CheckConstraint(
            "day_number > 0",
            name="ck_daily_posts_day_number",
        ),
        UniqueConstraint(
            "chat_id",
            "message_id",
            name="uq_daily_posts_chat_message",
        ),
        CheckConstraint(
            "xp_reward >= 0",
            name="ck_daily_posts_xp_reward",
        ),
        CheckConstraint(
            "pages_from IS NULL OR pages_from >= 0",
            name="ck_daily_posts_pages_from",
        ),
        CheckConstraint(
            "pages_to IS NULL OR pages_to >= 0",
            name="ck_daily_posts_pages_to",
        ),
        CheckConstraint(
            "pages_from IS NULL OR pages_to IS NULL OR pages_to >= pages_from",
            name="ck_daily_posts_pages_range",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    challenge_id: Mapped[int] = mapped_column(
        ForeignKey(
            "challenges.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    day_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
    )

    # Kept for reports and backward compatibility. It is derived from
    # challenge.start_date + day_number - 1.
    reading_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    title: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    pages_from: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    pages_to: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    discussion_question: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    xp_reward: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    image_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # تصبح القيمتان متاحتين بعد نشر المنشور في تيليجرام.
    chat_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    message_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    discussion_chat_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    discussion_message_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    resources_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    resources_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    resources_file_type: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    resources_chat_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    resources_message_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    is_open: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    challenge: Mapped["Challenge"] = relationship(
        "Challenge",
        back_populates="daily_posts",
    )

    reading_logs: Mapped[list["ReadingLog"]] = relationship(
        "ReadingLog",
        back_populates="daily_post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"<DailyPost "
            f"id={self.id} "
            f"challenge_id={self.challenge_id} "
            f"day_number={self.day_number} "
            f"reading_date={self.reading_date} "
            f"is_published={self.is_published}>"
        )