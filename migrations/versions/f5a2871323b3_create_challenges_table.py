"""create challenges table

Revision ID: f5a2871323b3
Revises: 03e1bd9f3b07
Create Date: 2026-07-26 14:00:40.921229
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f5a2871323b3"
down_revision: Union[str, Sequence[str], None] = "03e1bd9f3b07"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "challenges",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("daily_xp", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("daily_xp >= 0", name="ck_challenges_daily_xp"),
    )

    op.create_index(
        "ix_challenges_is_active",
        "challenges",
        ["is_active"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_challenges_is_active",
        table_name="challenges",
    )

    op.drop_table("challenges")