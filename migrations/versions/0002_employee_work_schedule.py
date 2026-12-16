"""Create employee_work_schedules table.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-16
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "employee_work_schedules",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("work_schedule_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_to", sa.Date(), nullable=True),
        sa.Column("notes", sa.String(length=255), nullable=True),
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
            name="fk_employee_work_schedules_work_schedule_id",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_employee_work_schedules_company_code",
        "employee_work_schedules",
        ["company_code"],
        unique=False,
    )
    op.create_index(
        "ix_employee_work_schedules_create_by",
        "employee_work_schedules",
        ["create_by"],
        unique=False,
    )
    op.create_index(
        "ix_employee_work_schedules_effective_from",
        "employee_work_schedules",
        ["effective_from"],
        unique=False,
    )
    op.create_index(
        "ix_employee_work_schedules_effective_to",
        "employee_work_schedules",
        ["effective_to"],
        unique=False,
    )
    op.create_index(
        "ix_employee_work_schedules_employee_id",
        "employee_work_schedules",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        "ix_employee_work_schedules_work_schedule_id",
        "employee_work_schedules",
        ["work_schedule_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_employee_work_schedules_work_schedule_id", table_name="employee_work_schedules")
    op.drop_index("ix_employee_work_schedules_employee_id", table_name="employee_work_schedules")
    op.drop_index("ix_employee_work_schedules_effective_to", table_name="employee_work_schedules")
    op.drop_index("ix_employee_work_schedules_effective_from", table_name="employee_work_schedules")
    op.drop_index("ix_employee_work_schedules_create_by", table_name="employee_work_schedules")
    op.drop_index("ix_employee_work_schedules_company_code", table_name="employee_work_schedules")
    op.drop_table("employee_work_schedules")
