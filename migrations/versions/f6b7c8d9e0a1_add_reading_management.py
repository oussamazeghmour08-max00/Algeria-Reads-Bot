"""register reading management module

Revision ID: f6b7c8d9e0a1
Revises: e5b6c7d8a9f0

The reading management module uses the existing daily_posts and reading_logs
schema, so this revision intentionally contains no DDL. It is retained as a
stable migration boundary for later revisions.
"""
revision = "f6b7c8d9e0a1"
down_revision = "e5b6c7d8a9f0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
