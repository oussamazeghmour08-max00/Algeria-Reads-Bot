from app.dashboard.models import ChallengeSummary, DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets.hero import HeroWidget


def make_snapshot(status=DashboardStatus.AVAILABLE, challenge=True):
    return DashboardSnapshot(
        reader=ReaderSummary("Jean أمين", 2, "قارئ", 3, 120, 4),
        status=status,
        challenge=ChallengeSummary(1, "الأشياء الأولى أولًا") if challenge else None,
        reading=None,
        day_number=4,
        total_days=33,
        completed_days=3,
        missing_days_count=0,
        seconds_remaining=100,
    )


def test_hero_widget_shows_identity_and_challenge():
    text = "\n".join(HeroWidget().render(make_snapshot()))
    assert "الجزائر تقرأ" in text
    assert "مرحبًا بك" in text
    assert "Jean أمين" in text
    assert "الأشياء الأولى أولًا" in text
    assert "اليوم <b>4</b> / <b>33</b>" in text
    assert "التقدم: <b>12%</b>" in text


def test_hero_widget_handles_no_challenge():
    text = "\n".join(HeroWidget().render(make_snapshot(DashboardStatus.NO_CHALLENGE, False)))
    assert "لا يوجد تحدٍ نشط" in text
