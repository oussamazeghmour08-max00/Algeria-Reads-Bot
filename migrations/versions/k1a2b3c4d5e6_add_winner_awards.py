"""add persistent winner awards

Revision ID: k1a2b3c4d5e6
Revises: j0f1a2b3c4d5
"""
from alembic import op
import sqlalchemy as sa

revision = "k1a2b3c4d5e6"
down_revision = "j0f1a2b3c4d5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "winner_awards",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("period", sa.String(length=16), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("awarded_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint(
            "user_id", "period", "period_start", "period_end",
            name="uq_winner_award_user_period_range",
        ),
    )
    op.create_index("ix_winner_awards_user_id", "winner_awards", ["user_id"])
    op.create_index("ix_winner_awards_period", "winner_awards", ["period"])


def downgrade() -> None:
    op.drop_index("ix_winner_awards_period", table_name="winner_awards")
    op.drop_index("ix_winner_awards_user_id", table_name="winner_awards")
    op.drop_table("winner_awards")
