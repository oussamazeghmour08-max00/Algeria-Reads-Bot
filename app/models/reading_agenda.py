from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ReadingAgendaDay(Base):
    __tablename__ = "reading_agenda_days"
    __table_args__ = (
        UniqueConstraint("challenge_id", "day_number", name="uq_agenda_challenge_day"),
        CheckConstraint("day_number > 0", name="ck_agenda_day_positive"),
        CheckConstraint("pages_from IS NULL OR pages_from >= 0", name="ck_agenda_pages_from"),
        CheckConstraint("pages_to IS NULL OR pages_to >= 0", name="ck_agenda_pages_to"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("challenges.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    pages_from: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pages_to: Mapped[int | None] = mapped_column(Integer, nullable=True)
    start_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    end_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quote: Mapped[str | None] = mapped_column(Text, nullable=True)
    agenda_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    challenge: Mapped["Challenge"] = relationship("Challenge", back_populates="agenda_days")
