"""WhatsApp V2 Phase 2 conversational intelligence & persistent memory tables.

Revision ID: 013_whatsapp_v2_phase2_memory
Revises: 012_whatsapp_v2_phase1_durable_messaging
"""
from alembic import op
import sqlalchemy as sa


revision = "013_whatsapp_v2_phase2_memory"
down_revision = "012_whatsapp_v2_phase1_durable_messaging"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())

    if "whatsapp_conversation_memory" not in existing:
        op.create_table(
            "whatsapp_conversation_memory",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, unique=True, index=True),
            sa.Column("schema_version", sa.Integer, nullable=False, server_default="1"),
            sa.Column("context_version", sa.Integer, nullable=False, server_default="1"),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("active_topic", sa.String(80), nullable=True),
            sa.Column("preferred_language", sa.String(16), nullable=False, server_default="en"),
            sa.Column("temporary_language", sa.String(16), nullable=True),
            sa.Column("entities_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("pending_clarification_json", sa.Text, nullable=True),
            sa.Column("topic_stack_json", sa.Text, nullable=False, server_default="[]"),
            sa.Column("recent_tool_refs_json", sa.Text, nullable=False, server_default="[]"),
            sa.Column("active_goals_json", sa.Text, nullable=False, server_default="[]"),
            sa.Column("last_user_intent", sa.String(64), nullable=True),
            sa.Column("memory_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("updated_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_conversation_turns" not in existing:
        op.create_table(
            "whatsapp_conversation_turns",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("turn_sequence", sa.Integer, nullable=False),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("role", sa.String(20), nullable=False),
            sa.Column("language", sa.String(16), nullable=False, server_default="en"),
            sa.Column("content", sa.Text, nullable=False),
            sa.Column("intent", sa.String(64), nullable=True),
            sa.Column("entities_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("summarized", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("conversation_id", "turn_sequence", "role", name="uq_wa_turn_conv_seq_role"),
        )

    if "whatsapp_conversation_summaries" not in existing:
        op.create_table(
            "whatsapp_conversation_summaries",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("start_seq", sa.Integer, nullable=False),
            sa.Column("end_seq", sa.Integer, nullable=False),
            sa.Column("summary_text", sa.Text, nullable=False),
            sa.Column("retained_facts_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_ai_session_mappings" not in existing:
        op.create_table(
            "whatsapp_ai_session_mappings",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, unique=True, index=True),
            sa.Column("session_key_hmac", sa.String(128), nullable=False, index=True),
            sa.Column("ai_session_id", sa.String(128), nullable=False),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("session_snapshot_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("turn_count", sa.Integer, nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("updated_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_intent_decisions" not in existing:
        op.create_table(
            "whatsapp_intent_decisions",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, unique=True),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("primary_intent", sa.String(64), nullable=False, index=True),
            sa.Column("secondary_intents_json", sa.Text, nullable=False, server_default="[]"),
            sa.Column("detected_language", sa.String(16), nullable=False),
            sa.Column("response_language", sa.String(16), nullable=False),
            sa.Column("confidence", sa.Float, nullable=False, server_default="0.0"),
            sa.Column("decision_source", sa.String(40), nullable=False),
            sa.Column("execution_action", sa.String(40), nullable=False),
            sa.Column("entities_json", sa.Text, nullable=False, server_default="{}"),
            sa.Column("used_context", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("clarification_asked", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("fallback_used", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("shadow_mode", sa.Boolean, nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_capability_executions" not in existing:
        op.create_table(
            "whatsapp_capability_executions",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("erasure_generation", sa.Integer, nullable=False, server_default="0"),
            sa.Column("capability_name", sa.String(80), nullable=False, index=True),
            sa.Column("status", sa.String(32), nullable=False),
            sa.Column("source_url", sa.String(300), nullable=True),
            sa.Column("duration_ms", sa.Float, nullable=False, server_default="0.0"),
            sa.Column("freshness_note", sa.String(200), nullable=True),
            sa.Column("error_code", sa.String(80), nullable=True),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )

    if "whatsapp_ai_usage_records" not in existing:
        op.create_table(
            "whatsapp_ai_usage_records",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("conversation_id", sa.Integer, sa.ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("inbound_event_id", sa.Integer, sa.ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("feature", sa.String(80), nullable=False),
            sa.Column("model", sa.String(80), nullable=False),
            sa.Column("token_source", sa.String(32), nullable=False, server_default="provider_reported"),
            sa.Column("prompt_tokens", sa.Integer, nullable=False, server_default="0"),
            sa.Column("output_tokens", sa.Integer, nullable=False, server_default="0"),
            sa.Column("total_tokens", sa.Integer, nullable=False, server_default="0"),
            sa.Column("latency_ms", sa.Float, nullable=False, server_default="0.0"),
            sa.Column("status", sa.String(32), nullable=False, server_default="ok"),
            sa.Column("created_at", sa.DateTime, nullable=False),
        )


def downgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    for table_name in (
        "whatsapp_ai_usage_records",
        "whatsapp_capability_executions",
        "whatsapp_intent_decisions",
        "whatsapp_ai_session_mappings",
        "whatsapp_conversation_summaries",
        "whatsapp_conversation_turns",
        "whatsapp_conversation_memory",
    ):
        if table_name in existing:
            op.drop_table(table_name)
