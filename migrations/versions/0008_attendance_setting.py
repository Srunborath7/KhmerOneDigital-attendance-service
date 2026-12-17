"""Create attendance_settings table.

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-17
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008"
down_revision: Union[str, None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "attendance_settings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("require_gps", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("enforce_geofence", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column(
            "allow_remote_check_in",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "allow_mobile_check_in",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "allow_web_check_in",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column("default_work_schedule_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "default_grace_minutes",
            sa.Integer(),
            server_default=sa.text("15"),
            nullable=False,
        ),
        sa.Column(
            "auto_check_out_enabled",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("auto_check_out_time", sa.Time(), nullable=True),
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
            ["default_work_schedule_id"],
            ["work_schedules.id"],
            name="fk_attendance_settings_default_work_schedule_id",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_attendance_settings_branch_id", "attendance_settings", ["branch_id"], unique=False)
    op.create_index("ix_attendance_settings_company_code", "attendance_settings", ["company_code"], unique=False)
    op.create_index("ix_attendance_settings_create_by", "attendance_settings", ["create_by"], unique=False)
    op.create_index(
        "ix_attendance_settings_default_work_schedule_id",
        "attendance_settings",
        ["default_work_schedule_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_attendance_settings_default_work_schedule_id",
        table_name="attendance_settings",
    )
    op.drop_index("ix_attendance_settings_create_by", table_name="attendance_settings")
    op.drop_index("ix_attendance_settings_company_code", table_name="attendance_settings")
    op.drop_index("ix_attendance_settings_branch_id", table_name="attendance_settings")
    op.drop_table("attendance_settings")
