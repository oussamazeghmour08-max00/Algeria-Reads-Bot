from __future__ import annotations

from dataclasses import dataclass

from app.dashboard.models import DashboardSnapshot, DashboardStatus


@dataclass(frozen=True, slots=True)
class SmartCardMessage:
    """One short, state-aware callout shown on the dashboard."""

    icon: str
    title: str
    body: str | None = None

    def as_lines(self) -> list[str]:
        lines = [f"{self.icon} <b>{self.title}</b>"]
        if self.body:
            lines.append(self.body)
        return lines


def build_smart_card(snapshot: DashboardSnapshot) -> SmartCardMessage:
    """Select the most useful dashboard message for the reader's current state."""
    if snapshot.status == DashboardStatus.NO_CHALLENGE:
        return SmartCardMessage(
            "💡",
            "لا يوجد تحدٍ نشط الآن",
            "تابعنا لمعرفة موعد التحدي القادم.",
        )

    if snapshot.status == DashboardStatus.POST_NOT_PUBLISHED:
        return SmartCardMessage(
            "💡",
            "استعد لقراءة اليوم",
            "حدّد وقتًا ثابتًا للقراءة، وسيصلك إشعار فور نشرها.",
        )

    if snapshot.status == DashboardStatus.COMPLETED:
        if snapshot.reader.weekly_rank is not None and snapshot.reader.weekly_rank <= 3:
            return SmartCardMessage(
                "🏆",
                "أنت ضمن أفضل 3 هذا الأسبوع",
                "استمر بنفس الوتيرة وحافظ على مركزك.",
            )
        return SmartCardMessage(
            "🎉",
            "أحسنت! أنهيت قراءة اليوم",
            "تم تحديث تقدمك وسلسلتك ونقاطك.",
        )

    if snapshot.missing_days_count > 0:
        return SmartCardMessage(
            "📅",
            f"لديك {snapshot.missing_days_count} يومًا سابقًا غير مكتمل",
            "يمكنك استدراكه من قسم الأيام السابقة.",
        )

    if snapshot.reader.current_streak <= 0:
        return SmartCardMessage(
            "🔥",
            "ابدأ أول سلسلة قراءة لك اليوم",
            "أكمل قراءة اليوم لتحصل على أول يوم متتالٍ.",
        )

    remaining = max(snapshot.total_days - snapshot.completed_days, 0)
    if 0 < remaining <= 3:
        return SmartCardMessage(
            "📚",
            f"بقيت {remaining} أيام فقط لإكمال التحدي",
            "أنت قريب جدًا من النهاية، واصل التقدم.",
        )

    return SmartCardMessage(
        "🔥",
        "أكمل قراءة اليوم لتحافظ على سلسلتك",
        "خطوة صغيرة اليوم تصنع عادة قوية غدًا.",
    )


__all__ = ["SmartCardMessage", "build_smart_card"]
