"""add daily post resources

Revision ID: d4a1b2c3e4f5
Revises: a7c4d91e2f60
Create Date: 2026-07-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d4a1b2c3e4f5"
down_revision: str | None = "a7c4d91e2f60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch_op:
        batch_op.add_column(sa.Column("resources_text", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("resources_file_id", sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column("resources_file_type", sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column("resources_chat_id", sa.BigInteger(), nullable=True))
        batch_op.add_column(sa.Column("resources_message_id", sa.BigInteger(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("daily_posts") as batch_op:
        batch_op.drop_column("resources_message_id")
        batch_op.drop_column("resources_chat_id")
        batch_op.drop_column("resources_file_type")
        batch_op.drop_column("resources_file_id")
        batch_op.drop_column("resources_text")
