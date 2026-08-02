"""add unified admin and settings system

Revision ID: e5b6c7d8a9f0
Revises: d4a1b2c3e4f5
Create Date: 2026-07-29
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e5b6c7d8a9f0"
down_revision: str | None = "d4a1b2c3e4f5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _table_names() -> set[str]:
    inspector = sa.inspect(op.get_bind())
    return set(inspector.get_table_names())


def _index_names(table_name: str) -> set[str]:
    inspector = sa.inspect(op.get_bind())
    return {item["name"] for item in inspector.get_indexes(table_name) if item.get("name")}


def upgrade() -> None:
    """Create only missing objects.

    Older releases called ``Base.metadata.create_all()`` during startup, so some
    installations already contain these tables while Alembic still points to
    the previous revision.  Making this migration idempotent repairs that
    state without deleting user data.
    """
    tables = _table_names()

    if "bot_settings" not in tables:
        op.create_table(
            "bot_settings",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("key", sa.String(100), nullable=False),
            sa.Column("value", sa.Text(), nullable=False),
            sa.Column("value_type", sa.String(20), nullable=False),
            sa.Column("category", sa.String(50), nullable=False),
            sa.Column("label", sa.String(150), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("is_secret", sa.Boolean(), nullable=False),
            sa.Column("is_editable", sa.Boolean(), nullable=False),
            sa.Column("sort_order", sa.Integer(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.UniqueConstraint("key", name="uq_bot_settings_key"),
        )
    indexes = _index_names("bot_settings")
    if "ix_bot_settings_key" not in indexes:
        op.create_index("ix_bot_settings_key", "bot_settings", ["key"])
    if "ix_bot_settings_category" not in indexes:
        op.create_index("ix_bot_settings_category", "bot_settings", ["category"])

    tables = _table_names()
    if "admins" not in tables:
        op.create_table(
            "admins",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("telegram_id", sa.BigInteger(), nullable=False),
            sa.Column("full_name", sa.String(128), nullable=False),
            sa.Column("username", sa.String(64), nullable=True),
            sa.Column("role", sa.String(30), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False),
            sa.Column("added_by_telegram_id", sa.BigInteger(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.UniqueConstraint("telegram_id"),
        )
    indexes = _index_names("admins")
    for name, columns, unique in (
        ("ix_admins_telegram_id", ["telegram_id"], True),
        ("ix_admins_role", ["role"], False),
        ("ix_admins_is_active", ["is_active"], False),
    ):
        if name not in indexes:
            op.create_index(name, "admins", columns, unique=unique)

    tables = _table_names()
    if "admin_permissions" not in tables:
        op.create_table(
            "admin_permissions",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("admin_id", sa.Integer(), sa.ForeignKey("admins.id", ondelete="CASCADE"), nullable=False),
            sa.Column("permission", sa.String(80), nullable=False),
            sa.Column("is_allowed", sa.Boolean(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.UniqueConstraint("admin_id", "permission", name="uq_admin_permission"),
        )
    indexes = _index_names("admin_permissions")
    if "ix_admin_permissions_admin_id" not in indexes:
        op.create_index("ix_admin_permissions_admin_id", "admin_permissions", ["admin_id"])
    if "ix_admin_permissions_permission" not in indexes:
        op.create_index("ix_admin_permissions_permission", "admin_permissions", ["permission"])

    tables = _table_names()
    if "admin_audit_logs" not in tables:
        op.create_table(
            "admin_audit_logs",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("actor_telegram_id", sa.BigInteger(), nullable=False),
            sa.Column("action", sa.String(100), nullable=False),
            sa.Column("target_type", sa.String(50), nullable=True),
            sa.Column("target_id", sa.String(100), nullable=True),
            sa.Column("old_data", sa.Text(), nullable=True),
            sa.Column("new_data", sa.Text(), nullable=True),
            sa.Column("success", sa.Boolean(), nullable=False),
            sa.Column("error_message", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
    indexes = _index_names("admin_audit_logs")
    for name, columns in (
        ("ix_admin_audit_actor", ["actor_telegram_id"]),
        ("ix_admin_audit_action", ["action"]),
        ("ix_admin_audit_success", ["success"]),
        ("ix_admin_audit_created_at", ["created_at"]),
    ):
        if name not in indexes:
            op.create_index(name, "admin_audit_logs", columns)


def downgrade() -> None:
    op.drop_table("admin_audit_logs")
    op.drop_table("admin_permissions")
    op.drop_table("admins")
    op.drop_table("bot_settings")
