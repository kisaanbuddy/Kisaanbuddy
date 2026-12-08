"""Response envelope formatting utilities for WhatsApp V2 Phase 2."""
from __future__ import annotations

from typing import Any, Dict, List

from services.whatsapp.response.renderer import chunk_whatsapp_text


def build_whatsapp_response_envelopes(reply_text: str) -> List[Dict[str, Any]]:
    chunks = chunk_whatsapp_text(reply_text)
    if not chunks:
        return []
    return [
        {
            "message_kind": "service",
            "payload_type": "text",
            "text": ch,
            "requires_opt_in": False,
            "requires_template_outside_window": False,
        }
        for ch in chunks
    ]
