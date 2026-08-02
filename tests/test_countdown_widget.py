from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets.countdown import CountdownWidget


def snapshot(seconds: int) -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary("قارئ", 0, "قارئ", 1, 0, None),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=seconds,
    )


def test_countdown_widget_formats_remaining_time():
    text = "\n".join(CountdownWidget().render(snapshot(3661)))
    assert "01:01:01" in text


def test_countdown_widget_handles_expired_day():
    text = "\n".join(CountdownWidget().render(snapshot(0)))
    assert "انتهى يوم القراءة" in text
