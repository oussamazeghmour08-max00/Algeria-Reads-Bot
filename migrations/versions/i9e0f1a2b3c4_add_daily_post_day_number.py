"""make daily post day_number authoritative

Revision ID: i9e0f1a2b3c4
Revises: h8d9e0f1a2b3
"""
from alembic import op
import sqlalchemy as sa

revision = "i9e0f1a2b3c4"
down_revision = "h8d9e0f1a2b3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch:
        batch.add_column(sa.Column("day_number", sa.Integer(), nullable=True))

    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        op.execute(sa.text(
            "UPDATE daily_posts SET day_number = ("
            "SELECT CAST(julianday(daily_posts.reading_date) - julianday(challenges.start_date) AS INTEGER) + 1 "
            "FROM challenges WHERE challenges.id = daily_posts.challenge_id)"
        ))
    else:
        op.execute(sa.text(
            "UPDATE daily_posts SET day_number = ("
            "SELECT (daily_posts.reading_date - challenges.start_date) + 1 "
            "FROM challenges WHERE challenges.id = daily_posts.challenge_id)"
        ))

    # Protect old inconsistent rows without deleting user data.
    op.execute(sa.text("UPDATE daily_posts SET day_number = 1 WHERE day_number IS NULL OR day_number < 1"))

    with op.batch_alter_table("daily_posts") as batch:
        batch.alter_column("day_number", existing_type=sa.Integer(), nullable=False)
        batch.create_index("ix_daily_posts_day_number", ["day_number"], unique=False)
        batch.create_unique_constraint("uq_daily_posts_challenge_day", ["challenge_id", "day_number"])
        batch.create_check_constraint("ck_daily_posts_day_number", "day_number > 0")


def downgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch:
        batch.drop_constraint("ck_daily_posts_day_number", type_="check")
        batch.drop_constraint("uq_daily_posts_challenge_day", type_="unique")
        batch.drop_index("ix_daily_posts_day_number")
        batch.drop_column("day_number")
