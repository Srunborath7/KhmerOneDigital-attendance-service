"""Create event_types and events tables.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-17
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "event_types",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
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
    op.create_index("ix_event_types_company_code", "event_types", ["company_code"], unique=False)
    op.create_index("ix_event_types_create_by", "event_types", ["create_by"], unique=False)
    op.create_index("ix_event_types_name", "event_types", ["name"], unique=False)

    op.create_table(
        "events",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("event_type_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("location", sa.String(length=200), nullable=True),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_all_day", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("color", sa.String(length=20), server_default=sa.text("'#2563EB'"), nullable=True),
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
        sa.ForeignKeyConstraint(
            ["event_type_id"],
            ["event_types.id"],
            name="fk_events_event_type_id",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_events_branch_id", "events", ["branch_id"], unique=False)
    op.create_index("ix_events_company_code", "events", ["company_code"], unique=False)
    op.create_index("ix_events_create_by", "events", ["create_by"], unique=False)
    op.create_index("ix_events_department_id", "events", ["department_id"], unique=False)
    op.create_index("ix_events_end_at", "events", ["end_at"], unique=False)
    op.create_index("ix_events_event_type_id", "events", ["event_type_id"], unique=False)
    op.create_index("ix_events_start_at", "events", ["start_at"], unique=False)
    op.create_index("ix_events_title", "events", ["title"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_events_title", table_name="events")
    op.drop_index("ix_events_start_at", table_name="events")
    op.drop_index("ix_events_event_type_id", table_name="events")
    op.drop_index("ix_events_end_at", table_name="events")
    op.drop_index("ix_events_department_id", table_name="events")
    op.drop_index("ix_events_create_by", table_name="events")
    op.drop_index("ix_events_company_code", table_name="events")
    op.drop_index("ix_events_branch_id", table_name="events")
    op.drop_table("events")

    op.drop_index("ix_event_types_name", table_name="event_types")
    op.drop_index("ix_event_types_create_by", table_name="event_types")
    op.drop_index("ix_event_types_company_code", table_name="event_types")
    op.drop_table("event_types")
