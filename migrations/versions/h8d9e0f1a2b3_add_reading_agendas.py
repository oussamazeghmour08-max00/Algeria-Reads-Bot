"""add reading agendas

Revision ID: h8d9e0f1a2b3
Revises: g7c8d9e0f1b2
"""
from alembic import op
import sqlalchemy as sa

revision = "h8d9e0f1a2b3"
down_revision = "g7c8d9e0f1b2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "reading_agenda_days",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("challenge_id", sa.Integer(), sa.ForeignKey("challenges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day_number", sa.Integer(), nullable=False),
        sa.Column("pages_from", sa.Integer(), nullable=True),
        sa.Column("pages_to", sa.Integer(), nullable=True),
        sa.Column("start_title", sa.Text(), nullable=True),
        sa.Column("end_title", sa.Text(), nullable=True),
        sa.Column("estimated_minutes", sa.Integer(), nullable=True),
        sa.Column("quote", sa.Text(), nullable=True),
        sa.Column("agenda_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("challenge_id", "day_number", name="uq_agenda_challenge_day"),
        sa.CheckConstraint("day_number > 0", name="ck_agenda_day_positive"),
        sa.CheckConstraint("pages_from IS NULL OR pages_from >= 0", name="ck_agenda_pages_from"),
        sa.CheckConstraint("pages_to IS NULL OR pages_to >= 0", name="ck_agenda_pages_to"),
    )
    op.create_index("ix_reading_agenda_days_challenge_id", "reading_agenda_days", ["challenge_id"])
    with op.batch_alter_table("daily_posts") as batch:
        batch.add_column(sa.Column("agenda_day_number", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("agenda_total_days", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("agenda_start_title", sa.Text(), nullable=True))
        batch.add_column(sa.Column("agenda_end_title", sa.Text(), nullable=True))
        batch.add_column(sa.Column("estimated_minutes", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("agenda_quote", sa.Text(), nullable=True))
        batch.add_column(sa.Column("agenda_url", sa.String(length=500), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch:
        for name in ["agenda_url", "agenda_quote", "estimated_minutes", "agenda_end_title", "agenda_start_title", "agenda_total_days", "agenda_day_number"]:
            batch.drop_column(name)
    op.drop_index("ix_reading_agenda_days_challenge_id", table_name="reading_agenda_days")
    op.drop_table("reading_agenda_days")
