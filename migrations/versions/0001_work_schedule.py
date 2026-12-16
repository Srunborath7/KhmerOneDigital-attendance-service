"""Create work_schedules table.

Revision ID: 0001
Revises:
Create Date: 2026-12-16
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "work_schedules",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("break_start_time", sa.Time(), nullable=True),
        sa.Column("break_end_time", sa.Time(), nullable=True),
        sa.Column("break_minutes", sa.Integer(), server_default=sa.text("60"), nullable=False),
        sa.Column("grace_late_minutes", sa.Integer(), server_default=sa.text("15"), nullable=False),
        sa.Column("early_leave_minutes", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("working_days", sa.JSON(), nullable=False),
        sa.Column(
            "timezone",
            sa.String(length=64),
            server_default=sa.text("'Asia/Phnom_Penh'"),
            nullable=False,
        ),
        sa.Column("is_default", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("is_flexible", sa.Boolean(), server_default=sa.text("false"), nullable=False),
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
    op.create_index("ix_work_schedules_code", "work_schedules", ["code"], unique=True)
    op.create_index("ix_work_schedules_company_code", "work_schedules", ["company_code"], unique=False)
    op.create_index("ix_work_schedules_create_by", "work_schedules", ["create_by"], unique=False)
    op.create_index("ix_work_schedules_name", "work_schedules", ["name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_work_schedules_name", table_name="work_schedules")
    op.drop_index("ix_work_schedules_create_by", table_name="work_schedules")
    op.drop_index("ix_work_schedules_company_code", table_name="work_schedules")
    op.drop_index("ix_work_schedules_code", table_name="work_schedules")
    op.drop_table("work_schedules")
