"""WhatsApp-native formatting, smart chunking without number/sentence splits, and Meta UI limits."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

MAX_WHATSAPP_CHUNK_CHARS = 3200
MAX_BUTTON_TITLE_CHARS = 20


def format_for_whatsapp(text: str) -> str:
    """Convert heavy Markdown headings/syntax into clean WhatsApp-native emphasis."""
    if not text:
        return ""
    out = text.replace("\r\n", "\n")
    # Convert Markdown ### Heading -> *Heading*
    out = re.sub(r"(?m)^#{1,6}\s+(.+?)\s*$", r"*\1*", out)
    # Convert **bold** -> *bold* (WhatsApp single-asterisk bold)
    out = re.sub(r"\*\*(.+?)\*\*", r"*\1*", out)
    # Collapse excessive blank lines
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def chunk_whatsapp_text(text: str, *, max_chars: int = MAX_WHATSAPP_CHUNK_CHARS) -> List[str]:
    """Split long replies at paragraph/sentence boundaries without tearing dosages, numbers, or bullets."""
    clean = (text or "").strip()
    if not clean:
        return []
    if len(clean) <= max_chars:
        return [clean]

    paragraphs = clean.split("\n\n")
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        candidate = f"{current}\n\n{para}".strip() if current else para.strip()
        if len(candidate) <= max_chars:
            current = candidate
            continue
        if current:
            chunks.append(current)
            current = ""
        if len(para) <= max_chars:
            current = para.strip()
            continue
        # Split long single paragraph on sentence endings preserving punctuation and numbers
        sentences = re.split(r"(?<=[.!?।])\s+", para.strip())
        for sent in sentences:
            if not sent:
                continue
            cand_s = f"{current} {sent}".strip() if current else sent
            if len(cand_s) <= max_chars:
                current = cand_s
            else:
                if current:
                    chunks.append(current)
                current = sent[:max_chars]
    if current:
        chunks.append(current)
    return chunks


def make_quick_buttons(buttons: List[Dict[str, str]]) -> Optional[Dict[str, Any]]:
    """Build Meta interactive button payload enforcing strict <=3 buttons and <=20 char titles."""
    cleaned = []
    for btn in (buttons or [])[:3]:
        bid = str(btn.get("id") or "")[:64].strip()
        title = str(btn.get("title") or "")[:MAX_BUTTON_TITLE_CHARS].strip()
        if bid and title:
            cleaned.append({"id": bid, "title": title})
    if not cleaned:
        return None
    return {"buttons": cleaned}
