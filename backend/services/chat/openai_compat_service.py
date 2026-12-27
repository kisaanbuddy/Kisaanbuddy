"""OpenAI-compatible multi-provider client for KisaanBuddy.

Supports streaming chat completions, function/tool calling, optional multimodal
vision inputs, retries, and ordered fallback across all configured providers
from `free_llm_providers.py`.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
from typing import Any, AsyncIterator, Dict, List, Optional, Tuple

import httpx

from core.config import settings
from services.chat.free_llm_providers import get_configured_openai_compat_chain
from services.chat.gemini_service import redact_secrets, usage_tracker

log = logging.getLogger("krishiai.openai_compat")


class OpenAICompatError(Exception):
    def __init__(
        self,
        message: str,
        *,
        code: str = "openai_compat_error",
        status_code: int = 503,
        retryable: bool = False,
        user_message: Optional[str] = None,
    ) -> None:
        clean = redact_secrets(message)
        super().__init__(clean)
        self.code = code
        self.status_code = status_code
        self.retryable = retryable
        self.user_message = user_message or clean


class OpenAICompatAuthError(OpenAICompatError):
    def __init__(self, message: str) -> None:
        super().__init__(
            message,
            code="auth_failed",
            status_code=503,
            retryable=False,
            user_message="AI provider authentication failed. Please check the configured provider API key.",
        )


class OpenAICompatRateLimitError(OpenAICompatError):
    def __init__(self, message: str) -> None:
        super().__init__(
            message,
            code="rate_limited",
            status_code=429,
            retryable=True,
            user_message="AI provider rate limit reached right now. Please retry in a few seconds.",
        )


def _build_headers(target: Dict[str, Any]) -> Dict[str, str]:
    headers: Dict[str, str] = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream, application/json",
    }
    if target.get("auth_mode") != "none" and target.get("api_key"):
        headers["Authorization"] = f"Bearer {target['api_key']}"
    if target.get("provider") == "openrouter":
        headers["HTTP-Referer"] = settings.FRONTEND_BASE_URL
        headers["X-Title"] = "KisaanBuddy"
    return headers


def build_openai_messages(
    *,
    system_instruction: str,
    prior_messages: List[Any],
    user_message: str,
    opt_image: Optional[Tuple[bytes, str, Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    messages: List[Dict[str, Any]] = []
    if system_instruction:
        messages.append({"role": "system", "content": system_instruction})

    for m in prior_messages:
        role = getattr(m, "role", None)
        content = (getattr(m, "content", None) or "").strip()
        if role not in ("user", "assistant") or not content:
            continue
        messages.append({"role": role, "content": content})

    if opt_image is not None:
        img_bytes, img_mime, _ = opt_image
        b64 = base64.b64encode(img_bytes).decode("ascii")
        messages.append(
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_message},
                    {"type": "image_url", "image_url": {"url": f"data:{img_mime};base64,{b64}"}},
                ],
            }
        )
    else:
        messages.append({"role": "user", "content": user_message})
    return messages


def _classify_http_error(status_code: int, body_text: str, provider: str) -> OpenAICompatError:
    safe_body = redact_secrets(body_text)[:300]
    if status_code in (401, 403):
        return OpenAICompatAuthError(f"{provider} auth error ({status_code}): {safe_body}")
    if status_code == 429:
        return OpenAICompatRateLimitError(f"{provider} rate limit ({status_code}): {safe_body}")
    if status_code == 402:
        return OpenAICompatError(
            f"{provider} quota/credits exhausted ({status_code}): {safe_body}",
            code="billing_exhausted",
            status_code=402,
            retryable=False,
        )
    if status_code in (400, 422):
        return OpenAICompatError(
            f"{provider} rejected request ({status_code}): {safe_body}",
            code="invalid_request",
            status_code=400,
            retryable=False,
        )
    return OpenAICompatError(
        f"{provider} HTTP {status_code}: {safe_body}",
        code="provider_unavailable",
        status_code=503,
        retryable=status_code >= 500 or status_code == 408,
    )


async def _stream_single_target(
    *,
    target: Dict[str, Any],
    messages: List[Dict[str, Any]],
    temperature: float,
    max_tokens: int,
    tools: Optional[List[Dict[str, Any]]],
    timeout_seconds: float,
) -> AsyncIterator[Dict[str, Any]]:
    url = f"{target['base_url'].rstrip('/')}/chat/completions"
    headers = _build_headers(target)

    payload: Dict[str, Any] = {
        "model": target["model"],
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    tool_calls_acc: Dict[int, Dict[str, Any]] = {}
    finish_reason: Optional[str] = None
    usage: Dict[str, int] = {"prompt_tokens": 0, "output_tokens": 0, "thoughts_tokens": 0, "total_tokens": 0}
    yielded_text = False

    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        async with client.stream("POST", url, headers=headers, json=payload) as resp:
            if resp.status_code >= 400:
                raw_err = (await resp.aread()).decode("utf-8", errors="replace")
                raise _classify_http_error(resp.status_code, raw_err, target["provider"])

            content_type = (resp.headers.get("content-type") or "").lower()
            # Handle providers that return non-streaming JSON despite stream=True
            if "application/json" in content_type and "text/event-stream" not in content_type:
                raw_json = (await resp.aread()).decode("utf-8", errors="replace")
                data = json.loads(raw_json)
                choice = (data.get("choices") or [{}])[0]
                msg = choice.get("message") or {}
                txt = msg.get("content") or ""
                if txt:
                    yielded_text = True
                    yield {"type": "text", "text": txt}
                tcs = msg.get("tool_calls") or []
                u = data.get("usage") or {}
                usage = {
                    "prompt_tokens": int(u.get("prompt_tokens") or 0),
                    "output_tokens": int(u.get("completion_tokens") or 0),
                    "thoughts_tokens": 0,
                    "total_tokens": int(u.get("total_tokens") or 0),
                }
                yield {
                    "type": "done",
                    "finish_reason": str(choice.get("finish_reason") or "stop").lower(),
                    "tool_calls": tcs,
                    "usage": usage,
                }
                return

            async for line in resp.aiter_lines():
                stripped = (line or "").strip()
                if not stripped or not stripped.startswith("data:"):
                    continue
                payload_str = stripped[5:].strip()
                if payload_str == "[DONE]":
                    break
                try:
                    chunk = json.loads(payload_str)
                except json.JSONDecodeError:
                    continue

                if isinstance(chunk.get("usage"), dict):
                    u = chunk["usage"]
                    usage = {
                        "prompt_tokens": int(u.get("prompt_tokens") or 0),
                        "output_tokens": int(u.get("completion_tokens") or 0),
                        "thoughts_tokens": 0,
                        "total_tokens": int(u.get("total_tokens") or 0),
                    }

                choices = chunk.get("choices") or []
                if not choices:
                    continue
                choice = choices[0]
                if choice.get("finish_reason"):
                    finish_reason = str(choice["finish_reason"]).lower()

                delta = choice.get("delta") or {}
                content_piece = delta.get("content")
                if isinstance(content_piece, str) and content_piece:
                    yielded_text = True
                    yield {"type": "text", "text": content_piece}

                for tc in delta.get("tool_calls") or []:
                    idx = int(tc.get("index", 0))
                    entry = tool_calls_acc.setdefault(
                        idx,
                        {"id": tc.get("id") or f"call_{idx}", "type": "function", "function": {"name": "", "arguments": ""}},
                    )
                    if tc.get("id"):
                        entry["id"] = tc["id"]
                    fn = tc.get("function") or {}
                    if fn.get("name"):
                        entry["function"]["name"] += fn["name"]
                    if fn.get("arguments"):
                        entry["function"]["arguments"] += fn["arguments"]

    ordered_tcs = [tool_calls_acc[k] for k in sorted(tool_calls_acc.keys())]
    yield {
        "type": "done",
        "finish_reason": finish_reason or ("tool_calls" if ordered_tcs else "stop"),
        "tool_calls": ordered_tcs,
        "usage": usage,
        "yielded_text": yielded_text,
    }


async def stream_openai_compat_with_fallback(
    *,
    messages: List[Dict[str, Any]],
    feature: str,
    preferred_provider: Optional[str] = None,
    preferred_model: Optional[str] = None,
    for_vision: bool = False,
    temperature: float = 0.3,
    max_tokens: int = 900,
    tools: Optional[List[Dict[str, Any]]] = None,
    targets: Optional[List[Dict[str, Any]]] = None,
) -> AsyncIterator[Dict[str, Any]]:
    """Stream events across configured OpenAI-compatible providers with fallback."""
    resolved_targets = targets if targets is not None else get_configured_openai_compat_chain(
        preferred_provider=preferred_provider,
        preferred_model=preferred_model,
        for_vision=for_vision,
        include_gemini=bool(preferred_provider),
    )
    if not resolved_targets:
        raise OpenAICompatError(
            "No configured OpenAI-compatible LLM provider is available.",
            code="provider_not_configured",
            status_code=503,
        )

    timeout_seconds = float(getattr(settings, "OPENAI_COMPAT_TIMEOUT_SECONDS", 35.0) or 35.0)
    max_retries = max(0, int(getattr(settings, "OPENAI_COMPAT_MAX_RETRIES", 1) or 0))
    last_err: Optional[OpenAICompatError] = None

    for target in resolved_targets:
        label = f"{target['provider']}:{target['model']}"
        # If the model rejects tool schemas with 400/422, retry once without tools
        tool_modes: List[Optional[List[Dict[str, Any]]]] = [tools, None] if tools else [None]

        for active_tools in tool_modes:
            dropped_tools = False
            for attempt in range(max_retries + 1):
                t0 = time.perf_counter()
                yielded_any = False
                try:
                    async for evt in _stream_single_target(
                        target=target,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        tools=active_tools,
                        timeout_seconds=timeout_seconds,
                    ):
                        if evt["type"] == "text":
                            yielded_any = True
                            yield {
                                "type": "text",
                                "text": evt["text"],
                                "provider": target["provider"],
                                "model": target["model"],
                            }
                        elif evt["type"] == "done":
                            latency_ms = int((time.perf_counter() - t0) * 1000)
                            u = evt.get("usage") or {}
                            usage_tracker.record(
                                feature=feature,
                                model=label,
                                latency_ms=latency_ms,
                                status="ok",
                                **u,
                            )
                            yield {
                                "type": "done",
                                "provider": target["provider"],
                                "model": target["model"],
                                "finish_reason": evt.get("finish_reason", "stop"),
                                "tool_calls": evt.get("tool_calls", []),
                                "usage": u,
                            }
                            return
                except httpx.TimeoutException as exc:
                    err = OpenAICompatError(
                        f"{label} timed out: {exc}",
                        code="timeout",
                        status_code=504,
                        retryable=True,
                    )
                except httpx.HTTPError as exc:
                    err = OpenAICompatError(
                        f"{label} network error: {exc}",
                        code="network_error",
                        status_code=503,
                        retryable=True,
                    )
                except OpenAICompatError as exc:
                    err = exc

                latency_ms = int((time.perf_counter() - t0) * 1000)
                usage_tracker.record(
                    feature=feature,
                    model=label,
                    latency_ms=latency_ms,
                    status="error",
                    error_code=err.code,
                )
                last_err = err
                if yielded_any:
                    raise err
                if active_tools is not None and err.code == "invalid_request":
                    log.info("Provider %s rejected tool schemas; retrying without tools.", label)
                    dropped_tools = True
                    break
                if err.retryable and attempt < max_retries:
                    await asyncio.sleep(0.4 * (attempt + 1))
                    continue
                log.warning("Provider %s failed (%s); falling back if available.", label, err.code)
                break
            if not dropped_tools:
                break

    raise last_err or OpenAICompatError("All configured OpenAI-compatible providers failed.")
