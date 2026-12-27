"""Tests for the 19-provider Free LLM API registry and OpenAI-compatible routing."""
from __future__ import annotations

import json
import os
import sys
from unittest.mock import AsyncMock, patch

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-testing-only")
os.environ.setdefault("DEBUG", "1")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi.testclient import TestClient

from core.config import settings
from main import app
from services.chat import free_llm_providers, gemini_service, openai_compat_service

client = TestClient(app)


def test_catalog_contains_all_19_providers_and_truthful_status():
    res = client.get("/api/chat/providers")
    assert res.status_code == 200
    data = res.json()
    assert data["source"] == "mnfst/awesome-free-llm-apis"
    assert data["total_providers"] == 19
    keys = {p["key"] for p in data["providers"]}
    expected = {
        "gemini",
        "groq",
        "openrouter",
        "nvidia_nim",
        "cohere",
        "z_ai",
        "cloudflare",
        "ovhcloud",
        "kilo_code",
        "llm7",
        "axforge",
        "clod",
        "gonka_broker",
        "inpherio",
        "modelscope",
        "runcrate",
        "siliconflow",
        "vaaya",
        "aion_labs",
    }
    assert expected.issubset(keys)
    # Without ALLOW_KEYLESS_FREE_LLMS or keys, keyless providers are NOT claimed configured
    by_key = {p["key"]: p for p in data["providers"]}
    with patch.object(settings, "ALLOW_KEYLESS_FREE_LLMS", False), \
         patch.object(settings, "KILO_API_KEY", None), \
         patch.object(settings, "OVH_API_KEY", None), \
         patch.object(settings, "LLM7_API_KEY", None):
        fresh = free_llm_providers.list_provider_catalog()
        fresh_by_key = {p["key"]: p for p in fresh["providers"]}
        assert fresh_by_key["kilo_code"]["configured"] is False
        assert fresh_by_key["ovhcloud"]["configured"] is False
        assert fresh_by_key["llm7"]["configured"] is False
        assert fresh_by_key["kilo_code"]["keyless_available"] is True
        assert by_key["ovhcloud"]["base_url"] == "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1"


def test_cloudflare_requires_both_token_and_account_id_and_keyless_opt_in():
    with patch.object(settings, "CF_API_TOKEN", "cf-token-1234567890"), \
         patch.object(settings, "CF_ACCOUNT_ID", None):
        chain = free_llm_providers.get_configured_openai_compat_chain(preferred_provider="cloudflare")
        assert chain == []

    with patch.object(settings, "CF_API_TOKEN", "cf-token-1234567890"), \
         patch.object(settings, "CF_ACCOUNT_ID", "acct-abc123"):
        chain = free_llm_providers.get_configured_openai_compat_chain(preferred_provider="cloudflare")
        assert len(chain) == 6
        assert chain[0]["base_url"] == "https://api.cloudflare.com/client/v4/accounts/acct-abc123/ai/v1"

    # Keyless opt-in activates OVHcloud (auth_mode='none') and Kilo Code (auth_mode='bearer')
    with patch.object(settings, "ALLOW_KEYLESS_FREE_LLMS", True), \
         patch.object(settings, "OVH_API_KEY", None), \
         patch.object(settings, "KILO_API_KEY", None):
        ovh = free_llm_providers.get_configured_openai_compat_chain(preferred_provider="ovhcloud")
        kilo = free_llm_providers.get_configured_openai_compat_chain(preferred_provider="kilo_code")
        assert len(ovh) == 9 and ovh[0]["auth_mode"] == "none"
        assert "Authorization" not in openai_compat_service._build_headers(ovh[0])
        assert len(kilo) == 7 and kilo[0]["auth_mode"] == "bearer"
        assert openai_compat_service._build_headers(kilo[0])["Authorization"] == "Bearer anonymous"


def test_secret_redaction_covers_free_provider_keys():
    with patch.object(settings, "GROQ_API_KEY", "gsk_supersecretgroqkey12345"), \
         patch.object(settings, "NVIDIA_API_KEY", "nvapi-supersecretnvidiakey12345"):
        masked = gemini_service.redact_secrets(
            "Failed calling provider with gsk_supersecretgroqkey12345 and nvapi-supersecretnvidiakey12345"
        )
        assert "gsk_supersecret" not in masked
        assert "nvapi-supersecret" not in masked
        assert "***REDACTED***" in masked


