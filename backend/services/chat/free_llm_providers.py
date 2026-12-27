"""Registry and credential resolver for Free LLM API providers in KisaanBuddy.

Provenance:
  Catalog entries and OpenAI-compatible endpoints are sourced from
  `mnfst/awesome-free-llm-apis` (snapshot lastUpdated: 2026-11-15).

Reality-First policy:
  - A provider is marked `configured=True` ONLY when genuine credentials are
    present in backend settings (or `ALLOW_KEYLESS_FREE_LLMS=true` is explicitly
    enabled for anonymous/keyless providers).
  - Never fabricate API keys or claim unverified availability.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from core.config import settings

log = logging.getLogger("krishiai.llm_providers")

CATALOG_SOURCE = "mnfst/awesome-free-llm-apis"
CATALOG_LAST_UPDATED = "2026-11-15"

_PLACEHOLDER_KEYS = {
    "",
    "your-key-here",
    "your_api_key_here",
    "your-account-id",
    "placeholder",
    "changeme",
    "change_me",
    "test",
}


@dataclass(frozen=True)
class FreeLLMModelSpec:
    id: str
    name: str
    context: str
    max_output: str
    modality: str
    rate_limit: str
    supports_vision: bool = False
    supports_chat: bool = True


@dataclass(frozen=True)
class FreeLLMProviderSpec:
    key: str
    name: str
    category: str
    base_url: str
    env_var: str
    signup_url: str
    description: str
    models: Tuple[FreeLLMModelSpec, ...]
    extra_env_vars: Tuple[str, ...] = ()
    requires_api_key: bool = True
    anonymous_auth_mode: str = "required"  # "required" | "none" | "bearer_anonymous"
    native_sdk: bool = False


FREE_LLM_PROVIDERS: Tuple[FreeLLMProviderSpec, ...] = (
    FreeLLMProviderSpec(
        key="gemini",
        name="Google Gemini",
        category="provider_api",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        env_var="GEMINI_API_KEY",
        signup_url="https://aistudio.google.com/app/apikey",
        description="Free tier, no credit card. Native google-genai SDK primary + OpenAI-compatible endpoint.",
        native_sdk=True,
        models=(
            FreeLLMModelSpec("gemini-3.8-flash", "Gemini 3.8 Flash", "1M", "65K", "Text + Image + Audio + Video", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemini-3.6-flash", "Gemini 3.6 Flash", "1M", "65K", "Text + Image + Audio + Video", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite", "1M", "65K", "Text + Image + Audio + Video", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemini-3.1-flash-lite", "Gemini 3.1 Flash-Lite", "1M", "65K", "Text + Image + Audio + Video", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemini-2.5-flash-lite", "Gemini 2.5 Flash-Lite", "1M", "65K", "Text + Image + Audio + Video", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemma-4-31b-it", "Gemma 4 31B", "256K", "32K", "Text + Image", "Check AI Studio", supports_vision=True),
            FreeLLMModelSpec("gemma-4-26b-a4b-it", "Gemma 4 26B A4B", "256K", "32K", "Text + Image", "Check AI Studio", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="groq",
        name="Groq",
        category="inference_provider",
        base_url="https://api.groq.com/openai/v1",
        env_var="GROQ_API_KEY",
        signup_url="https://console.groq.com/keys",
        description="Fast LPU inference with free plan limits (~10 RPM, ~100 RPD, 200K TPD on listed chat models).",
        models=(
            FreeLLMModelSpec("openai/gpt-oss-120b", "GPT OSS 120B", "131K", "65K", "Text (reasoning)", "10 RPM / 100 RPD"),
            FreeLLMModelSpec("openai/gpt-oss-20b", "GPT OSS 20B", "131K", "65K", "Text (reasoning)", "10 RPM / 100 RPD"),
            FreeLLMModelSpec("qwen/qwen3.8-27b", "Qwen 3.8 27B", "131K", "40K", "Text (reasoning)", "10 RPM / 100 RPD"),
        ),
    ),
    FreeLLMProviderSpec(
        key="openrouter",
        name="OpenRouter",
        category="inference_provider",
        base_url="https://openrouter.ai/api/v1",
        env_var="OPENROUTER_API_KEY",
        signup_url="https://openrouter.ai/keys",
        description="Free `:free` models (20 RPM, 50 RPD shared across free pool).",
        models=(
            FreeLLMModelSpec("google/gemma-4-26b-a4b-it:free", "Gemma 4 26B A4B (free)", "262K", "32K", "Text + Image + Video", "20 RPM, 50 RPD", supports_vision=True),
            FreeLLMModelSpec("google/gemma-4-31b-it:free", "Gemma 4 31B (free)", "262K", "32K", "Text + Image + Video", "20 RPM, 50 RPD", supports_vision=True),
            FreeLLMModelSpec("nvidia/nemotron-3.5-lightning:free", "Nemotron 3.5 Lightning (free)", "1M", "—", "Text", "20 RPM, 50 RPD"),
            FreeLLMModelSpec("nvidia/nemotron-3-ultra-550b-a55b:free", "Nemotron 3 Ultra 550B (free)", "1M", "—", "Text", "20 RPM, 50 RPD"),
            FreeLLMModelSpec("nvidia/nemotron-3.5-super-vl:free", "Nemotron 3.5 Super VL (free)", "1M", "—", "Text + Image + Video", "20 RPM, 50 RPD", supports_vision=True),
            FreeLLMModelSpec("nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free", "Nemotron 3 Nano Omni 30B (free)", "256K", "—", "Text + Image + Audio + Video", "20 RPM, 50 RPD", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="nvidia_nim",
        name="NVIDIA NIM",
        category="inference_provider",
        base_url="https://integrate.api.nvidia.com/v1",
        env_var="NVIDIA_API_KEY",
        signup_url="https://build.nvidia.com/explore/discover",
        description="Free with NVIDIA Developer Program membership (100+ hosted models, prototyping/testing).",
        models=(
            FreeLLMModelSpec("nvidia/nemotron-3-ultra-550b-a55b", "Nemotron 3 Ultra 550B", "1M", "—", "Text", "Per-model dynamic"),
        ),
    ),
    FreeLLMProviderSpec(
        key="cohere",
        name="Cohere",
        category="provider_api",
        base_url="https://api.cohere.ai/compatibility/v1",
        env_var="COHERE_API_KEY",
        signup_url="https://dashboard.cohere.com/api-keys",
        description="Free Trial API key, no credit card (1,000 calls/month, 20 RPM, non-commercial use only).",
        models=(
            FreeLLMModelSpec("command-a-plus-05-2026", "Command A+ (218B)", "128K", "64K", "Text + Image", "20 RPM", supports_vision=True),
            FreeLLMModelSpec("command-a-03-2025", "Command A (111B)", "256K", "8K", "Text", "20 RPM"),
            FreeLLMModelSpec("command-r-plus-08-2024", "Command R+", "128K", "4K", "Text", "20 RPM"),
            FreeLLMModelSpec("command-r-08-2024", "Command R", "128K", "4K", "Text", "20 RPM"),
            FreeLLMModelSpec("command-r7b-12-2024", "Command R7B", "128K", "4K", "Text", "20 RPM"),
            FreeLLMModelSpec("command-a-reasoning-08-2025", "Command A Reasoning", "256K", "32K", "Text (reasoning)", "20 RPM"),
            FreeLLMModelSpec("command-a-translate-08-2025", "Command A Translate", "8K", "8K", "Text", "20 RPM"),
            FreeLLMModelSpec("command-a-vision-07-2025", "Command A Vision", "128K", "8K", "Text + Image", "20 RPM", supports_vision=True),
            FreeLLMModelSpec("command-r7b-arabic-02-2025", "Command R7B Arabic", "128K", "~4K", "Text", "20 RPM"),
            FreeLLMModelSpec("c4ai-aya-expanse-32b", "Aya Expanse 32B", "128K", "4K", "Text", "20 RPM"),
            FreeLLMModelSpec("c4ai-aya-vision-32b", "Aya Vision 32B", "16K", "4K", "Text + Image", "20 RPM", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="z_ai",
        name="Z AI (Zhipu AI)",
        category="provider_api",
        base_url="https://open.bigmodel.cn/api/paas/v4",
        env_var="ZAI_API_KEY",
        signup_url="https://open.bigmodel.cn/usercenter/apikeys",
        description="Permanent free flash models, no credit card required (1 concurrent request).",
        models=(
            FreeLLMModelSpec("glm-4.7-flash", "GLM-4.7-Flash", "200K", "128K", "Text (reasoning)", "1 concurrent"),
            FreeLLMModelSpec("glm-4.5-flash", "GLM-4.5-Flash", "128K", "96K", "Text (reasoning)", "1 concurrent"),
            FreeLLMModelSpec("glm-4.6v-flash", "GLM-4.6V-Flash", "128K", "32K", "Multimodal", "1 concurrent", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="cloudflare",
        name="Cloudflare Workers AI",
        category="inference_provider",
        base_url="https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
        env_var="CF_API_TOKEN",
        extra_env_vars=("CF_ACCOUNT_ID",),
        signup_url="https://dash.cloudflare.com/profile/api-tokens",
        description="10,000 Neurons/day free across Workers AI models, no credit card required.",
        models=(
            FreeLLMModelSpec("@cf/meta/llama-3.3-70b-instruct-fp8-fast", "Llama 3.3 70B Fast", "24K", "—", "Text", "10K neurons/day"),
            FreeLLMModelSpec("@cf/meta/llama-4-scout-17b-16e-instruct", "Llama 4 Scout 17B", "131K", "—", "Multimodal", "10K neurons/day", supports_vision=True),
            FreeLLMModelSpec("@cf/openai/gpt-oss-120b", "GPT OSS 120B", "128K", "—", "Text", "10K neurons/day"),
            FreeLLMModelSpec("@cf/google/gemma-4-26b-a4b-it", "Gemma 4 26B A4B", "256K", "—", "Text + Vision", "10K neurons/day", supports_vision=True),
            FreeLLMModelSpec("@cf/zai-org/glm-4.7-flash", "GLM 4.7 Flash", "131K", "—", "Text", "10K neurons/day"),
            FreeLLMModelSpec("@cf/mistralai/mistral-small-3.1-24b-instruct", "Mistral Small 3.1 24B", "128K", "—", "Text + Vision", "10K neurons/day", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="ovhcloud",
        name="OVHcloud AI Endpoints",
        category="inference_provider",
        base_url="https://oai.endpoints.kepler.ai.cloud.ovh.net/v1",
        env_var="OVH_API_KEY",
        signup_url="https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/",
        description="EU-hosted open-weight models; free anonymous tier (2 RPM/IP/model, no key) or key-authenticated.",
        requires_api_key=False,
        anonymous_auth_mode="none",
        models=(
            FreeLLMModelSpec("Qwen3.5-397B-A17B", "Qwen3.5-397B-A17B", "262K", "—", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
            FreeLLMModelSpec("gpt-oss-120b", "gpt-oss-120b", "131K", "—", "Text", "2 RPM (anonymous)"),
            FreeLLMModelSpec("gpt-oss-20b", "gpt-oss-20b", "131K", "—", "Text", "2 RPM (anonymous)"),
            FreeLLMModelSpec("Meta-Llama-3_3-70B-Instruct", "Meta-Llama-3.3-70B", "131K", "—", "Text", "2 RPM (anonymous)"),
            FreeLLMModelSpec("Qwen3.8-27B", "Qwen3.8-27B", "262K", "—", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
            FreeLLMModelSpec("Qwen3.6-27B", "Qwen3.6-27B", "262K", "~32K", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
            FreeLLMModelSpec("Qwen3.5-9B", "Qwen3.5-9B", "262K", "~8K", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
            FreeLLMModelSpec("Qwen2.5-VL-72B-Instruct", "Qwen2.5-VL-72B", "32K", "~8K", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
            FreeLLMModelSpec("Mistral-Small-3.2-24B-Instruct-2506", "Mistral Small 3.2 24B", "128K", "~4K", "Text + Vision", "2 RPM (anonymous)", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="kilo_code",
        name="Kilo Code",
        category="inference_provider",
        base_url="https://api.kilo.ai/api/gateway",
        env_var="KILO_API_KEY",
        signup_url="https://app.kilo.ai/profile",
        description="Free `:free` gateway models (200 req/hr/IP; works anonymously or with KILO_API_KEY).",
        requires_api_key=False,
        anonymous_auth_mode="bearer_anonymous",
        models=(
            FreeLLMModelSpec("kilo-auto/free", "Kilo Auto Free", "256K", "—", "Text", "200 req/hr"),
            FreeLLMModelSpec("openrouter/free", "OpenRouter Free Router", "Varies", "—", "Text", "200 req/hr"),
            FreeLLMModelSpec("nvidia/nemotron-3-ultra-550b-a55b:free", "Nemotron 3 Ultra 550B (free)", "1M", "—", "Text", "200 req/hr"),
            FreeLLMModelSpec("nvidia/nemotron-3.5-lightning:free", "Nemotron 3.5 Lightning (free)", "1M", "—", "Text", "200 req/hr"),
            FreeLLMModelSpec("nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free", "Nemotron 3 Nano Omni 30B (free)", "256K", "—", "Multimodal", "200 req/hr", supports_vision=True),
            FreeLLMModelSpec("nvidia/nemotron-3.5-super-vl:free", "Nemotron 3.5 Super VL (free)", "1M", "—", "Multimodal", "200 req/hr", supports_vision=True),
            FreeLLMModelSpec("stealth/glyph-cluster", "Stealth Glyph Cluster", "256K", "—", "Text (code)", "200 req/hr"),
        ),
    ),
    FreeLLMProviderSpec(
        key="llm7",
        name="LLM7.io",
        category="inference_provider",
        base_url="https://api.llm7.io/v1",
        env_var="LLM7_API_KEY",
        signup_url="https://token.llm7.io",
        description="UK gateway with anonymous `gpt-oss:20b` access (limits undocumented, subject to change).",
        requires_api_key=False,
        anonymous_auth_mode="none",
        models=(
            FreeLLMModelSpec("gpt-oss:20b", "gpt-oss:20b", "128K", "—", "Text", "Not published"),
        ),
    ),
    FreeLLMProviderSpec(
        key="axforge",
        name="AxForge",
        category="inference_provider",
        base_url="https://api.axforge.ai/v1",
        env_var="AXFORGE_API_KEY",
        signup_url="https://console.axforge.ai/",
        description="3M tokens / 30 days free across EU-hosted open models (card check required, nothing charged).",
        models=(
            FreeLLMModelSpec("qwen3.8-27b", "qwen3.8-27b", "262K", "64K", "Text + Vision", "3M tokens/30d", supports_vision=True),
            FreeLLMModelSpec("qwen3.8-flash-next", "qwen3.8-flash-next", "500K", "64K", "Text + Vision", "3M tokens/30d", supports_vision=True),
            FreeLLMModelSpec("glm-5.3-flash", "glm-5.3-flash", "500K", "64K", "Text + Vision", "3M tokens/30d", supports_vision=True),
            FreeLLMModelSpec("mimo-v2.6-flash", "mimo-v2.6-flash", "262K", "64K", "Text + Vision", "3M tokens/30d", supports_vision=True),
        ),
    ),
    FreeLLMProviderSpec(
        key="clod",
        name="CLōD",
        category="inference_provider",
        base_url="https://api.clod.io/v1",
        env_var="CLOD_API_KEY",
        signup_url="https://app.clod.io",
        description="Permanent free tier, no card: 50 RPD and 200K TPD shared across free text models.",
        models=(
            FreeLLMModelSpec("clod/gemma-4-31b-it", "clod/gemma-4-31b-it", "256K", "2K", "Text + Image", "50 RPD, 200K TPD", supports_vision=True),
            FreeLLMModelSpec("clod/qwen3p5-9b", "clod/qwen3p5-9b", "262K", "2K", "Text + Image", "50 RPD, 200K TPD", supports_vision=True),
            FreeLLMModelSpec("clod/trinity-mini", "clod/trinity-mini", "128K", "2K", "Text (reasoning)", "50 RPD, 200K TPD"),
        ),
    ),
    FreeLLMProviderSpec(
        key="gonka_broker",
        name="Gonka Broker",
        category="inference_provider",
        base_url="https://proxy.gonkabroker.com/v1",
        env_var="GONKA_API_KEY",
        signup_url="https://app.gonkabroker.com/signup",
        description="~1M tokens/month free (phone verification required, no card).",
        models=(
            FreeLLMModelSpec("MiniMaxAI/MiniMax-M2.7", "MiniMax-M2.7", "204K", "16K", "Text (reasoning)", "~1M tokens/mo"),
            FreeLLMModelSpec("deepseek-ai/DeepSeek-V4-Flash-0731", "DeepSeek-V4-Flash", "256K", "16K", "Text (reasoning)", "~1M tokens/mo"),
            FreeLLMModelSpec("zai-org/GLM-5.3-Flash", "GLM-5.3-Flash", "200K", "16K", "Text (reasoning)", "~1M tokens/mo"),
            FreeLLMModelSpec("BAAI/bge-m3", "BAAI/bge-m3", "8K", "—", "Embeddings", "~6M tokens/mo", supports_chat=False),
        ),
    ),
    FreeLLMProviderSpec(
        key="inpherio",
        name="Inpherio",
        category="inference_provider",
        base_url="https://inpherio.co.uk/v1",
        env_var="INPHERIO_API_KEY",
        signup_url="https://inpherio.co.uk/register",
        description="Free tier (25 calls/day, 20K TPD, 2FA required, no card; runs on independent hosts).",
        models=(
            FreeLLMModelSpec("gemma4:e4b", "gemma4:e4b", "16K", "4K", "Text + Vision", "25 RPD, 20K TPD", supports_vision=True),
            FreeLLMModelSpec("qwen3.5:2b", "qwen3.5:2b", "16K", "4K", "Text", "25 RPD, 20K TPD"),
            FreeLLMModelSpec("qwen3.5:0.8b", "qwen3.5:0.8b", "16K", "4K", "Text", "25 RPD, 20K TPD"),
            FreeLLMModelSpec("granite3.3:2b", "granite3.3:2b", "16K", "4K", "Text", "25 RPD, 20K TPD"),
        ),
    ),
    FreeLLMProviderSpec(
        key="modelscope",
        name="ModelScope",
        category="inference_provider",
        base_url="https://api-inference.modelscope.cn/v1",
        env_var="MODELSCOPE_API_KEY",
        signup_url="https://modelscope.cn/my/myaccesstoken",
        description="Free API-Inference (2,000 RPD total, <=500/model; requires Alibaba Cloud real-name verification).",
        models=(
            FreeLLMModelSpec("Qwen/Qwen3.5-35B-A3B", "Qwen3.5-35B-A3B", "256K", "—", "Text", "2,000 RPD total"),
            FreeLLMModelSpec("Qwen/Qwen3.5-27B", "Qwen3.5-27B", "256K", "—", "Text", "2,000 RPD total"),
        ),
    ),
    FreeLLMProviderSpec(
        key="runcrate",
        name="Runcrate",
        category="inference_provider",
        base_url="https://api.runcrate.ai/v1",
        env_var="RUNCRATE_API_KEY",
        signup_url="https://www.runcrate.ai/dashboard/api-keys",
        description="Weekly free allowance for GitHub sign-ins (>=30 days old account, no card).",
        models=(
            FreeLLMModelSpec("deepseek-ai/DeepSeek-V4.1-Flash", "DeepSeek-V4.1-Flash", "1M", "1M", "Text + Image", "Weekly allowance", supports_vision=True),
            FreeLLMModelSpec("zai-org/GLM-5.3-Flash", "GLM-5.3-Flash", "1M", "1M", "Text + Image", "Weekly allowance", supports_vision=True),
            FreeLLMModelSpec("zai-org/GLM-5.3", "GLM-5.3", "1M", "1M", "Text (reasoning)", "Weekly allowance"),
            FreeLLMModelSpec("Qwen/Qwen3.8-Flash", "Qwen3.8-Flash", "1M", "1M", "Text (reasoning)", "Weekly allowance"),
            FreeLLMModelSpec("openai/gpt-oss-120b", "gpt-oss-120b", "131K", "~118K", "Text (reasoning)", "Weekly allowance"),
        ),
    ),
    FreeLLMProviderSpec(
        key="siliconflow",
        name="SiliconFlow",
        category="inference_provider",
        base_url="https://api.siliconflow.cn/v1",
        env_var="SILICONFLOW_API_KEY",
        signup_url="https://cloud.siliconflow.cn/account/ak",
        description="Permanent free models (identity verification required, no credit card).",
        models=(
            FreeLLMModelSpec("tencent/Hunyuan-MT-7B", "Hunyuan-MT-7B", "—", "—", "Text", "Free tier"),
        ),
    ),
    FreeLLMProviderSpec(
        key="vaaya",
        name="Vaaya",
        category="inference_provider",
        base_url="https://vaaya.ai/api/llm/v1",
        env_var="VAAYA_API_KEY",
        signup_url="https://vaaya.ai/free-llm-api/key",
        description="30 RPM, 200K TPD free tier (GitHub account >=90 days old, no credit card).",
        models=(
            FreeLLMModelSpec("openai/gpt-oss-120b:free", "gpt-oss-120b:free", "131K", "8K", "Text (reasoning)", "30 RPM, 200K TPD"),
            FreeLLMModelSpec("deepseek/deepseek-v4-flash:free", "deepseek-v4-flash:free", "1M", "8K", "Text (reasoning)", "30 RPM, 200K TPD"),
            FreeLLMModelSpec("google/gemma-4-26b-a4b-it:free", "gemma-4-26b-a4b-it:free", "262K", "8K", "Text + Image", "30 RPM, 200K TPD", supports_vision=True),
            FreeLLMModelSpec("openai/gpt-oss-20b:free", "gpt-oss-20b:free", "131K", "8K", "Text (reasoning)", "30 RPM, 200K TPD"),
            FreeLLMModelSpec("qwen/qwen3-embedding-8b:free", "qwen3-embedding-8b:free", "8K", "—", "Embeddings", "30 RPM, 1M TPD", supports_chat=False),
        ),
    ),
    FreeLLMProviderSpec(
        key="aion_labs",
        name="Aion Labs",
        category="provider_api",
        base_url="https://api.aionlabs.ai/v1",
        env_var="AION_API_KEY",
        signup_url="https://www.aionlabs.ai/app/api-keys/",
        description="Permanent free tier (15 RPM, 20K TPD; payment card verification required, never charged).",
        models=(
            FreeLLMModelSpec("aion-labs/aion-2.0", "aion-labs/aion-2.0", "128K", "32K", "Text (reasoning)", "15 RPM, 20K TPD"),
            FreeLLMModelSpec("aion-labs/aion-rp-llama-3.1-8b", "aion-labs/aion-rp-llama-3.1-8b", "32K", "32K", "Text", "15 RPM, 20K TPD"),
            FreeLLMModelSpec("aion-labs/aion-3.0", "aion-labs/aion-3.0", "128K", "32K", "Text (reasoning)", "15 RPM, 20K TPD"),
            FreeLLMModelSpec("aion-labs/aion-3.0-mini", "aion-labs/aion-3.0-mini", "128K", "32K", "Text (reasoning)", "15 RPM, 20K TPD"),
        ),
    ),
)

PROVIDER_BY_KEY: Dict[str, FreeLLMProviderSpec] = {p.key: p for p in FREE_LLM_PROVIDERS}

_ALIASES = {
    "google": "gemini",
    "google-gemini": "gemini",
    "google_gemini": "gemini",
    "google-genai": "gemini",
    "nvidia": "nvidia_nim",
    "nvidia-nim": "nvidia_nim",
    "z.ai": "z_ai",
    "zai": "z_ai",
    "z-ai": "z_ai",
    "zhipu": "z_ai",
    "kilo": "kilo_code",
    "kilo-code": "kilo_code",
    "ovh": "ovhcloud",
    "ovhcloud-ai": "ovhcloud",
    "cf": "cloudflare",
    "cloudflare-workers-ai": "cloudflare",
    "workers-ai": "cloudflare",
    "gonka": "gonka_broker",
    "gonka-broker": "gonka_broker",
    "llm7.io": "llm7",
    "aion": "aion_labs",
    "aion-labs": "aion_labs",
}


def normalize_provider_key(raw: Optional[str]) -> str:
    slug = (raw or "").strip().lower().replace(" ", "_")
    return _ALIASES.get(slug, slug)


def _is_real_secret(value: Optional[str]) -> bool:
    cleaned = (value or "").strip()
    if not cleaned:
        return False
    return cleaned.lower() not in _PLACEHOLDER_KEYS


def _parse_model_overrides() -> Dict[str, str]:
    raw = (getattr(settings, "FREE_LLM_DEFAULT_MODELS", None) or "").strip()
    if not raw:
        return {}
    if raw.startswith("{"):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return {normalize_provider_key(str(k)): str(v).strip() for k, v in parsed.items() if str(v).strip()}
        except Exception:
            log.warning("Invalid JSON in FREE_LLM_DEFAULT_MODELS; ignoring.")
            return {}
    out: Dict[str, str] = {}
    for pair in raw.split(","):
        if "=" in pair:
            k, v = pair.split("=", 1)
            if k.strip() and v.strip():
                out[normalize_provider_key(k)] = v.strip()
    return out


def resolve_provider_credentials(spec: FreeLLMProviderSpec) -> Tuple[bool, Optional[str], str, str]:
    """Return `(is_configured, api_key, resolved_base_url, auth_mode)` for a provider."""
    raw_key = getattr(settings, spec.env_var, None)
    has_key = _is_real_secret(raw_key)
    api_key = raw_key.strip() if has_key and isinstance(raw_key, str) else None

    if spec.key == "gemini":
        # Match gemini_service.is_gemini_configured() length guard for real Gemini keys
        configured = bool(api_key and len(api_key) >= 20)
        return configured, api_key if configured else None, spec.base_url, "required"

    if spec.key == "cloudflare":
        account_id = (getattr(settings, "CF_ACCOUNT_ID", None) or "").strip()
        if not has_key or not _is_real_secret(account_id):
            return False, None, spec.base_url, "required"
        return True, api_key, spec.base_url.format(account_id=account_id), "required"

    if has_key:
        return True, api_key, spec.base_url, "bearer"

    if not spec.requires_api_key and bool(getattr(settings, "ALLOW_KEYLESS_FREE_LLMS", False)):
        if spec.anonymous_auth_mode == "bearer_anonymous":
            return True, "anonymous", spec.base_url, "bearer"
        return True, None, spec.base_url, "none"

    return False, None, spec.base_url, spec.anonymous_auth_mode


def _resolve_custom_openai_provider() -> Optional[Tuple[str, Optional[str], str, str, str]]:
    """Support existing generic OPENAI_API_KEY + OPENAI_BASE_URL configuration."""
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    base_url = (getattr(settings, "OPENAI_BASE_URL", None) or "").strip()
    if not _is_real_secret(api_key) or not base_url:
        return None
    model = (getattr(settings, "OPENAI_CHAT_MODEL", None) or "gpt-4o-mini").strip()
    return ("openai", api_key.strip(), base_url.rstrip("/"), "bearer", model)


def pick_default_model(spec: FreeLLMProviderSpec, *, for_vision: bool = False) -> Optional[str]:
    overrides = _parse_model_overrides()
    if spec.key in overrides and not for_vision:
        return overrides[spec.key]
    chat_models = [m for m in spec.models if m.supports_chat]
    if for_vision:
        vision_models = [m for m in chat_models if m.supports_vision]
        if vision_models:
            return vision_models[0].id
        return None
    return chat_models[0].id if chat_models else None


def get_configured_openai_compat_chain(
    *,
    preferred_provider: Optional[str] = None,
    preferred_model: Optional[str] = None,
    for_vision: bool = False,
    include_gemini: bool = False,
) -> List[Dict[str, Any]]:
    """Return ordered list of configured OpenAI-compatible provider targets."""
    order_raw = getattr(settings, "LLM_PROVIDER_ORDER", "") or ""
    ordered_keys = [normalize_provider_key(x) for x in order_raw.split(",") if x.strip()]
    for p in FREE_LLM_PROVIDERS:
        if p.key not in ordered_keys:
            ordered_keys.append(p.key)
    if "openai" not in ordered_keys:
        ordered_keys.append("openai")

    if preferred_provider:
        norm_pref = normalize_provider_key(preferred_provider)
        ordered_keys = [norm_pref]

    targets: List[Dict[str, Any]] = []
    for key in ordered_keys:
        if key == "openai":
            custom = _resolve_custom_openai_provider()
            if custom:
                p_key, api_key, base_url, auth_mode, default_model = custom
                targets.append(
                    {
                        "provider": p_key,
                        "name": "Custom OpenAI-Compatible",
                        "model": (preferred_model or default_model).strip(),
                        "api_key": api_key,
                        "base_url": base_url,
                        "auth_mode": auth_mode,
                    }
                )
            continue

        spec = PROVIDER_BY_KEY.get(key)
        if not spec:
            continue
        if spec.key == "gemini" and not include_gemini:
            # Native Gemini is handled directly by gemini_service.py.
            continue

        configured, api_key, base_url, auth_mode = resolve_provider_credentials(spec)
        if not configured:
            continue

        model_id = (preferred_model or "").strip()
        if model_id:
            model_ids = [model_id]
        else:
            default_id = pick_default_model(spec, for_vision=for_vision)
            chat_models = [
                m.id for m in spec.models
                if m.supports_chat and (not for_vision or m.supports_vision)
            ]
            model_ids = []
            for mid in ([default_id] if default_id else []) + chat_models:
                if mid and mid not in model_ids:
                    model_ids.append(mid)
            if not model_ids:
                continue

        for mid in model_ids:
            targets.append(
                {
                    "provider": spec.key,
                    "name": spec.name,
                    "model": mid,
                    "api_key": api_key,
                    "base_url": base_url.rstrip("/"),
                    "auth_mode": auth_mode,
                }
            )
    return targets


def any_openai_compat_configured(*, for_vision: bool = False) -> bool:
    return bool(get_configured_openai_compat_chain(for_vision=for_vision))


def list_configured_secret_values() -> List[str]:
    """Collect configured non-empty API keys for log/error redaction."""
    secrets_list: List[str] = []
    env_names = {p.env_var for p in FREE_LLM_PROVIDERS} | {"OPENAI_API_KEY"}
    for attr in env_names:
        val = getattr(settings, attr, None)
        if isinstance(val, str) and _is_real_secret(val) and len(val.strip()) >= 8:
            secrets_list.append(val.strip())
    return secrets_list


def list_provider_catalog() -> Dict[str, Any]:
    """Return Reality-First provider catalog with truthful configuration state (no secrets)."""
    providers_out: List[Dict[str, Any]] = []
    configured_count = 0
    total_models = 0

    for spec in FREE_LLM_PROVIDERS:
        configured, _, resolved_base, _ = resolve_provider_credentials(spec)
        if configured:
            configured_count += 1
        models_out = [
            {
                "id": m.id,
                "name": m.name,
                "context": m.context,
                "max_output": m.max_output,
                "modality": m.modality,
                "rate_limit": m.rate_limit,
                "supports_vision": m.supports_vision,
                "supports_chat": m.supports_chat,
            }
            for m in spec.models
        ]
        total_models += len(models_out)
        providers_out.append(
            {
                "key": spec.key,
                "name": spec.name,
                "category": spec.category,
                "base_url": spec.base_url if spec.key != "cloudflare" or not configured else resolved_base,
                "env_var": spec.env_var,
                "extra_env_vars": list(spec.extra_env_vars),
                "requires_api_key": spec.requires_api_key,
                "keyless_available": not spec.requires_api_key,
                "configured": configured,
                "signup_url": spec.signup_url,
                "description": spec.description,
                "models": models_out,
            }
        )

    custom = _resolve_custom_openai_provider()
    if custom:
        configured_count += 1
        providers_out.append(
            {
                "key": "openai",
                "name": "Custom OpenAI-Compatible",
                "category": "custom",
                "base_url": custom[2],
                "env_var": "OPENAI_API_KEY",
                "extra_env_vars": ["OPENAI_BASE_URL", "OPENAI_CHAT_MODEL"],
                "requires_api_key": True,
                "keyless_available": False,
                "configured": True,
                "signup_url": None,
                "description": "Custom OpenAI-compatible endpoint configured via OPENAI_BASE_URL.",
                "models": [
                    {
                        "id": custom[4],
                        "name": custom[4],
                        "context": "Configured",
                        "max_output": "Configured",
                        "modality": "Text",
                        "rate_limit": "Configured",
                        "supports_vision": False,
                        "supports_chat": True,
                    }
                ],
            }
        )

    return {
        "source": CATALOG_SOURCE,
        "last_updated": CATALOG_LAST_UPDATED,
        "allow_keyless_free_llms": bool(getattr(settings, "ALLOW_KEYLESS_FREE_LLMS", False)),
        "total_providers": len(FREE_LLM_PROVIDERS),
        "total_models": total_models,
        "configured_providers": configured_count,
        "providers": providers_out,
    }
