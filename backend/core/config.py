"""Application settings — loaded from .env via pydantic-settings."""
import os
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# Support both the backend deployment configuration and the project-root local
# configuration used by the website's development tooling. Backend values take
# precedence when both files define the same setting.
_BACKEND_ENV_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
_ROOT_ENV_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")


class Settings(BaseSettings):
    # --- App & Environment ---
    PROJECT_NAME: str = "KrishiAI API"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    ENABLE_DEV_FOUNDER_SEEDING: bool = False

    # --- Authentication & Session Security ---
    # Production must provide this explicitly; development may generate one at boot.
    JWT_SECRET: str = "dev-fallback-secret-for-local-testing-only-change-in-prod"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # --- Weather providers (primary + fallbacks) ---
    ENABLE_DEMO_WEATHER: bool = False
    OPENWEATHERMAP_API_KEY: Optional[str] = None
    WEATHERAPI_API_KEY: Optional[str] = None
    TOMORROWIO_API_KEY: Optional[str] = None
    ACCUWEATHER_API_KEY: Optional[str] = None
    DATA_GOV_API_KEY: Optional[str] = None
    # Legacy alias some old code referenced — kept for back-compat.
    WEATHER_API_KEY: Optional[str] = None

    # --- Chatbot / Voice assistant ---
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_VISION_MODEL: str = "gemini-2.5-flash"
    GEMINI_FALLBACK_MODELS: str = "gemini-2.5-flash,gemini-2.5-flash-lite"
    GEMINI_TIMEOUT_SECONDS: float = 30.0
    GEMINI_MAX_RETRIES: int = 2
    GEMINI_MAX_OUTPUT_TOKENS: int = 900
    GEMINI_VISION_MAX_OUTPUT_TOKENS: int = 1500
    GEMINI_MAX_HISTORY_TURNS: int = 8
    GEMINI_CACHE_TTL_SECONDS: int = 3600
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None  # e.g. https://openrouter.ai/api/v1
    OPENAI_CHAT_MODEL: str = "gpt-4o-mini"
    # IndicTrans2 dedicated inference engine
    INDICTRANS2_SERVICE_URL: str = "http://127.0.0.1:8001"
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None  # path to GCP service-account JSON
    # Per-IP rate limit for /api/chat/* endpoints. Separate from weather limit.
    CHAT_RATE_LIMIT_PER_MINUTE: int = 30
    CHAT_VISION_RATE_LIMIT_PER_MINUTE: int = 12

    # --- CORS ---
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
        "https://kisaanbuddy.com",
        "https://www.kisaanbuddy.com",
        "https://krishiai.vercel.app",
        "https://kisaanbuddy.vercel.app",
    ]
    # API hosts accepted behind the same-origin frontend proxy. These are not CORS origins.
    TRUSTED_API_HOSTS: List[str] = ["krishiai-api.onrender.com"]
    # Regex pattern for allowed origins — disabled by default in favor of explicit ALLOWED_ORIGINS.
    # Set only when an explicit, verified project-owned deployment pattern is required.
    ALLOWED_ORIGIN_REGEX: Optional[str] = None

    # --- HTTP / perf ---
    API_TIMEOUT: float = 5.0  # per-provider request timeout

    # --- Cache ---
    REDIS_URL: Optional[str] = None  # e.g. redis://localhost:6379/0
    CACHE_TTL_SECONDS: int = 300  # legacy default
    CACHE_TTL_CURRENT: int = 300  # 5 min
    CACHE_TTL_FORECAST: int = 900  # 15 min
    CACHE_TTL_SEARCH: int = 3600  # 1 hour

    # --- Rate limiting ---
    RATE_LIMIT_PER_MINUTE: int = 60  # per IP

    # --- Geolocation ---
    GEOIP_PROVIDER_URL: str = "http://ip-api.com/json"  # free, no key, 45 req/min

    # --- SMS / OTP Provider Settings ---
    OTP_PROVIDER: str = "2factor"
    TWOFACTOR_API_KEY: Optional[str] = None
    OTP_EXPIRY_MINUTES: int = 5
    OTP_RESEND_SECONDS: int = 30
    MAX_OTP_ATTEMPTS: int = 5
    OTP_RATE_LIMIT: int = 3
    OTP_RATE_WINDOW_MINUTES: int = 10
    SESSION_DAYS: int = 30

    # --- Production Feature Flags ---
    ENABLE_OTP_AUTH: bool = True
    ENABLE_SMS_PROVIDER: bool = True
    ENABLE_MULTI_DEVICE: bool = True
    ENABLE_SECURITY_LOCKS: bool = True

    # Google ID token validation. Required only when Google sign-in is enabled.
    GOOGLE_CLIENT_ID: Optional[str] = None

    # --- WhatsApp Business Platform Cloud API ---
    WHATSAPP_ACCESS_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_BUSINESS_ACCOUNT_ID: Optional[str] = None
    WHATSAPP_APP_ID: Optional[str] = None
    WHATSAPP_APP_SECRET: Optional[str] = None
    WHATSAPP_VERIFY_TOKEN: Optional[str] = None
    WHATSAPP_API_VERSION: str = "v21.0"
    WHATSAPP_TEST_RECIPIENT: Optional[str] = None
    WHATSAPP_SIGNATURE_VERIFICATION: bool = True
    WHATSAPP_MOCK_MODE: bool = False
    WHATSAPP_EMBEDDED_WORKERS: bool = False
    WHATSAPP_MONTHLY_BUDGET_INR: float = 5000.0
    WHATSAPP_INTELLIGENCE_ENGINE: str = "v2"  # "v2" (Phase 2 AI) or "legacy" (Phase 1 rollback)
    WHATSAPP_INTELLIGENCE_SHADOW_MODE: bool = False
    WHATSAPP_AI_TURN_DEADLINE_SECONDS: float = 25.0
    WHATSAPP_AI_MAX_MODEL_CALLS_PER_TURN: int = 3
    WHATSAPP_AI_MAX_TOOL_CALLS_PER_TURN: int = 4
    WHATSAPP_AI_MAX_OUTPUT_CHARS: int = 1200
    WHATSAPP_AI_MAX_HISTORY_TURNS: int = 12
    WHATSAPP_MEMORY_TTL_HOURS: int = 720
    FRONTEND_BASE_URL: str = "https://www.kisaanbuddy.com"

    # Multi-number isolation: Meta test sandbox vs Production credentials
    WHATSAPP_TEST_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_TEST_ACCESS_TOKEN: Optional[str] = None

    # Comma-separated owner emails. This is server configuration only and is
    # never sent to the browser. Matching accounts are promoted to Admin when
    # they authenticate, so an initial owner can be designated without a UI.
    ADMIN_EMAILS: str = "admin@kisaanbuddy.com,aditya@kisaanbuddy.com,utkarsh@kisaanbuddy.com,yash@kisaanbuddy.com,info@kisaanbuddy.com"

    model_config = SettingsConfigDict(
        env_file=(_ROOT_ENV_FILE, _BACKEND_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()


def is_configured_admin(email: Optional[str]) -> bool:
    if not email or not isinstance(email, str):
        return False
    configured = {value.strip().casefold() for value in settings.ADMIN_EMAILS.split(",") if value.strip()}
    return email.strip().casefold() in configured


def is_dev_founder_seeding_enabled() -> bool:
    """Founder seeding with default development credentials is strictly permitted
    ONLY when running in an explicit local development environment:
      1. ENABLE_DEV_FOUNDER_SEEDING is explicitly set to True
      2. DEBUG is True
      3. ENVIRONMENT is in ('development', 'dev', 'local', 'test')

    In production, staging, or whenever any flag is missing or disabled,
    this function strictly returns False.
    """
    if not getattr(settings, "ENABLE_DEV_FOUNDER_SEEDING", False):
        return False
    if not getattr(settings, "DEBUG", False):
        return False
    env_clean = (getattr(settings, "ENVIRONMENT", "") or "").strip().lower()
    return env_clean in {"development", "dev", "local", "test"}


def is_whatsapp_configured() -> bool:
    """Check if WhatsApp Cloud API has minimal necessary credentials configured."""
    token = (settings.WHATSAPP_ACCESS_TOKEN or settings.WHATSAPP_TEST_ACCESS_TOKEN or "").strip()
    phone_id = (settings.WHATSAPP_PHONE_NUMBER_ID or settings.WHATSAPP_TEST_PHONE_NUMBER_ID or "").strip()
    placeholder_tokens = {"", "YOUR_WHATSAPP_ACCESS_TOKEN", "your_system_user_access_token_here", "placeholder", "test"}
    placeholder_ids = {"", "YOUR_PHONE_NUMBER_ID", "your_phone_number_id_here", "placeholder", "test"}
    return bool(token and token not in placeholder_tokens and phone_id and phone_id not in placeholder_ids)


def validate_whatsapp_settings() -> dict:
    """Validate WhatsApp configuration readiness without breaking unrelated web routes."""
    errors: list[str] = []
    warnings: list[str] = []
    configured = is_whatsapp_configured()
    mock_mode = bool(getattr(settings, "WHATSAPP_MOCK_MODE", False))

    if not settings.DEBUG and mock_mode:
        errors.append("WHATSAPP_MOCK_MODE must be false when DEBUG=false.")

    has_any_wa = any(
        bool((getattr(settings, field, None) or "").strip())
        for field in (
            "WHATSAPP_ACCESS_TOKEN",
            "WHATSAPP_PHONE_NUMBER_ID",
            "WHATSAPP_APP_SECRET",
            "WHATSAPP_VERIFY_TOKEN",
            "WHATSAPP_TEST_PHONE_NUMBER_ID",
            "WHATSAPP_TEST_ACCESS_TOKEN",
        )
    )

    if configured:
        if not (settings.WHATSAPP_VERIFY_TOKEN or "").strip():
            errors.append("WHATSAPP_VERIFY_TOKEN must be configured when WhatsApp is enabled.")
        if not settings.DEBUG:
            if not settings.WHATSAPP_SIGNATURE_VERIFICATION:
                errors.append("WHATSAPP_SIGNATURE_VERIFICATION must be true when DEBUG=false.")
            if not (settings.WHATSAPP_APP_SECRET or "").strip():
                errors.append("WHATSAPP_APP_SECRET must be configured when DEBUG=false.")
        elif not (settings.WHATSAPP_APP_SECRET or "").strip():
            warnings.append("WHATSAPP_APP_SECRET is unset (allowed only in DEBUG mode).")
    elif has_any_wa:
        errors.append("Partial WhatsApp configuration detected: both access token and phone_number_id are required.")

    return {
        "configured": configured,
        "mock_mode": mock_mode,
        "ready": configured and not errors,
        "errors": errors,
        "warnings": warnings,
    }


def validate_production_settings() -> None:
    """Require a stable signing secret and secure administrator settings outside local development."""
    if not settings.DEBUG and getattr(settings, "ENABLE_DEV_FOUNDER_SEEDING", False):
        raise RuntimeError("ENABLE_DEV_FOUNDER_SEEDING must never be enabled when DEBUG is false.")

    if not settings.DEBUG and getattr(settings, "WHATSAPP_MOCK_MODE", False):
        raise RuntimeError("WHATSAPP_MOCK_MODE must never be enabled when DEBUG is false.")

    wa_validation = validate_whatsapp_settings()
    if not settings.DEBUG and wa_validation["errors"] and wa_validation["configured"]:
        raise RuntimeError("; ".join(wa_validation["errors"]))

    insecure_values = {
        "",
        "change_me_to_a_random_secret",
        "krishiai_production_grade_secret_key_change_me_later",
        "dev-fallback-secret-for-local-testing-only-change-in-prod",
    }
    if not settings.JWT_SECRET or settings.JWT_SECRET.strip() in insecure_values:
        if not settings.DEBUG:
            raise RuntimeError("JWT_SECRET must be configured securely when DEBUG is false.")
        import secrets
        settings.JWT_SECRET = secrets.token_urlsafe(48)
        import logging
        logging.getLogger("krishiai").info("JWT_SECRET automatically initialized with secure token.")
