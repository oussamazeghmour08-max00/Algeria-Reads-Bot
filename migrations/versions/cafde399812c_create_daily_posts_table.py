"""create daily posts table

Revision ID: cafde399812c
Revises: f5a2871323b3
Create Date: 2026-07-26 19:52:57.510901
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "cafde399812c"
down_revision: Union[str, Sequence[str], None] = "f5a2871323b3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "daily_posts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("challenge_id", sa.Integer(), nullable=False),
        sa.Column("reading_date", sa.Date(), nullable=False),
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("message_id", sa.BigInteger(), nullable=False),
        sa.Column("discussion_chat_id", sa.BigInteger(), nullable=True),
        sa.Column("discussion_message_id", sa.BigInteger(), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=True),
        sa.Column("is_open", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["challenge_id"],
            ["challenges.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "challenge_id",
            "reading_date",
            name="uq_daily_posts_challenge_date",
        ),
        sa.UniqueConstraint(
            "chat_id",
            "message_id",
            name="uq_daily_posts_chat_message",
        ),
    )

    op.create_index(
        op.f("ix_daily_posts_challenge_id"),
        "daily_posts",
        ["challenge_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_daily_posts_reading_date"),
        "daily_posts",
        ["reading_date"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        op.f("ix_daily_posts_reading_date"),
        table_name="daily_posts",
    )

    op.drop_index(
        op.f("ix_daily_posts_challenge_id"),
        table_name="daily_posts",
    )

    op.drop_table("daily_posts")