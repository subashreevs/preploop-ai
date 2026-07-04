"""add seed_key to followups for idempotent demo seeding

Revision ID: 0003_followup_seed_key
Revises: 0002_initial_schema
Create Date: 2026-07-04

"""
import sqlalchemy as sa
from alembic import op

revision = "0003_followup_seed_key"
down_revision = "0002_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("followups", sa.Column("seed_key", sa.String(255), nullable=True))
    op.create_index("ix_followups_seed_key", "followups", ["seed_key"])


def downgrade() -> None:
    op.drop_index("ix_followups_seed_key", table_name="followups")
    op.drop_column("followups", "seed_key")
