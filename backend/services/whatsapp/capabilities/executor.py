"""Bounded capability execution engine enforcing timeouts and max tool-calls per turn."""
from __future__ import annotations

import asyncio
import time
from typing import Any, Dict, List, Tuple

from core.config import settings
from services.whatsapp.capabilities.contracts import CapabilityStatus, ToolExecutionResult
from services.whatsapp.capabilities.registry import CapabilityRegistry, capability_registry


class CapabilityExecutor:
    """Executes planned capability calls safely under turn deadlines without holding DB locks."""

    def __init__(self, registry: CapabilityRegistry = capability_registry) -> None:
        self.registry = registry

    async def execute_plan(
        self,
        planned_calls: List[Tuple[str, Dict[str, Any]]],
        *,
        ctx: Dict[str, Any],
        remaining_budget_seconds: Optional[float] = None,
    ) -> List[ToolExecutionResult]:
        if not planned_calls:
            return []

        max_calls = max(1, int(getattr(settings, "WHATSAPP_AI_MAX_TOOL_CALLS_PER_TURN", 4)))
        capped = planned_calls[:max_calls]
        deadline = (
            remaining_budget_seconds
            if remaining_budget_seconds is not None
            else float(getattr(settings, "WHATSAPP_AI_TURN_DEADLINE_SECONDS", 25.0))
        )

        async def _run_one(cap_name: str, params: Dict[str, Any]) -> ToolExecutionResult:
            spec = self.registry.get(cap_name)
            per_timeout = min(spec.timeout_seconds if spec else 10.0, max(1.0, deadline))
            t0 = time.perf_counter()
            try:
                return await asyncio.wait_for(self.registry.invoke(cap_name, params, ctx), timeout=per_timeout)
            except asyncio.TimeoutError:
                return ToolExecutionResult(
                    capability_name=cap_name,
                    status=CapabilityStatus.TEMPORARY_FAILURE,
                    summary_text=f"'{cap_name}' timed out before returning verified data.",
                    error_code="timeout",
                    duration_ms=(time.perf_counter() - t0) * 1000,
                )

        if len(capped) == 1:
            return [await _run_one(capped[0][0], capped[0][1])]

        results = await asyncio.gather(*[_run_one(name, prm) for name, prm in capped], return_exceptions=False)
        return list(results)
