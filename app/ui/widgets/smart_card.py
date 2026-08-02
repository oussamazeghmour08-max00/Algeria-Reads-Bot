from __future__ import annotations

from app.dashboard.models import DashboardSnapshot, DashboardStatus


class SmartCardWidget:
    """Render one concise and actionable message for the reader's current state."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        title = "🎯 <b>حالتك اليوم</b>"

        if snapshot.status == DashboardStatus.NO_CHALLENGE:
            return [title, "💡 تابعنا لمعرفة موعد التحدي القادم."]
        if snapshot.status == DashboardStatus.POST_NOT_PUBLISHED:
            return [title, "💡 استعد لقراءة اليوم", "📖 قراءة اليوم لم تُنشر بعد.", "🔔 سنرسل إشعارًا فور نشرها."]
        if snapshot.status == DashboardStatus.COMPLETED:
            if snapshot.reader.weekly_rank is not None and snapshot.reader.weekly_rank <= 3:
                return [title, "🎉 أتممت قراءة اليوم.", "🏆 وأنت ضمن أفضل 3 هذا الأسبوع!"]
            return [title, "🎉 أحسنت! أتممت قراءة اليوم.", "تم تحديث تقدمك ونقاطك."]
        if snapshot.missing_days_count > 0:
            return [title, f"📅 لديك {snapshot.missing_days_count} يومًا سابقًا يمكنك استدراكه."]
        if snapshot.reader.current_streak <= 0:
            return [title, "🔥 أكمل قراءة اليوم وابدأ أول سلسلة لك."]
        remaining = max(snapshot.total_days - snapshot.completed_days, 0)
        if 0 < remaining <= 3:
            return [title, f"📚 بقيت {remaining} أيام فقط لإكمال التحدي."]
        return [title, "🔥 أكمل قراءة اليوم لتحافظ على سلسلتك."]
