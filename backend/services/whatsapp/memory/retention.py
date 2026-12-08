"""Retention & memory hygiene helpers for WhatsApp V2 Phase 2."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict
from sqlalchemy.orm import Session

from db.models import WhatsAppConversationTurn, WhatsAppIntentDecision, WhatsAppAIUsageRecord


def prune_stale_telemetry(db: Session, *, older_than_days: int = 90) -> Dict[str, int]:
    """Delete aged operational traces older than configured retention window."""
    cutoff = datetime.utcnow() - timedelta(days=max(7, older_than_days))
    dec = db.query(WhatsAppIntentDecision).filter(WhatsAppIntentDecision.created_at < cutoff).delete()
    usage = db.query(WhatsAppAIUsageRecord).filter(WhatsAppAIUsageRecord.created_at < cutoff).delete()
    turns = (
        db.query(WhatsAppConversationTurn)
        .filter(WhatsAppConversationTurn.created_at < cutoff, WhatsAppConversationTurn.summarized == True)  # noqa: E712
        .delete()
    )
    return {"intent_decisions": int(dec or 0), "ai_usage": int(usage or 0), "summarized_turns": int(turns or 0)}
