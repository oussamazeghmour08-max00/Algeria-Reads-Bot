"""add leaderboard publication tracking

Revision ID: j0f1a2b3c4d5
Revises: i9e0f1a2b3c4
"""
from alembic import op
import sqlalchemy as sa

revision = "j0f1a2b3c4d5"
down_revision = "i9e0f1a2b3c4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "leaderboard_publications",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("period", sa.String(length=16), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("message_id", sa.BigInteger(), nullable=False),
        sa.Column("published_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint(
            "period",
            "period_start",
            "period_end",
            name="uq_leaderboard_publication_period_range",
        ),
    )
    op.create_index(
        "ix_leaderboard_publications_period",
        "leaderboard_publications",
        ["period"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_leaderboard_publications_period",
        table_name="leaderboard_publications",
    )
    op.drop_table("leaderboard_publications")
