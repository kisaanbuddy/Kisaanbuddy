"""Add one-time OTP registration grants.

Revision ID: 002_otp_registration_grants
Revises: 001_extend_models
"""
from alembic import op
import sqlalchemy as sa


revision = "002_otp_registration_grants"
down_revision = "001_extend_models"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())
    if "otp_registration_grants" not in existing_tables:
        op.create_table(
            "otp_registration_grants",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("phone_number", sa.String(length=50), nullable=False, unique=True),
            sa.Column("token_hash", sa.String(length=64), nullable=False),
            sa.Column("expires_at", sa.DateTime(), nullable=False),
            sa.Column("used_at", sa.DateTime(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_otp_registration_grants_phone_number", "otp_registration_grants", ["phone_number"])
    else:
        existing_idx = {idx["name"] for idx in inspector.get_indexes("otp_registration_grants")}
        if "ix_otp_registration_grants_phone_number" not in existing_idx:
            op.create_index("ix_otp_registration_grants_phone_number", "otp_registration_grants", ["phone_number"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "otp_registration_grants" in set(inspector.get_table_names()):
        existing_idx = {idx["name"] for idx in inspector.get_indexes("otp_registration_grants")}
        if "ix_otp_registration_grants_phone_number" in existing_idx:
            op.drop_index("ix_otp_registration_grants_phone_number", table_name="otp_registration_grants")
        op.drop_table("otp_registration_grants")
