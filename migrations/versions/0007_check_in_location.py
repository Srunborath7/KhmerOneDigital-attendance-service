"""Create check_in_locations table.

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-17
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "check_in_locations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=True),
        sa.Column("latitude", sa.Numeric(precision=10, scale=7), nullable=False),
        sa.Column("longitude", sa.Numeric(precision=10, scale=7), nullable=False),
        sa.Column(
            "radius_meters",
            sa.Integer(),
            server_default=sa.text("100"),
            nullable=False,
        ),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("department_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("is_default", sa.Boolean(), server_default=sa.text("false"), nullable=False),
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
    op.create_index("ix_check_in_locations_branch_id", "check_in_locations", ["branch_id"], unique=False)
    op.create_index("ix_check_in_locations_company_code", "check_in_locations", ["company_code"], unique=False)
    op.create_index("ix_check_in_locations_create_by", "check_in_locations", ["create_by"], unique=False)
    op.create_index("ix_check_in_locations_department_id", "check_in_locations", ["department_id"], unique=False)
    op.create_index("ix_check_in_locations_name", "check_in_locations", ["name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_check_in_locations_name", table_name="check_in_locations")
    op.drop_index("ix_check_in_locations_department_id", table_name="check_in_locations")
    op.drop_index("ix_check_in_locations_create_by", table_name="check_in_locations")
    op.drop_index("ix_check_in_locations_company_code", table_name="check_in_locations")
    op.drop_index("ix_check_in_locations_branch_id", table_name="check_in_locations")
    op.drop_table("check_in_locations")
