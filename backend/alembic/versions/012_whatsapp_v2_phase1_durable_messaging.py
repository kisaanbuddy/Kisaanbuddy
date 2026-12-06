"""WhatsApp V2 Phase 1 durable messaging architecture tables.

Revision ID: 012_whatsapp_v2_phase1_durable_messaging
Revises: 011_mandi_preferences
"""
from alembic import op
import sqlalchemy as sa


revision = "012_whatsapp_v2_phase1_durable_messaging"
down_revision = "011_mandi_preferences"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())

    if "whatsapp_conversations" not in existing:
        op.create_table(
            "whatsapp_conversations",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("provider", sa.String(32), nullable=False, server_default="meta_cloud_api"),
            sa.Column("phone_number_id", sa.String(64), nullable=False, server_default="default", index=True),
            sa.Column("normalized_phone", sa.String(50), nullable=False, index=True),
            sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True, index=True),
            sa.Column("language", sa.String(10), nullable=False, server_default="en"),
            sa.Column("state", sa.String(50), nullable=False, server_default="NEW_USER"),
            sa.Column("context_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("version", sa.Integer, nullable=False, server_default="1"),
            sa.Column("next_inbound_seq", sa.Integer, nullable=False, server_default="1"),
            sa.Column("last_completed_seq", sa.Integer, nullable=False, server_default="0"),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("opted_in", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("session_expires_at", sa.DateTime, nullable=True),
            sa.Column("last_inbound_at", sa.DateTime, nullable=True),
            sa.Column("last_outbound_at", sa.DateTime, nullable=True),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("updated_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("provider", "phone_number_id", "normalized_phone", name="uq_wa_conv_identity"),
        )

    if "whatsapp_inbound_events" not in existing:
        op.create_table(
            "whatsapp_inbound_events",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id"), nullable=False, index=True),
            sa.Column("provider", sa.String(32), nullable=False, server_default="meta_cloud_api"),
            sa.Column("phone_number_id", sa.String(64), nullable=False, server_default="default"),
            sa.Column("external_message_id", sa.String(128), nullable=False, index=True),
            sa.Column("normalized_phone", sa.String(50), nullable=False, index=True),
            sa.Column("sequence_number", sa.Integer, nullable=False),
            sa.Column("correlation_id", sa.String(64), nullable=False, index=True),
            sa.Column("message_type", sa.String(50), nullable=False),
            sa.Column("raw_payload_json", sa.Text, nullable=False),
            sa.Column("normalized_payload_json", sa.Text, nullable=False),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("status", sa.String(30), nullable=False, server_default="received", index=True),
            sa.Column("received_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("provider", "phone_number_id", "external_message_id", name="uq_wa_inbound_dedup"),
        )

    if "whatsapp_processing_jobs" not in existing:
        op.create_table(
            "whatsapp_processing_jobs",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id"), nullable=False, unique=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id"), nullable=False, index=True),
            sa.Column("sequence_number", sa.Integer, nullable=False),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("status", sa.String(30), nullable=False, server_default="PENDING", index=True),
            sa.Column("attempt_count", sa.Integer, nullable=False, server_default="0"),
            sa.Column("max_attempts", sa.Integer, nullable=False, server_default="5"),
            sa.Column("fencing_token", sa.Integer, nullable=False, server_default="0"),
            sa.Column("lease_token", sa.String(64), nullable=True),
            sa.Column("lease_owner", sa.String(64), nullable=True),
            sa.Column("lease_expires_at", sa.DateTime, nullable=True, index=True),
            sa.Column("next_retry_at", sa.DateTime, nullable=True, index=True),
            sa.Column("last_error_code", sa.String(100), nullable=True),
            sa.Column("last_error_message", sa.Text, nullable=True),
            sa.Column("completed_at", sa.DateTime, nullable=True),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("updated_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_outbound_jobs" not in existing:
        op.create_table(
            "whatsapp_outbound_jobs",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id"), nullable=True, index=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id"), nullable=True, index=True),
            sa.Column("logical_message_id", sa.String(100), nullable=False),
            sa.Column("multipart_index", sa.Integer, nullable=False, server_default="0"),
            sa.Column("provider", sa.String(32), nullable=False, server_default="meta_cloud_api"),
            sa.Column("phone_number_id", sa.String(64), nullable=False, server_default="default"),
            sa.Column("normalized_phone", sa.String(50), nullable=False, index=True),
            sa.Column("correlation_id", sa.String(64), nullable=False, index=True),
            sa.Column("message_kind", sa.String(40), nullable=False, server_default="service"),
            sa.Column("payload_type", sa.String(40), nullable=False, server_default="text"),
            sa.Column("payload_json", sa.Text, nullable=False),
            sa.Column("requires_opt_in", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("requires_template_outside_window", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("status", sa.String(30), nullable=False, server_default="PENDING", index=True),
            sa.Column("attempt_count", sa.Integer, nullable=False, server_default="0"),
            sa.Column("max_attempts", sa.Integer, nullable=False, server_default="5"),
            sa.Column("fencing_token", sa.Integer, nullable=False, server_default="0"),
            sa.Column("lease_token", sa.String(64), nullable=True),
            sa.Column("lease_owner", sa.String(64), nullable=True),
            sa.Column("lease_expires_at", sa.DateTime, nullable=True, index=True),
            sa.Column("next_retry_at", sa.DateTime, nullable=True, index=True),
            sa.Column("provider_message_id", sa.String(128), nullable=True, unique=True, index=True),
            sa.Column("status_rank", sa.Integer, nullable=False, server_default="0"),
            sa.Column("delivery_uncertain", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("consent_checked_at", sa.DateTime, nullable=True),
            sa.Column("last_error_code", sa.String(100), nullable=True),
            sa.Column("last_error_message", sa.Text, nullable=True),
            sa.Column("sent_at", sa.DateTime, nullable=True),
            sa.Column("delivered_at", sa.DateTime, nullable=True),
            sa.Column("read_at", sa.DateTime, nullable=True),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("updated_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("logical_message_id", "multipart_index", name="uq_wa_outbound_logical_part"),
        )

    if "whatsapp_delivery_attempts" not in existing:
        op.create_table(
            "whatsapp_delivery_attempts",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("outbound_job_id", sa.Integer, sa.ForeignKey("whatsapp_outbound_jobs.id"), nullable=False, index=True),
            sa.Column("attempt_number", sa.Integer, nullable=False),
            sa.Column("fencing_token", sa.Integer, nullable=False, server_default="0"),
            sa.Column("worker_id", sa.String(64), nullable=True),
            sa.Column("outcome", sa.String(40), nullable=False),
            sa.Column("http_status", sa.Integer, nullable=True),
            sa.Column("provider_message_id", sa.String(128), nullable=True),
            sa.Column("error_code", sa.String(100), nullable=True),
            sa.Column("error_message", sa.Text, nullable=True),
            sa.Column("duration_ms", sa.Float, nullable=False, server_default="0.0"),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_status_events" not in existing:
        op.create_table(
            "whatsapp_status_events",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("provider", sa.String(32), nullable=False, server_default="meta_cloud_api"),
            sa.Column("phone_number_id", sa.String(64), nullable=True),
            sa.Column("provider_message_id", sa.String(128), nullable=False, index=True),
            sa.Column("status", sa.String(40), nullable=False),
            sa.Column("status_rank", sa.Integer, nullable=False, server_default="0"),
            sa.Column("provider_timestamp", sa.String(64), nullable=True),
            sa.Column("raw_payload_json", sa.Text, nullable=False),
            sa.Column("matched_outbound_job_id", sa.Integer, sa.ForeignKey("whatsapp_outbound_jobs.id"), nullable=True, index=True),
            sa.Column("reconciled", sa.Boolean, nullable=False, server_default=sa.false(), index=True),
            sa.Column("applied", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("ignore_reason", sa.String(100), nullable=True),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_worker_heartbeats" not in existing:
        op.create_table(
            "whatsapp_worker_heartbeats",
            sa.Column("worker_name", sa.String(80), primary_key=True),
            sa.Column("worker_role", sa.String(40), nullable=False),
            sa.Column("last_heartbeat_at", sa.DateTime, nullable=False),
            sa.Column("processed_count", sa.Integer, nullable=False, server_default="0"),
            sa.Column("failed_count", sa.Integer, nullable=False, server_default="0"),
            sa.Column("details_json", sa.Text, nullable=True),
        )

    if "whatsapp_observability_counters" not in existing:
        op.create_table(
            "whatsapp_observability_counters",
            sa.Column("metric_name", sa.String(100), primary_key=True),
            sa.Column("metric_value", sa.Integer, nullable=False, server_default="0"),
            sa.Column("updated_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_idempotent_actions" not in existing:
        op.create_table(
            "whatsapp_idempotent_actions",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("action_key", sa.String(128), nullable=False, unique=True),
            sa.Column("action_type", sa.String(60), nullable=False),
            sa.Column("result_json", sa.Text, nullable=False),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )


def downgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    for tbl in (
        "whatsapp_idempotent_actions",
        "whatsapp_observability_counters",
        "whatsapp_worker_heartbeats",
        "whatsapp_status_events",
        "whatsapp_delivery_attempts",
        "whatsapp_outbound_jobs",
        "whatsapp_processing_jobs",
        "whatsapp_inbound_events",
        "whatsapp_conversations",
    ):
        if tbl in existing:
            op.drop_table(tbl)
