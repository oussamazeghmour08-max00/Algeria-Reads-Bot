"""expand daily posts for publishing workflow

Revision ID: a7c4d91e2f60
Revises: 9eede3281be5
Create Date: 2026-07-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "a7c4d91e2f60"
down_revision: str | None = "9eede3281be5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # batch_alter_table is required for SQLite when modifying columns
    # and adding constraints.
    with op.batch_alter_table("daily_posts") as batch_op:
        batch_op.add_column(
            sa.Column(
                "content",
                sa.Text(),
                nullable=False,
                server_default="",
            )
        )
        batch_op.add_column(
            sa.Column("pages_from", sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("pages_to", sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("discussion_question", sa.Text(), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "xp_reward",
                sa.Integer(),
                nullable=False,
                server_default="0",
            )
        )
        batch_op.add_column(
            sa.Column("image_file_id", sa.String(length=255), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "is_published",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )
        batch_op.add_column(
            sa.Column("published_at", sa.DateTime(), nullable=True)
        )

        # Allow saving a draft before sending it to Telegram.
        batch_op.alter_column(
            "chat_id",
            existing_type=sa.BigInteger(),
            nullable=True,
        )
        batch_op.alter_column(
            "message_id",
            existing_type=sa.BigInteger(),
            nullable=True,
        )

        batch_op.create_check_constraint(
            "ck_daily_posts_xp_reward",
            "xp_reward >= 0",
        )
        batch_op.create_check_constraint(
            "ck_daily_posts_pages_from",
            "pages_from IS NULL OR pages_from >= 0",
        )
        batch_op.create_check_constraint(
            "ck_daily_posts_pages_to",
            "pages_to IS NULL OR pages_to >= 0",
        )
        batch_op.create_check_constraint(
            "ck_daily_posts_pages_range",
            "pages_from IS NULL OR pages_to IS NULL OR pages_to >= pages_from",
        )
        batch_op.create_index(
            "ix_daily_posts_is_published",
            ["is_published"],
            unique=False,
        )

    # Remove migration-only server defaults.
    with op.batch_alter_table("daily_posts") as batch_op:
        batch_op.alter_column(
            "content",
            existing_type=sa.Text(),
            server_default=None,
        )
        batch_op.alter_column(
            "xp_reward",
            existing_type=sa.Integer(),
            server_default=None,
        )
        batch_op.alter_column(
            "is_published",
            existing_type=sa.Boolean(),
            server_default=None,
        )


def downgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch_op:
        batch_op.drop_index("ix_daily_posts_is_published")
        batch_op.drop_constraint(
            "ck_daily_posts_pages_range",
            type_="check",
        )
        batch_op.drop_constraint(
            "ck_daily_posts_pages_to",
            type_="check",
        )
        batch_op.drop_constraint(
            "ck_daily_posts_pages_from",
            type_="check",
        )
        batch_op.drop_constraint(
            "ck_daily_posts_xp_reward",
            type_="check",
        )

        batch_op.alter_column(
            "message_id",
            existing_type=sa.BigInteger(),
            nullable=False,
        )
        batch_op.alter_column(
            "chat_id",
            existing_type=sa.BigInteger(),
            nullable=False,
        )

        batch_op.drop_column("published_at")
        batch_op.drop_column("is_published")
        batch_op.drop_column("image_file_id")
        batch_op.drop_column("xp_reward")
        batch_op.drop_column("discussion_question")
        batch_op.drop_column("pages_to")
        batch_op.drop_column("pages_from")
        batch_op.drop_column("content")