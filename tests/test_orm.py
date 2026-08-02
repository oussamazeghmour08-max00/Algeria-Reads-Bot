from sqlalchemy.orm import configure_mappers

from app.database.base import Base
from app.models import *  # noqa: F401,F403


def test_all_mappers_configure() -> None:
    configure_mappers()
    assert Base.metadata.tables
    assert "users" in Base.metadata.tables
    assert "challenges" in Base.metadata.tables
    assert "daily_posts" in Base.metadata.tables
    assert "reading_logs" in Base.metadata.tables
