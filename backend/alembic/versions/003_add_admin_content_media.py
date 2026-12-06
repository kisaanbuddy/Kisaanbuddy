"""Add persisted content overrides and owner-managed media.

Revision ID: 003_admin_content_media
Revises: 002_otp_registration_grants
"""
from alembic import op
import sqlalchemy as sa

revision = "003_admin_content_media"
down_revision = "002_otp_registration_grants"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if "site_content" not in existing_tables:
        op.create_table(
            "site_content",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("locale", sa.String(length=10), nullable=False),
            sa.Column("content_key", sa.String(length=255), nullable=False, unique=True),
            sa.Column("value", sa.Text(), nullable=False),
            sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("updated_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_site_content_locale", "site_content", ["locale"])
    else:
        existing_idx = {idx["name"] for idx in inspector.get_indexes("site_content")}
        if "ix_site_content_locale" not in existing_idx:
            op.create_index("ix_site_content_locale", "site_content", ["locale"])

    if "media_assets" not in existing_tables:
        op.create_table(
            "media_assets",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("filename", sa.String(length=255), nullable=False),
            sa.Column("content_type", sa.String(length=100), nullable=False),
            sa.Column("data", sa.LargeBinary(), nullable=False),
            sa.Column("size_bytes", sa.Integer(), nullable=False),
            sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("uploaded_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())
    if "media_assets" in existing_tables:
        op.drop_table("media_assets")
    if "site_content" in existing_tables:
        existing_idx = {idx["name"] for idx in inspector.get_indexes("site_content")}
        if "ix_site_content_locale" in existing_idx:
            op.drop_index("ix_site_content_locale", table_name="site_content")
        op.drop_table("site_content")
