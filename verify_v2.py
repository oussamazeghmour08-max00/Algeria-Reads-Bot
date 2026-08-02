"""Static verification for the v2 day-number and Algeria-day boundary update."""
from pathlib import Path

required = {
    "app/models/daily_post.py": ["day_number", "uq_daily_posts_challenge_day"],
    "app/services/daily_post_service.py": ["get_post_by_day", "challenge_day_number"],
    "app/services/reading_log_service.py": ["get_now", "is_late_completion(post.reading_date, now)"],
    "app/utils/time.py": ["Africa/Algiers", "get_now", "get_today"],
    "migrations/versions/i9e0f1a2b3c4_add_daily_post_day_number.py": ["day_number", "uq_daily_posts_challenge_day"],
}
for filename, needles in required.items():
    text = Path(filename).read_text(encoding="utf-8")
    for needle in needles:
        assert needle in text, f"Missing {needle!r} in {filename}"
print("Algeria Reads v2 static verification passed.")
