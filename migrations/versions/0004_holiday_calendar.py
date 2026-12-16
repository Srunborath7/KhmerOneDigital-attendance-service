"""Create holiday_calendars table.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-16
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "holiday_calendars",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("holiday_date", sa.Date(), nullable=False),
        sa.Column(
            "holiday_type",
            sa.String(length=24),
            server_default=sa.text("'public'"),
            nullable=False,
        ),
        sa.Column("is_paid", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column(
            "is_recurring",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("create_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("company_code", sa.String(length=64), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_holiday_calendars_branch_id", "holiday_calendars", ["branch_id"], unique=False)
    op.create_index("ix_holiday_calendars_company_code", "holiday_calendars", ["company_code"], unique=False)
    op.create_index("ix_holiday_calendars_create_by", "holiday_calendars", ["create_by"], unique=False)
    op.create_index("ix_holiday_calendars_holiday_date", "holiday_calendars", ["holiday_date"], unique=False)
    op.create_index("ix_holiday_calendars_holiday_type", "holiday_calendars", ["holiday_type"], unique=False)
    op.create_index("ix_holiday_calendars_name", "holiday_calendars", ["name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_holiday_calendars_name", table_name="holiday_calendars")
    op.drop_index("ix_holiday_calendars_holiday_type", table_name="holiday_calendars")
    op.drop_index("ix_holiday_calendars_holiday_date", table_name="holiday_calendars")
    op.drop_index("ix_holiday_calendars_create_by", table_name="holiday_calendars")
    op.drop_index("ix_holiday_calendars_company_code", table_name="holiday_calendars")
    op.drop_index("ix_holiday_calendars_branch_id", table_name="holiday_calendars")
    op.drop_table("holiday_calendars")
