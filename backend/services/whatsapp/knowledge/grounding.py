"""Evidence grounding bundle builder distinguishing live tool facts vs KB references."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List

from services.whatsapp.capabilities.contracts import CapabilityStatus, ToolExecutionResult


@dataclass
class EvidenceBundle:
    live_tool_results: List[ToolExecutionResult] = field(default_factory=list)
    kb_chunks: List[Dict[str, Any]] = field(default_factory=list)
    allowed_urls: List[str] = field(default_factory=list)
    has_unverified_or_unavailable_live: bool = False
    unavailable_reasons: List[str] = field(default_factory=list)

    def to_prompt_dict(self) -> Dict[str, Any]:
        return {
            "live_tools": [
                {
                    "tool": r.capability_name,
                    "status": r.status.value,
                    "summary": r.summary_text,
                    "source_url": r.source_url,
                    "source_name": r.source_name,
                    "freshness": r.freshness_note,
                    "data": r.data,
                }
                for r in self.live_tool_results
            ],
            "reference_kb": self.kb_chunks,
            "unavailable_reasons": self.unavailable_reasons,
        }

    def serialized_evidence_text(self) -> str:
        return json.dumps(self.to_prompt_dict(), ensure_ascii=False)


def build_evidence_bundle(
    *,
    tool_results: List[ToolExecutionResult],
    kb_chunks: List[Dict[str, Any]],
) -> EvidenceBundle:
    urls: List[str] = []
    unavail: List[str] = []
    for res in tool_results:
        if res.source_url and res.source_url not in urls:
            urls.append(res.source_url)
        if isinstance(res.data, dict):
            for s in res.data.get("schemes") or []:
                if isinstance(s, dict):
                    for u_key in ("official_source_url", "application_url"):
                        if s.get(u_key) and s[u_key] not in urls:
                            urls.append(str(s[u_key]))
        if res.status in (
            CapabilityStatus.UNAVAILABLE,
            CapabilityStatus.TEMPORARY_FAILURE,
            CapabilityStatus.NOT_FOUND,
            CapabilityStatus.UNAUTHORIZED,
        ):
            unavail.append(f"{res.capability_name}:{res.status.value}:{res.summary_text}")

    for ch in kb_chunks:
        for u in ch.get("source_urls") or []:
            if u not in urls:
                urls.append(u)

    return EvidenceBundle(
        live_tool_results=list(tool_results),
        kb_chunks=list(kb_chunks),
        allowed_urls=urls,
        has_unverified_or_unavailable_live=bool(unavail),
        unavailable_reasons=unavail,
    )
