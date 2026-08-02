from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary


def test_dashboard_progress_is_clamped():
    snapshot = DashboardSnapshot(
        reader=ReaderSummary("قارئ", 0, "قارئ", 1, 0, None),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=20,
        total_days=10,
        completed_days=12,
        missing_days_count=0,
        seconds_remaining=0,
    )
    assert snapshot.challenge_progress_percent == 100
    assert snapshot.reader_progress_percent == 100
