"""Private Mandi watchlists, preferences and durable in-app notifications."""
from alembic import op
import sqlalchemy as sa

revision = "011_mandi_preferences"
down_revision = "010_enterprise_whatsapp_upgrade"
branch_labels = None
depends_on = None


def upgrade():
    # Freeze the schema here: historical migrations must not depend on future
    # ORM changes or on whether the application model registry was imported.
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    if "mandi_watches" not in existing:
        op.create_table("mandi_watches",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False, index=True),
            sa.Column("scope_key", sa.String(64), nullable=False),
            sa.Column("kind", sa.String(10), nullable=False),
            sa.Column("commodity", sa.String(100)), sa.Column("variety", sa.String(100)),
            sa.Column("state", sa.String(100)), sa.Column("district", sa.String(100)),
            sa.Column("market_center", sa.String(150)), sa.Column("target_price", sa.Float),
            sa.Column("alerts_enabled", sa.Boolean, nullable=False),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("user_id", "scope_key", name="uq_mandi_watch_scope"))
    if "mandi_notification_preferences" not in existing:
        op.create_table("mandi_notification_preferences",
            sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), primary_key=True),
            sa.Column("enabled", sa.Boolean, nullable=False))
    if "mandi_inbox_notifications" not in existing:
        op.create_table("mandi_inbox_notifications",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False, index=True),
            sa.Column("watch_id", sa.Integer, sa.ForeignKey("mandi_watches.id"), nullable=False, index=True),
            sa.Column("observation_id", sa.Integer, sa.ForeignKey("market_price_records.id"), nullable=False),
            sa.Column("commodity", sa.String(100), nullable=False), sa.Column("variety", sa.String(100)),
            sa.Column("state", sa.String(100), nullable=False), sa.Column("district", sa.String(100), nullable=False),
            sa.Column("market_center", sa.String(150), nullable=False),
            sa.Column("modal_price", sa.Float, nullable=False), sa.Column("target_price", sa.Float, nullable=False),
            sa.Column("arrival_date", sa.Date, nullable=False), sa.Column("source_url", sa.String(500), nullable=False),
            sa.Column("read_at", sa.DateTime), sa.Column("created_at", sa.DateTime, nullable=False),
            sa.UniqueConstraint("watch_id", "observation_id", name="uq_mandi_notification_observation"))


def downgrade():
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    for name in ("mandi_inbox_notifications", "mandi_notification_preferences", "mandi_watches"):
        if name in existing:
            op.drop_table(name)
