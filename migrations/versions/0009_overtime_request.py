"""Create overtime_requests table.

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-18
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0009"
down_revision: Union[str, None] = "0008"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "overtime_requests",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("overtime_date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("total_hours", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column(
            "overtime_type",
            sa.String(length=20),
            server_default=sa.text("'weekday'"),
            nullable=False,
        ),
        sa.Column(
            "multiplier",
            sa.Numeric(precision=4, scale=2),
            server_default=sa.text("1.50"),
            nullable=False,
        ),
        sa.Column("reason", sa.String(length=500), nullable=True),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_note", sa.String(length=500), nullable=True),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("department_id", postgresql.UUID(as_uuid=True), nullable=True),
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
    op.create_index("ix_overtime_requests_branch_id", "overtime_requests", ["branch_id"], unique=False)
    op.create_index("ix_overtime_requests_company_code", "overtime_requests", ["company_code"], unique=False)
    op.create_index("ix_overtime_requests_create_by", "overtime_requests", ["create_by"], unique=False)
    op.create_index("ix_overtime_requests_department_id", "overtime_requests", ["department_id"], unique=False)
    op.create_index("ix_overtime_requests_employee_id", "overtime_requests", ["employee_id"], unique=False)
    op.create_index("ix_overtime_requests_overtime_date", "overtime_requests", ["overtime_date"], unique=False)
    op.create_index("ix_overtime_requests_reviewed_by", "overtime_requests", ["reviewed_by"], unique=False)
    op.create_index("ix_overtime_requests_status", "overtime_requests", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_overtime_requests_status", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_reviewed_by", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_overtime_date", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_employee_id", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_department_id", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_create_by", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_company_code", table_name="overtime_requests")
    op.drop_index("ix_overtime_requests_branch_id", table_name="overtime_requests")
    op.drop_table("overtime_requests")
