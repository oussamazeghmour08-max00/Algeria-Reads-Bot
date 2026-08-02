"""create reading logs table

Revision ID: 9eede3281be5
Revises: cafde399812c
Create Date: 2026-07-26 20:24:20.978241
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9eede3281be5"
down_revision: Union[str, Sequence[str], None] = "cafde399812c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the reading_logs table."""

    op.create_table(
        "reading_logs",
        sa.Column(
            "id",
            sa.Integer(),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column(
            "user_id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "challenge_id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "daily_post_id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "reading_date",
            sa.Date(),
            nullable=False,
        ),
        sa.Column(
            "telegram_message_id",
            sa.BigInteger(),
            nullable=True,
        ),
        sa.Column(
            "xp_earned",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "is_late",
            sa.Boolean(),
            nullable=False,
        ),
        sa.Column(
            "completed_at",
            sa.DateTime(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "xp_earned >= 0",
            name="ck_reading_logs_xp_earned",
        ),
        sa.ForeignKeyConstraint(
            ["challenge_id"],
            ["challenges.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["daily_post_id"],
            ["daily_posts.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "daily_post_id",
            name="uq_reading_logs_user_daily_post",
        ),
    )

    op.create_index(
        op.f("ix_reading_logs_challenge_id"),
        "reading_logs",
        ["challenge_id"],
        unique=False,
    )

    op.create_index(
        "ix_reading_logs_challenge_reading_date",
        "reading_logs",
        ["challenge_id", "reading_date"],
        unique=False,
    )

    op.create_index(
        op.f("ix_reading_logs_daily_post_id"),
        "reading_logs",
        ["daily_post_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_reading_logs_reading_date"),
        "reading_logs",
        ["reading_date"],
        unique=False,
    )

    op.create_index(
        op.f("ix_reading_logs_user_id"),
        "reading_logs",
        ["user_id"],
        unique=False,
    )

    op.create_index(
        "ix_reading_logs_user_reading_date",
        "reading_logs",
        ["user_id", "reading_date"],
        unique=False,
    )


def downgrade() -> None:
    """Remove the reading_logs table."""

    op.drop_index(
        "ix_reading_logs_user_reading_date",
        table_name="reading_logs",
    )

    op.drop_index(
        op.f("ix_reading_logs_user_id"),
        table_name="reading_logs",
    )

    op.drop_index(
        op.f("ix_reading_logs_reading_date"),
        table_name="reading_logs",
    )

    op.drop_index(
        op.f("ix_reading_logs_daily_post_id"),
        table_name="reading_logs",
    )

    op.drop_index(
        "ix_reading_logs_challenge_reading_date",
        table_name="reading_logs",
    )

    op.drop_index(
        op.f("ix_reading_logs_challenge_id"),
        table_name="reading_logs",
    )

    op.drop_table("reading_logs")