def test_chat_routing_with_explicit_provider_and_tool_calling():
    async def fake_compat_stream(**kwargs):
        msgs = kwargs["messages"]
        if not any(m.get("role") == "tool" for m in msgs):
            yield {
                "type": "done",
                "provider": "groq",
                "model": "openai/gpt-oss-120b",
                "finish_reason": "tool_calls",
                "tool_calls": [
                    {
                        "id": "call_weather_1",
                        "type": "function",
                        "function": {"name": "get_weather", "arguments": json.dumps({"city": "Karnal"})},
                    }
                ],
                "usage": {"prompt_tokens": 50, "output_tokens": 20, "thoughts_tokens": 0, "total_tokens": 70},
            }
        else:
            yield {"type": "text", "text": "Karnal weather is clear (26C).", "provider": "groq", "model": "openai/gpt-oss-120b"}
            yield {
                "type": "done",
                "provider": "groq",
                "model": "openai/gpt-oss-120b",
                "finish_reason": "stop",
                "tool_calls": [],
                "usage": {"prompt_tokens": 80, "output_tokens": 15, "thoughts_tokens": 0, "total_tokens": 95},
            }

    with patch.object(settings, "GROQ_API_KEY", "gsk_testkey1234567890"), \
         patch("services.chat.chat_service.stream_openai_compat_with_fallback", side_effect=fake_compat_stream), \
         patch("services.chat.chat_service.run_tool", new=AsyncMock(return_value={"location": "Karnal", "temperature_c": 26})):
        res = client.post(
            "/api/chat/message",
            json={
                "message": "Karnal weather today for spraying?",
                "language": "en",
                "provider": "groq",
                "stream": False,
            },
        )
    assert res.status_code == 200
    body = res.json()
    assert body["provider"] == "groq:openai/gpt-oss-120b"
    assert body["model"] == "openai/gpt-oss-120b"
    assert "get_weather" in body["used_tools"]
    assert "26C" in body["content"]


def test_gemini_quota_error_falls_back_to_configured_free_provider():
    async def fake_gemini_quota_fail(**kwargs):
        raise gemini_service.GeminiQuotaError("429 quota exceeded")
        yield  # pragma: no cover

    async def fake_openrouter_stream(**kwargs):
        yield {"type": "text", "text": "Drip irrigation improves water efficiency.", "provider": "openrouter", "model": "google/gemma-4-26b-a4b-it:free"}
        yield {
            "type": "done",
            "provider": "openrouter",
            "model": "google/gemma-4-26b-a4b-it:free",
            "finish_reason": "stop",
            "tool_calls": [],
            "usage": {"prompt_tokens": 40, "output_tokens": 12, "thoughts_tokens": 0, "total_tokens": 52},
        }

    with patch.object(settings, "OPENROUTER_API_KEY", "sk-or-test-key-1234567890"), \
         patch("services.chat.chat_service.is_gemini_configured", return_value=True), \
         patch("services.chat.chat_service.stream_with_retry", side_effect=fake_gemini_quota_fail), \
         patch("services.chat.chat_service.stream_openai_compat_with_fallback", side_effect=fake_openrouter_stream):
        res = client.post(
            "/api/chat/message",
            json={"message": "What are drip irrigation benefits for wheat?", "language": "en", "stream": False},
        )
    assert res.status_code == 200
    body = res.json()
    assert body["provider"] == "openrouter:google/gemma-4-26b-a4b-it:free"
    assert "Drip irrigation" in body["content"]


def test_unconfigured_or_unknown_provider_returns_honest_error():
    r_unknown = client.post(
        "/api/chat/message",
        json={"message": "Hello", "provider": "nonexistent_provider", "stream": False},
    )
    assert r_unknown.status_code == 400

    with patch.object(settings, "NVIDIA_API_KEY", None):
        r_unconf = client.post(
            "/api/chat/message",
            json={"message": "Hello", "provider": "nvidia_nim", "stream": False},
        )
        assert r_unconf.status_code == 503
        assert "NVIDIA_API_KEY" in r_unconf.json()["detail"]


def test_per_provider_multi_model_expansion_for_fallback():
    with patch.object(settings, "ALLOW_KEYLESS_FREE_LLMS", True), \
         patch.object(settings, "OVH_API_KEY", None):
        ovh_chain = free_llm_providers.get_configured_openai_compat_chain(preferred_provider="ovhcloud")
        assert len(ovh_chain) >= 5
        assert ovh_chain[0]["model"] == "Qwen3.5-397B-A17B"
        assert "gpt-oss-120b" in [t["model"] for t in ovh_chain]

