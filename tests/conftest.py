import os

# Configuration is loaded at import time by the current application. Tests set
# deterministic, non-secret values before importing application modules.
os.environ.setdefault("BOT_TOKEN", "123456789:TEST_TOKEN_NOT_FOR_TELEGRAM")
os.environ.setdefault("ADMIN_IDS", "1")
os.environ.setdefault("DAILY_POST_CHAT_ID", "-1000000000001")
os.environ.setdefault("DISCUSSION_CHAT_ID", "-1000000000002")
os.environ.setdefault("RESOURCES_CHAT_ID", "-1000000000003")
os.environ.setdefault("LEADERBOARD_CHAT_ID", "-1000000000002")
os.environ.setdefault("TIMEZONE", "Africa/Algiers")
