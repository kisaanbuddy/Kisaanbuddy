"""Private, account-owned Mandi preferences and durable in-app notifications."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean, ForeignKey, UniqueConstraint
from db.session import Base


class MandiWatch(Base):
    __tablename__ = "mandi_watches"
    __table_args__ = (UniqueConstraint("user_id", "scope_key", name="uq_mandi_watch_scope"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    scope_key = Column(String(64), nullable=False)
    kind = Column(String(10), nullable=False)
    commodity = Column(String(100), nullable=True)
    variety = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    market_center = Column(String(150), nullable=True)
    target_price = Column(Float, nullable=True)
    alerts_enabled = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class MandiNotificationPreference(Base):
    __tablename__ = "mandi_notification_preferences"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    enabled = Column(Boolean, nullable=False, default=True)


class MandiInboxNotification(Base):
    __tablename__ = "mandi_inbox_notifications"
    __table_args__ = (UniqueConstraint("watch_id", "observation_id", name="uq_mandi_notification_observation"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    watch_id = Column(Integer, ForeignKey("mandi_watches.id"), nullable=False, index=True)
    observation_id = Column(Integer, ForeignKey("market_price_records.id"), nullable=False)
    commodity = Column(String(100), nullable=False)
    variety = Column(String(100), nullable=True)
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    market_center = Column(String(150), nullable=False)
    modal_price = Column(Float, nullable=False)
    target_price = Column(Float, nullable=False)
    arrival_date = Column(Date, nullable=False)
    source_url = Column(String(500), nullable=False)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
