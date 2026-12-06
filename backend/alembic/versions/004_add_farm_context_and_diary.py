"""Add farm context and persistent farm diary.

Revision ID: 004_farm_context_diary
Revises: 003_admin_content_media
"""
from alembic import op
import sqlalchemy as sa

revision = "004_farm_context_diary"
down_revision = "003_admin_content_media"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if "farms" not in existing_tables:
        op.create_table(
            "farms",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False, index=True),
            sa.Column("name", sa.String(length=150), nullable=False),
            sa.Column("location_text", sa.String(length=255)),
            sa.Column("village_name", sa.String(length=100)),
            sa.Column("district_name", sa.String(length=100)),
            sa.Column("state_name", sa.String(length=100)),
            sa.Column("notes", sa.Text()),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
        )

    if "farmer_fields" in existing_tables:
        ff_cols = {c["name"] for c in inspector.get_columns("farmer_fields")}
        ff_additions = [
            sa.Column("farm_id", sa.Integer(), sa.ForeignKey("farms.id", name="fk_farmer_fields_farm_id"), nullable=True),
            sa.Column("area_unit", sa.String(length=20), server_default="acre"),
            sa.Column("location_text", sa.String(length=255)),
            sa.Column("water_source", sa.String(length=100)),
            sa.Column("crop_variety", sa.String(length=100)),
            sa.Column("season", sa.String(length=50)),
            sa.Column("previous_crop", sa.String(length=100)),
            sa.Column("expected_harvest", sa.Date()),
            sa.Column("notes", sa.Text()),
        ]
        missing = [col for col in ff_additions if col.name not in ff_cols]
        if missing:
            with op.batch_alter_table("farmer_fields") as batch:
                for col in missing:
                    batch.add_column(col)
        ff_indexes = {idx["name"] for idx in inspector.get_indexes("farmer_fields")}
        if "ix_farmer_fields_farm_id" not in ff_indexes:
            op.create_index("ix_farmer_fields_farm_id", "farmer_fields", ["farm_id"])

    if "field_crops" not in existing_tables:
        op.create_table(
            "field_crops",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False, index=True),
            sa.Column("field_id", sa.Integer(), sa.ForeignKey("farmer_fields.id"), nullable=False, index=True),
            sa.Column("crop_name", sa.String(length=100), nullable=False),
            sa.Column("variety", sa.String(length=100)), sa.Column("season", sa.String(length=50)),
            sa.Column("sowing_date", sa.Date()), sa.Column("expected_harvest", sa.Date()),
            sa.Column("stage_override", sa.String(length=80)), sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("notes", sa.Text()), sa.Column("created_at", sa.DateTime(), nullable=False),
        )

    if "farm_activities" not in existing_tables:
        op.create_table(
            "farm_activities",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False, index=True),
            sa.Column("field_id", sa.Integer(), sa.ForeignKey("farmer_fields.id"), index=True),
            sa.Column("crop_cycle_id", sa.Integer(), sa.ForeignKey("field_crops.id"), index=True),
            sa.Column("activity_date", sa.Date(), nullable=False, index=True),
            sa.Column("activity_type", sa.String(length=50), nullable=False, index=True),
            sa.Column("title", sa.String(length=255), nullable=False), sa.Column("category", sa.String(length=30), nullable=False, server_default="activity"),
            sa.Column("amount", sa.Float()), sa.Column("quantity", sa.Float()), sa.Column("unit", sa.String(length=30)),
            sa.Column("labour_count", sa.Integer()), sa.Column("notes", sa.Text()),
            sa.Column("created_at", sa.DateTime(), nullable=False), sa.Column("updated_at", sa.DateTime(), nullable=False),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())
    if "farm_activities" in existing_tables:
        op.drop_table("farm_activities")
    if "field_crops" in existing_tables:
        op.drop_table("field_crops")
    if "farmer_fields" in existing_tables:
        ff_indexes = {idx["name"] for idx in inspector.get_indexes("farmer_fields")}
        if "ix_farmer_fields_farm_id" in ff_indexes:
            op.drop_index("ix_farmer_fields_farm_id", table_name="farmer_fields")
        ff_cols = {c["name"] for c in inspector.get_columns("farmer_fields")}
        drop_cols = [
            name
            for name in ("notes", "expected_harvest", "previous_crop", "season", "crop_variety", "water_source", "location_text", "area_unit", "farm_id")
            if name in ff_cols
        ]
        if drop_cols:
            with op.batch_alter_table("farmer_fields") as batch:
                for name in drop_cols:
                    batch.drop_column(name)
    if "farms" in existing_tables:
        op.drop_table("farms")
