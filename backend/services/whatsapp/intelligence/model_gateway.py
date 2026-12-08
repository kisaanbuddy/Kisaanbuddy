"""Bounded AI Model Gateway for WhatsApp V2 Phase 2 with accurate token accounting & timeouts."""
from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from core.config import settings
from services.chat.gemini_service import extract_usage_counts, generate_with_retry, is_gemini_configured

log = logging.getLogger("krishiai.whatsapp.model_gateway")


@dataclass
class ModelCallResult:
    ok: bool
    text: str = ""
    model: str = "deterministic"
    prompt_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    token_source: str = "none"  # provider_reported | estimated | none
    latency_ms: float = 0.0
    error_code: Optional[str] = None


class TurnModelBudget:
    """Enforces per-turn model call limit & records accurate token provenance."""

    def __init__(self, *, max_calls: Optional[int] = None) -> None:
        self.max_calls = max(1, int(max_calls or getattr(settings, "WHATSAPP_AI_MAX_MODEL_CALLS_PER_TURN", 3)))
        self.calls_made = 0
        self.usage_records: List[Dict[str, Any]] = []

    def can_call(self) -> bool:
        return self.calls_made < self.max_calls and is_gemini_configured()

    async def generate_json(
        self,
        *,
        feature: str,
        contents: str,
        system_instruction: str,
        timeout_seconds: float = 10.0,
        max_output_tokens: int = 400,
    ) -> Optional[Dict[str, Any]]:
        res = await self.generate_text(
            feature=feature,
            contents=contents,
            system_instruction=system_instruction,
            response_mime_type="application/json",
            timeout_seconds=timeout_seconds,
            max_output_tokens=max_output_tokens,
            temperature=0.0,
        )
        if not res.ok or not res.text:
            return None
        try:
            parsed = json.loads(res.text)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            return None

    async def generate_text(
        self,
        *,
        feature: str,
        contents: str,
        system_instruction: str,
        response_mime_type: Optional[str] = None,
        timeout_seconds: float = 15.0,
        max_output_tokens: int = 700,
        temperature: float = 0.25,
    ) -> ModelCallResult:
        if self.calls_made >= self.max_calls:
            return ModelCallResult(ok=False, error_code="model_budget_exhausted")
        if not is_gemini_configured():
            return ModelCallResult(ok=False, error_code="gemini_not_configured")

        self.calls_made += 1
        t0 = time.perf_counter()
        try:
            resp, model_name = await asyncio.wait_for(
                generate_with_retry(
                    contents=contents,
                    feature=feature,
                    system_instruction=system_instruction,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                    response_mime_type=response_mime_type,
                    timeout_seconds=timeout_seconds,
                ),
                timeout=timeout_seconds + 2.0,
            )
            latency_ms = (time.perf_counter() - t0) * 1000
            raw_text = (getattr(resp, "text", None) or "").strip()
            counts = extract_usage_counts(resp) or {}
            p_tok = int(counts.get("input_tokens") or 0)
            o_tok = int(counts.get("output_tokens") or 0)
            t_tok = int(counts.get("total_tokens") or (p_tok + o_tok))
            if t_tok > 0:
                tok_src = "provider_reported"
            else:
                # Explicitly label estimated token count when provider metadata is omitted
                p_tok = max(1, len(contents) // 4)
                o_tok = max(1, len(raw_text) // 4)
                t_tok = p_tok + o_tok
                tok_src = "estimated"
            rec = {
                "feature": feature,
                "model": model_name,
                "token_source": tok_src,
                "prompt_tokens": p_tok,
                "output_tokens": o_tok,
                "total_tokens": t_tok,
                "latency_ms": round(latency_ms, 2),
                "status": "ok",
            }
            self.usage_records.append(rec)
            return ModelCallResult(
                ok=bool(raw_text),
                text=raw_text,
                model=model_name,
                prompt_tokens=p_tok,
                output_tokens=o_tok,
                total_tokens=t_tok,
                token_source=tok_src,
                latency_ms=latency_ms,
                error_code=None if raw_text else "empty_model_output",
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000
            code = type(exc).__name__
            self.usage_records.append({
                "feature": feature,
                "model": "gemini",
                "token_source": "none",
                "prompt_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "latency_ms": round(latency_ms, 2),
                "status": "error",
            })
            log.warning("WhatsApp Phase 2 model call (%s) failed: %s", feature, code)
            return ModelCallResult(ok=False, error_code=code, latency_ms=latency_ms)
