"""Create attendances table.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-16
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "attendances",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("work_schedule_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("attendance_date", sa.Date(), nullable=False),
        sa.Column("check_in_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("check_out_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "check_in_source",
            sa.String(length=24),
            server_default=sa.text("'web'"),
            nullable=False,
        ),
        sa.Column("check_out_source", sa.String(length=24), nullable=True),
        sa.Column("check_in_latitude", sa.Float(), nullable=True),
        sa.Column("check_in_longitude", sa.Float(), nullable=True),
        sa.Column("check_out_latitude", sa.Float(), nullable=True),
        sa.Column("check_out_longitude", sa.Float(), nullable=True),
        sa.Column("check_in_note", sa.String(length=255), nullable=True),
        sa.Column("check_out_note", sa.String(length=255), nullable=True),
        sa.Column(
            "status",
            sa.String(length=24),
            server_default=sa.text("'present'"),
            nullable=False,
        ),
        sa.Column("late_minutes", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column(
            "early_leave_minutes",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("worked_minutes", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("overtime_minutes", sa.Integer(), server_default=sa.text("0"), nullable=False),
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
        sa.ForeignKeyConstraint(
            ["work_schedule_id"],
            ["work_schedules.id"],
            name="fk_attendances_work_schedule_id",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "employee_id",
            "attendance_date",
            name="uq_attendances_employee_date",
        ),
    )
    op.create_index("ix_attendances_attendance_date", "attendances", ["attendance_date"], unique=False)
    op.create_index("ix_attendances_company_code", "attendances", ["company_code"], unique=False)
    op.create_index("ix_attendances_create_by", "attendances", ["create_by"], unique=False)
    op.create_index("ix_attendances_employee_id", "attendances", ["employee_id"], unique=False)
    op.create_index("ix_attendances_status", "attendances", ["status"], unique=False)
    op.create_index("ix_attendances_work_schedule_id", "attendances", ["work_schedule_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_attendances_work_schedule_id", table_name="attendances")
    op.drop_index("ix_attendances_status", table_name="attendances")
    op.drop_index("ix_attendances_employee_id", table_name="attendances")
    op.drop_index("ix_attendances_create_by", table_name="attendances")
    op.drop_index("ix_attendances_company_code", table_name="attendances")
    op.drop_index("ix_attendances_attendance_date", table_name="attendances")
    op.drop_table("attendances")
