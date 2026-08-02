from app.dashboard.cache import DashboardCache
from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary


def make_snapshot():
    return DashboardSnapshot(
        reader=ReaderSummary("قارئ", 0, "قارئ", 1, 0, None),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=1,
    )


def test_dashboard_cache_set_get_and_invalidate():
    cache = DashboardCache(ttl_seconds=10)
    value = make_snapshot()
    cache.set(1, value)
    assert cache.get(1) is value
    cache.invalidate(1)
    assert cache.get(1) is None


def test_dashboard_cache_can_be_disabled():
    cache = DashboardCache(ttl_seconds=0)
    cache.set(1, make_snapshot())
    assert cache.get(1) is None
