from app.dashboard.models import (
    ChallengeSummary,
    DashboardSnapshot,
    DashboardStatus,
    ReaderSummary,
    ReadingSummary,
)
from app.dashboard.renderer import format_duration, progress_bar, render_dashboard


def make_reader() -> ReaderSummary:
    return ReaderSummary(
        full_name="قارئ تجريبي",
        current_streak=4,
        display_title="🌱 قارئ مبتدئ",
        level=2,
        total_xp=45,
        weekly_rank=7,
    )


def test_progress_bar_bounds():
    assert progress_bar(5, 10) == "█████░░░░░"
    assert progress_bar(20, 10) == "██████████"
    assert progress_bar(0, 0) == "░░░░░░░░░░"


def test_duration_format():
    assert format_duration(3661) == "01:01:01"


def test_dashboard_without_challenge():
    snapshot = DashboardSnapshot(
        reader=make_reader(),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=3600,
    )
    text = render_dashboard(snapshot)
    assert "لا يوجد تحدٍ نشط" in text
    assert "قارئ تجريبي" in text


def test_dashboard_available_reading():
    snapshot = DashboardSnapshot(
        reader=make_reader(),
        status=DashboardStatus.AVAILABLE,
        challenge=ChallengeSummary(id=1, title="تحدي الكتاب"),
        reading=ReadingSummary(
            id=12,
            title="قراءة اليوم",
            pages_from=10,
            pages_to=20,
            xp_reward=10,
        ),
        day_number=3,
        total_days=10,
        completed_days=2,
        missing_days_count=1,
        seconds_remaining=120,
    )
    text = render_dashboard(snapshot)
    assert "اليوم <b>3</b> من <b>10</b>" in text
    assert "10 ← 20" in text
    assert "يومًا سابقًا غير مكتمل" in text
