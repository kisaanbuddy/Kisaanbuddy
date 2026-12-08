"""Typed capability contracts & status taxonomy for WhatsApp V2 Phase 2."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Awaitable, Callable, Dict, List, Optional


class CapabilityStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    NOT_FOUND = "NOT_FOUND"
    UNAVAILABLE = "UNAVAILABLE"
    STALE = "STALE"
    INVALID_INPUT = "INVALID_INPUT"
    UNAUTHORIZED = "UNAUTHORIZED"
    TEMPORARY_FAILURE = "TEMPORARY_FAILURE"


@dataclass
class ToolExecutionResult:
    capability_name: str
    status: CapabilityStatus
    data: Dict[str, Any] = field(default_factory=dict)
    summary_text: str = ""
    source_url: Optional[str] = None
    source_name: Optional[str] = None
    fetched_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    freshness_note: Optional[str] = None
    duration_ms: float = 0.0
    error_code: Optional[str] = None
    business_actions: List[Dict[str, Any]] = field(default_factory=list)
    missing_slots: List[str] = field(default_factory=list)

    @property
    def is_usable_evidence(self) -> bool:
        return self.status in (CapabilityStatus.SUCCESS, CapabilityStatus.PARTIAL)

    def to_telemetry_dict(self) -> Dict[str, Any]:
        return {
            "capability_name": self.capability_name,
            "status": self.status.value,
            "source_url": self.source_url,
            "duration_ms": round(self.duration_ms, 2),
            "freshness_note": self.freshness_note,
            "error_code": self.error_code,
        }


CapabilityHandler = Callable[..., Awaitable[ToolExecutionResult]]


@dataclass
class CapabilitySpec:
    name: str
    description: str
    required_slots: List[str] = field(default_factory=list)
    optional_slots: List[str] = field(default_factory=list)
    requires_auth: bool = False
    is_live_data: bool = False
    timeout_seconds: float = 10.0
    handler: Optional[CapabilityHandler] = None
