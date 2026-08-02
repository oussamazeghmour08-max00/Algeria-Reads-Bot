from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets.profile import ProfileWidget


def make_snapshot(name: str = "Jean أمين") -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name=name,
            current_streak=4,
            display_title="🌱 قارئ مبتدئ",
            level=2,
            total_xp=130,
            weekly_rank=7,
        ),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=30,
    )


def test_profile_widget_keeps_mixed_name_order():
    text = "\n".join(ProfileWidget().render(make_snapshot()))
    assert "Jean أمين" in text
    assert "المستوى <b>2</b>" in text
    assert "130 XP" in text
