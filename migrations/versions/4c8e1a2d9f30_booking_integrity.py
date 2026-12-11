"""Preserve booking phone numbers and prevent double booking.

Revision ID: 4c8e1a2d9f30
Revises: e9a0b1defcff
Create Date: 2026-12-11
"""
from alembic import op
import sqlalchemy as sa

revision = "4c8e1a2d9f30"
down_revision = "e9a0b1defcff"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("booking") as batch_op:
        batch_op.alter_column(
            "contact",
            existing_type=sa.Integer(),
            type_=sa.String(length=32),
            existing_nullable=True,
        )
        batch_op.create_unique_constraint(
            "uq_booking_timeslot_id", ["timeslot_id"]
        )


def downgrade():
    with op.batch_alter_table("booking") as batch_op:
        batch_op.drop_constraint("uq_booking_timeslot_id", type_="unique")
        batch_op.alter_column(
            "contact",
            existing_type=sa.String(length=32),
            type_=sa.Integer(),
            existing_nullable=True,
        )
