"""Chatbot + voice-assistant request/response schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


# ----- LEGACY (unchanged) --------------------------------------------------
class ChatQuery(BaseModel):
    text: Optional[str] = Field(None, description="Farmer's query text")
    language: str = Field("en", description="ISO code: en, hi, kn, mr, ta, te, bn...")
    audio_url: Optional[str] = Field(None, description="Optional pre-uploaded audio")


class ChatResponse(BaseModel):
    response_text: str
    response_audio_url: Optional[str] = None
    language: str = "en"


# ----- ASSISTANT -----------------------------------------------------------
# These are UI/API language choices, not a claim that every configured speech
# provider has passed production quality testing for every language. Providers
# report their own health/capability separately.
Language = Literal[
    "auto", "en", "hi", "kn", "bn", "mr", "te", "ta", "gu", "pa", "ml", "hi_en", "bho", "mai", "or"
]
Role = Literal["user", "assistant", "system", "tool"]


class Message(BaseModel):
    id: str
    role: Role
    content: str
    language: Optional[Language] = None
    created_at: datetime
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_name: Optional[str] = None


class LocationHint(BaseModel):
    lat: Optional[float] = None
    lon: Optional[float] = None
    city: Optional[str] = None


class AssistantRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="Omit on first call.")
    message: str = Field(..., min_length=1, max_length=2000)
    language: Language = "auto"
    location: Optional[LocationHint] = None
    stream: bool = True
    want_audio: bool = False
    image_base64: Optional[str] = Field(
        None,
        description="Optional crop/leaf photo as a base64 data-URL. Triggers disease-diagnosis vision mode.",
    )
    provider: Optional[str] = Field(
        None,
        max_length=64,
        description="Optional LLM provider key (e.g. 'gemini', 'groq', 'openrouter', 'nvidia_nim').",
    )
    model: Optional[str] = Field(
        None,
        max_length=160,
        description="Optional model ID for the selected provider.",
    )


class AssistantReply(BaseModel):
    session_id: str
    message_id: str
    content: str
    language: Language
    used_tools: List[str] = []
    provider: str = "google-genai"
    model: Optional[str] = None
    usage: Optional[Dict[str, int]] = None
    cached: bool = False
    finish_reason: Optional[str] = None


class SessionCreateRequest(BaseModel):
    language: Language = "auto"
    location: Optional[LocationHint] = None


class SessionState(BaseModel):
    id: str
    user_id: Optional[int] = None
    language: Language
    location: Optional[LocationHint] = None
    messages: List[Message] = []
    summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ----- STT / TTS -----------------------------------------------------------
class STTResult(BaseModel):
    transcript: str
    language: Language
    confidence: Optional[float] = None
    provider: str


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=3000)
    language: Language = "auto"
    voice: Optional[str] = None
    prefer_browser: bool = False


class TTSBrowserHint(BaseModel):
    browser: bool = True
    language: Language
    voice_suggestion: Optional[str] = None


# ----- Health --------------------------------------------------------------
class AssistantProvider(BaseModel):
    name: str
    role: Literal["llm", "stt", "tts"]
    configured: bool


class AssistantHealth(BaseModel):
    providers: List[AssistantProvider]
    memory_backend: str
    tools_enabled: List[str]
    rate_limit: str
