"""add achievements

Revision ID: l2b3c4d5e6f7
Revises: k1a2b3c4d5e6
"""

from alembic import op
import sqlalchemy as sa

revision = "l2b3c4d5e6f7"
down_revision = "k1a2b3c4d5e6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "achievements",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("icon", sa.String(length=16), nullable=False),
        sa.Column("reward_xp", sa.Integer(), nullable=False),
        sa.Column("hidden", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("code", name="uq_achievements_code"),
    )
    op.create_index(
        "ix_achievements_code",
        "achievements",
        ["code"],
        unique=True,
    )

    op.create_table(
        "user_achievements",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "achievement_id",
            sa.Integer(),
            sa.ForeignKey("achievements.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("earned_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint(
            "user_id",
            "achievement_id",
            name="uq_user_achievement",
        ),
    )
    op.create_index(
        "ix_user_achievements_user_id",
        "user_achievements",
        ["user_id"],
    )
    op.create_index(
        "ix_user_achievements_achievement_id",
        "user_achievements",
        ["achievement_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_user_achievements_achievement_id",
        table_name="user_achievements",
    )
    op.drop_index(
        "ix_user_achievements_user_id",
        table_name="user_achievements",
    )
    op.drop_table("user_achievements")

    op.drop_index("ix_achievements_code", table_name="achievements")
    op.drop_table("achievements")
