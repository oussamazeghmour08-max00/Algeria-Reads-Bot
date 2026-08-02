from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets import StreakWidget


def make_snapshot(*, current: int, best: int, status=DashboardStatus.AVAILABLE):
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name="قارئ",
            current_streak=current,
            display_title="قارئ",
            level=1,
            total_xp=10,
            weekly_rank=None,
            best_streak=best,
        ),
        status=status,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=60,
    )


def test_streak_widget_for_new_reader():
    text = "\n".join(StreakWidget().render(make_snapshot(current=0, best=0)))
    assert "السلسلة الحالية: لم تبدأ بعد" in text
    assert "أفضل سلسلة: <b>0</b>" in text


def test_streak_widget_warns_when_reading_available():
    text = "\n".join(StreakWidget().render(make_snapshot(current=4, best=8)))
    assert "<b>4</b> يومًا" in text
    assert "<b>8</b> يومًا" in text
    assert "للحفاظ عليها" in text


def test_streak_widget_confirms_completed_day():
    text = "\n".join(
        StreakWidget().render(
            make_snapshot(current=5, best=5, status=DashboardStatus.COMPLETED)
        )
    )
    assert "سلسلتك محفوظة" in text
