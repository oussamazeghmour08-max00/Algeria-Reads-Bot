from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ReadingLog(Base):
    __tablename__ = "reading_logs"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "daily_post_id",
            name="uq_reading_logs_user_daily_post",
        ),
        CheckConstraint(
            "xp_earned >= 0",
            name="ck_reading_logs_xp_earned",
        ),
        Index(
            "ix_reading_logs_user_reading_date",
            "user_id",
            "reading_date",
        ),
        Index(
            "ix_reading_logs_challenge_reading_date",
            "challenge_id",
            "reading_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    challenge_id: Mapped[int] = mapped_column(
        ForeignKey(
            "challenges.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    daily_post_id: Mapped[int] = mapped_column(
        ForeignKey(
            "daily_posts.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    reading_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    telegram_message_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    xp_earned: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    is_late: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    completed_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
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

    user: Mapped["User"] = relationship(
        "User",
        back_populates="reading_logs",
    )

    challenge: Mapped["Challenge"] = relationship(
        "Challenge",
        back_populates="reading_logs",
    )

    daily_post: Mapped["DailyPost"] = relationship(
        "DailyPost",
        back_populates="reading_logs",
    )

    def __repr__(self) -> str:
        return (
            f"<ReadingLog "
            f"id={self.id} "
            f"user_id={self.user_id} "
            f"challenge_id={self.challenge_id} "
            f"daily_post_id={self.daily_post_id} "
            f"reading_date={self.reading_date} "
            f"xp_earned={self.xp_earned}>"
        )