from app.dashboard.models import ChallengeSummary, DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets.progress import ProgressWidget


def make_snapshot(*, completed: int, total: int, missing: int = 0) -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name="قارئ",
            current_streak=1,
            display_title="قارئ",
            level=1,
            total_xp=10,
            weekly_rank=None,
        ),
        status=DashboardStatus.POST_NOT_PUBLISHED,
        challenge=ChallengeSummary(id=1, title="تحدي"),
        reading=None,
        day_number=3,
        total_days=total,
        completed_days=completed,
        missing_days_count=missing,
        seconds_remaining=60,
    )


def test_progress_widget_clamps_completed_and_calculates_remaining():
    text = "\n".join(ProgressWidget().render(make_snapshot(completed=15, total=10)))
    assert "100%" in text
    assert "✅ أنجزت: <b>10</b> يومًا" in text
    assert "⏳ متبقٍ: <b>0</b> يومًا" in text


def test_progress_widget_shows_missing_days():
    text = "\n".join(ProgressWidget().render(make_snapshot(completed=2, total=10, missing=3)))
    assert "3" in text
    assert "غير مكتمل" in text
