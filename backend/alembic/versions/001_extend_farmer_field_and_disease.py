"""extend models

Revision ID: 001_extend_models
Revises: 
Create Date: 2026-08-15 11:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_extend_models'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _ensure_pre001_base_tables(existing_tables: set[str]) -> None:
    """Create minimal pre-001 core tables when upgrading a brand-new empty DB.

    This preserves full Alembic-only initialization without calling ORM
    ``Base.metadata.create_all()`` and skips any table already present.
    """
    if "users" not in existing_tables:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("phone_number", sa.String(length=50), nullable=False, unique=True),
            sa.Column("name", sa.String(length=100), nullable=True),
            sa.Column("email", sa.String(length=255), nullable=True, unique=True),
            sa.Column("email_verified", sa.Boolean(), nullable=True, server_default=sa.false()),
            sa.Column("password_hash", sa.String(length=255), nullable=True),
            sa.Column("provider", sa.String(length=50), nullable=True, server_default="email"),
            sa.Column("provider_id", sa.String(length=255), nullable=True, unique=True),
            sa.Column("profile_image", sa.Text(), nullable=True),
            sa.Column("role", sa.String(length=50), nullable=True, server_default="Farmer"),
            sa.Column("is_active", sa.Boolean(), nullable=True, server_default=sa.true()),
            sa.Column("language", sa.String(length=10), nullable=True, server_default="en"),
            sa.Column("lat", sa.Float(), nullable=True),
            sa.Column("lon", sa.Float(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.Column("updated_at", sa.DateTime(), nullable=True),
            sa.Column("last_login_at", sa.DateTime(), nullable=True),
            sa.Column("last_seen_at", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_users_id", "users", ["id"])
        op.create_index("ix_users_phone_number", "users", ["phone_number"])

    if "crops" not in existing_tables:
        op.create_table(
            "crops",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(length=100), nullable=False, unique=True),
            sa.Column("scientific_name", sa.String(length=255), nullable=True),
            sa.Column("description", sa.Text(), nullable=True),
        )

    if "farmer_fields" not in existing_tables:
        op.create_table(
            "farmer_fields",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("field_name", sa.String(length=255), nullable=True),
            sa.Column("polygon_geojson", sa.Text(), nullable=True),
            sa.Column("crop_id", sa.Integer(), sa.ForeignKey("crops.id"), nullable=True),
            sa.Column("sowing_date", sa.Date(), nullable=True),
            sa.Column("soil_type", sa.String(length=50), nullable=True),
        )

    if "disease_detections" not in existing_tables:
        op.create_table(
            "disease_detections",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("field_id", sa.Integer(), sa.ForeignKey("farmer_fields.id"), nullable=True),
            sa.Column("image_url", sa.Text(), nullable=False),
            sa.Column("detected_disease", sa.String(length=255), nullable=True),
            sa.Column("confidence", sa.Float(), nullable=True),
            sa.Column("remedy_suggested", sa.Text(), nullable=True),
            sa.Column("detected_at", sa.DateTime(), nullable=True),
        )

    if "market_price_records" not in existing_tables:
        op.create_table(
            "market_price_records",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("commodity", sa.String(length=100), nullable=False),
            sa.Column("variety", sa.String(length=100), nullable=True),
            sa.Column("state", sa.String(length=100), nullable=False),
            sa.Column("district", sa.String(length=100), nullable=False),
            sa.Column("market_center", sa.String(length=150), nullable=False),
            sa.Column("arrival_date", sa.Date(), nullable=False),
            sa.Column("arrival_quantity", sa.Float(), nullable=True),
            sa.Column("arrival_unit", sa.String(length=50), nullable=True),
            sa.Column("min_price", sa.Float(), nullable=False),
            sa.Column("max_price", sa.Float(), nullable=False),
            sa.Column("modal_price", sa.Float(), nullable=False),
            sa.Column("source_name", sa.String(length=255), nullable=False),
            sa.Column("source_url", sa.String(length=500), nullable=True),
            sa.Column("data_retrieval_timestamp", sa.DateTime(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )

    if "agricultural_experts" not in existing_tables:
        op.create_table(
            "agricultural_experts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("name", sa.String(length=200), nullable=False),
            sa.Column("designation", sa.String(length=200), nullable=False),
            sa.Column("institution_name", sa.String(length=255), nullable=False),
            sa.Column("institution_type", sa.String(length=50), nullable=False),
            sa.Column("qualification", sa.String(length=200), nullable=True),
            sa.Column("specialization", sa.String(length=255), nullable=False),
            sa.Column("state", sa.String(length=100), nullable=False),
            sa.Column("district", sa.String(length=100), nullable=False),
            sa.Column("service_area", sa.String(length=255), nullable=True),
            sa.Column("crops_supported", sa.Text(), nullable=True),
            sa.Column("official_phone", sa.String(length=50), nullable=False),
            sa.Column("official_email", sa.String(length=200), nullable=True),
            sa.Column("official_website", sa.String(length=255), nullable=True),
            sa.Column("contact_type", sa.String(length=50), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("can_receive_referrals", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("verification_date", sa.Date(), nullable=True),
            sa.Column("source_attribution", sa.String(length=255), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )

    if "advisory_cases" not in existing_tables:
        op.create_table(
            "advisory_cases",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("case_id", sa.String(length=64), nullable=False, unique=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("assigned_expert_id", sa.Integer(), sa.ForeignKey("agricultural_experts.id"), nullable=True),
            sa.Column("farmer_name", sa.String(length=150), nullable=False),
            sa.Column("farmer_phone", sa.String(length=50), nullable=False),
            sa.Column("farmer_phone_masked", sa.String(length=50), nullable=True),
            sa.Column("preferred_contact_method", sa.String(length=30), nullable=False, server_default="phone"),
            sa.Column("consent_recorded", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("crop_name", sa.String(length=100), nullable=False),
            sa.Column("crop_variety", sa.String(length=100), nullable=True),
            sa.Column("state", sa.String(length=100), nullable=False),
            sa.Column("district", sa.String(length=100), nullable=False),
            sa.Column("village_or_tehsil", sa.String(length=150), nullable=True),
            sa.Column("growth_stage", sa.String(length=100), nullable=True),
            sa.Column("sowing_date", sa.Date(), nullable=True),
            sa.Column("visible_symptoms", sa.Text(), nullable=True),
            sa.Column("symptom_duration_days", sa.Integer(), nullable=True),
            sa.Column("affected_area_acres", sa.Float(), nullable=True),
            sa.Column("recent_weather_conditions", sa.String(length=255), nullable=True),
            sa.Column("fertilizer_pesticide_history", sa.Text(), nullable=True),
            sa.Column("image_url", sa.Text(), nullable=True),
            sa.Column("ai_predicted_disease", sa.String(length=255), nullable=True),
            sa.Column("ai_confidence", sa.Float(), nullable=True),
            sa.Column("ai_status", sa.String(length=50), nullable=True),
            sa.Column("ai_differentials", sa.Text(), nullable=True),
            sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
            sa.Column("priority", sa.String(length=20), nullable=False, server_default="normal"),
            sa.Column("expert_notes", sa.Text(), nullable=True),
            sa.Column("expert_recommendation", sa.Text(), nullable=True),
            sa.Column("follow_up_date", sa.Date(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.Column("updated_at", sa.DateTime(), nullable=True),
        )


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())
    _ensure_pre001_base_tables(existing_tables)

    inspector = sa.inspect(bind)
    ff_cols = {c["name"] for c in inspector.get_columns("farmer_fields")}
    missing_ff = [
        col for col in (
            sa.Column('acreage', sa.Float(), nullable=True),
            sa.Column('current_crop', sa.String(length=100), nullable=True),
            sa.Column('irrigation_type', sa.String(length=100), nullable=True),
        )
        if col.name not in ff_cols
    ]
    if missing_ff:
        with op.batch_alter_table('farmer_fields', schema=None) as batch_op:
            for col in missing_ff:
                batch_op.add_column(col)

    dd_cols = {c["name"] for c in inspector.get_columns("disease_detections")}
    if 'crop_name' not in dd_cols:
        with op.batch_alter_table('disease_detections', schema=None) as batch_op:
            batch_op.add_column(sa.Column('crop_name', sa.String(length=100), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if 'disease_detections' in existing_tables:
        dd_cols = {c["name"] for c in inspector.get_columns("disease_detections")}
        if 'crop_name' in dd_cols:
            with op.batch_alter_table('disease_detections', schema=None) as batch_op:
                batch_op.drop_column('crop_name')

    if 'farmer_fields' in existing_tables:
        ff_cols = {c["name"] for c in inspector.get_columns("farmer_fields")}
        drop_ff = [name for name in ('irrigation_type', 'current_crop', 'acreage') if name in ff_cols]
        if drop_ff:
            with op.batch_alter_table('farmer_fields', schema=None) as batch_op:
                for name in drop_ff:
                    batch_op.drop_column(name)
