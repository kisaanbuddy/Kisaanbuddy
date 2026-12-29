import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from services.chat import gemini_service as gemini
from services.chat.prompts import _looks_like_disease_query


def test_partial_503_retries_only_current_generation(monkeypatch):
    async def interrupted():
        yield SimpleNamespace(text="partial")
        raise RuntimeError("upstream unavailable")

    models = SimpleNamespace(generate_content_stream=AsyncMock(return_value=interrupted()))
    monkeypatch.setattr(gemini, "get_gemini_client", lambda: SimpleNamespace(aio=SimpleNamespace(models=models)))
    monkeypatch.setattr(gemini, "make_generate_config", lambda **kwargs: None)
    recovery = AsyncMock(return_value=(SimpleNamespace(text="complete"), "model"))
    monkeypatch.setattr(gemini, "generate_with_retry", recovery)
    history = ["previous question", "tool result", "follow-up"]

    async def collect():
        return [chunk.text async for chunk, _ in gemini.stream_with_retry(
            contents=history, feature="chat", models=["model"]
        )]

    assert asyncio.run(collect()) == ["complete"]
    recovery.assert_awaited_once()
    assert recovery.await_args.kwargs["contents"] == history


def test_symptoms_do_not_match_unrelated_substrings():
    assert _looks_like_disease_query("गेहूं के पत्ते पीले हैं")
    assert _looks_like_disease_query("gehu ke patte peele hain")
    assert not _looks_like_disease_query("tractor selection and crop rotation")


def test_crop_and_age_cannot_establish_a_fertilizer_dose():
    from services.chat.tools import _tool_get_fertilizer_recommendation
    for crop in ("wheat", "unknown"):
        result = asyncio.run(_tool_get_fertilizer_recommendation(crop, "35 days"))
        assert result["error"] == "verified_fertilizer_rate_unavailable"
        assert "recommendation" not in result
