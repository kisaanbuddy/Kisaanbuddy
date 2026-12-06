"""Add supervised field pilot observation and expert review fields to advisory_cases.

Revision ID: 006_add_field_pilot_fields
Revises: 005_add_farmer_feedback
"""
from alembic import op
import sqlalchemy as sa

revision = "006_add_field_pilot_fields"
down_revision = "005_add_farmer_feedback"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "advisory_cases" not in set(inspector.get_table_names()):
        return

    cols = {c["name"] for c in inspector.get_columns("advisory_cases")}
    indexes = {idx["name"] for idx in inspector.get_indexes("advisory_cases")}

    additions = [
        sa.Column("model_version", sa.String(length=100), nullable=True),
        sa.Column("artifact_hash", sa.String(length=64), nullable=True),
        sa.Column("image_quality_json", sa.Text(), nullable=True),
        sa.Column("review_outcome", sa.String(length=50), nullable=True),
        sa.Column("expert_crop", sa.String(length=100), nullable=True),
        sa.Column("expert_disease", sa.String(length=150), nullable=True),
        sa.Column("expert_is_healthy", sa.Boolean(), nullable=True, server_default=sa.false()),
        sa.Column("reviewed_by_id", sa.Integer(), sa.ForeignKey("users.id", name="fk_advisory_cases_reviewed_by_id"), nullable=True),
        sa.Column("reviewer_name", sa.String(length=150), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("consent_for_research", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("session_id", sa.String(length=64), nullable=True),
        sa.Column("dhash", sa.String(length=32), nullable=True),
        sa.Column("image_storage_path", sa.String(length=255), nullable=True),
    ]
    missing_cols = [col for col in additions if col.name not in cols]
    missing_idx = [
        (name, col_name)
        for name, col_name in (
            ("ix_advisory_cases_review_outcome", "review_outcome"),
            ("ix_advisory_cases_session_id", "session_id"),
            ("ix_advisory_cases_dhash", "dhash"),
        )
        if name not in indexes
    ]
    if missing_cols or missing_idx:
        with op.batch_alter_table("advisory_cases") as batch_op:
            for col in missing_cols:
                batch_op.add_column(col)
            for name, col_name in missing_idx:
                batch_op.create_index(name, [col_name])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "advisory_cases" not in set(inspector.get_table_names()):
        return

    cols = {c["name"] for c in inspector.get_columns("advisory_cases")}
    indexes = {idx["name"] for idx in inspector.get_indexes("advisory_cases")}

    with op.batch_alter_table("advisory_cases") as batch_op:
        for idx_name in ("ix_advisory_cases_dhash", "ix_advisory_cases_session_id", "ix_advisory_cases_review_outcome"):
            if idx_name in indexes:
                batch_op.drop_index(idx_name)
        for col_name in (
            "image_storage_path", "dhash", "session_id", "consent_for_research",
            "reviewed_at", "reviewer_name", "reviewed_by_id", "expert_is_healthy",
            "expert_disease", "expert_crop", "review_outcome", "image_quality_json",
            "artifact_hash", "model_version",
        ):
            if col_name in cols:
                batch_op.drop_column(col_name)
