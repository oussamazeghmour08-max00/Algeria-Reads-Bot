"""add user activity fields

Revision ID: 03e1bd9f3b07
Revises: cb87fea25a86
Create Date: 2026-07-26 13:36:13.949587
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "03e1bd9f3b07"
down_revision: Union[str, Sequence[str], None] = "cb87fea25a86"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def get_existing_columns() -> set[str]:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    return {
        column["name"]
        for column in inspector.get_columns("users")
    }


def upgrade() -> None:
    existing_columns = get_existing_columns()

    if "language" not in existing_columns:
        op.add_column(
            "users",
            sa.Column(
                "language",
                sa.String(length=5),
                nullable=False,
                server_default="ar",
            ),
        )

    if "is_active" not in existing_columns:
        op.add_column(
            "users",
            sa.Column(
                "is_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
        )

    if "last_seen_at" not in existing_columns:
        op.add_column(
            "users",
            sa.Column(
                "last_seen_at",
                sa.DateTime(),
                nullable=True,
            ),
        )

        op.execute(
            """
            UPDATE users
            SET last_seen_at = CURRENT_TIMESTAMP
            WHERE last_seen_at IS NULL
            """
        )

        with op.batch_alter_table("users") as batch_op:
            batch_op.alter_column(
                "last_seen_at",
                existing_type=sa.DateTime(),
                nullable=False,
            )


def downgrade() -> None:
    existing_columns = get_existing_columns()

    if "last_seen_at" in existing_columns:
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_column("last_seen_at")

    if "is_active" in existing_columns:
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_column("is_active")

    if "language" in existing_columns:
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_column("language")