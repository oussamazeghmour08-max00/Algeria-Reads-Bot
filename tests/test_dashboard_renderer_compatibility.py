from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.dashboard.renderer import DashboardRenderer


def make_snapshot() -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name="قارئ",
            current_streak=1,
            display_title="قارئ",
            level=1,
            total_xp=10,
            weekly_rank=None,
        ),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=60,
    )


def test_renderer_supports_class_call():
    assert "الجزائر تقرأ" in DashboardRenderer.render(make_snapshot())


def test_renderer_supports_instance_call():
    assert "الجزائر تقرأ" in DashboardRenderer().render(make_snapshot())
