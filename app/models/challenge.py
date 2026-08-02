from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Challenge(Base):
    __tablename__ = "challenges"

    __table_args__ = (
        CheckConstraint(
            "daily_xp >= 0",
            name="ck_challenges_daily_xp",
        ),
        Index(
            "ix_challenges_is_active",
            "is_active",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    daily_xp: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=10,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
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

    daily_posts: Mapped[list["DailyPost"]] = relationship(
        "DailyPost",
        back_populates="challenge",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    agenda_days: Mapped[list["ReadingAgendaDay"]] = relationship(
        "ReadingAgendaDay",
        back_populates="challenge",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    reading_logs: Mapped[list["ReadingLog"]] = relationship(
        "ReadingLog",
        back_populates="challenge",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"<Challenge id={self.id} "
            f"title={self.title!r} "
            f"active={self.is_active}>"
        )