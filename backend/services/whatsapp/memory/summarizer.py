"""Rolling summarization & compaction helpers preserving verified conversational facts."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from services.whatsapp.memory.contracts import ConversationTurnItem, WorkingMemory


def compact_turns_to_summary(
    *,
    turns: List[ConversationTurnItem],
    memory: WorkingMemory,
    max_recent_turns: int = 8,
) -> Tuple[List[ConversationTurnItem], Optional[Dict[str, Any]], Optional[int]]:
    """Compact oldest unsummarized turns beyond max_recent_turns into a factual summary."""
    unsummarized = [t for t in turns if not t.summarized]
    if len(unsummarized) <= max_recent_turns:
        return turns, None, None

    cutoff = len(unsummarized) - max_recent_turns
    to_compact = unsummarized[:cutoff]
    retained_recent = unsummarized[cutoff:]

    intents_seen: List[str] = []
    snippets: List[str] = []
    for item in to_compact:
        if item.intent and item.intent not in intents_seen:
            intents_seen.append(item.intent)
        if item.role == "user" and item.content.strip():
            snippets.append(item.content.strip()[:90])

    entities = memory.active_entities_dict()
    fact_parts: List[str] = []
    if entities.get("crop"):
        fact_parts.append(f"crop={entities['crop']}")
    if entities.get("location") or entities.get("state"):
        loc = ", ".join(str(x) for x in (entities.get("location"), entities.get("state")) if x)
        fact_parts.append(f"location={loc}")
    if intents_seen:
        fact_parts.append(f"topics={','.join(intents_seen[:4])}")
    if snippets:
        fact_parts.append(f"earlier_queries={'; '.join(snippets[-3:])}")

    prior = f"{memory.summary_text} | " if memory.summary_text else ""
    summary_text = f"{prior}{' | '.join(fact_parts)}"[:2500]
    memory.summary_text = summary_text

    end_seq = max(t.turn_sequence for t in to_compact)
    start_seq = min(t.turn_sequence for t in to_compact)
    for t in to_compact:
        t.summarized = True

    summary_record = {
        "start_seq": start_seq,
        "end_seq": end_seq,
        "summary_text": summary_text,
        "retained_facts": {
            "entities": entities,
            "intents": intents_seen,
        },
    }
    return retained_recent, summary_record, end_seq
