"""KrishiAI — FastAPI entrypoint.

Responsibilities:
  * Boot the WeatherOrchestrator (opens shared httpx client, picks providers)
  * Register CORS, rate-limiting (slowapi), and exception handlers
  * Mount all routers under /api/*
  * Serve a minimal index so `curl http://localhost:8000/` returns something sane
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from core.config import settings, validate_production_settings

# ---------------------------------------------------------------------------
# Rate limiting (optional — system keeps working if slowapi isn't installed)
# ---------------------------------------------------------------------------
try:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware
    from slowapi.util import get_remote_address

    _HAS_SLOWAPI = True
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
    )
except ImportError:  # pragma: no cover
    _HAS_SLOWAPI = False
    limiter = None

# ---------------------------------------------------------------------------
# Orchestrator + routers
# ---------------------------------------------------------------------------
from services.weather_service import orchestrator
from api import weather, schemes, ml, chatbot, mandi, worker_connect, sensor, auth, reviews, testimonials, admin, content, media, feedback
from api import profile as farmer_profile, fields as farmer_fields, farm as farm_api
from api import disease as disease_api
from api import soil_tests as soil_tests_api, recommendations as recommendations_api
from api import tasks as tasks_api, marketplace as marketplace_api
from api import sarvam as sarvam_api
from api import translation as translation_api
from api import satellite as satellite_api
from api import voice as voice_api
from api import whatsapp as whatsapp_api

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("krishiai")


# ---------------------------------------------------------------------------
# Lifespan — starts / stops the weather orchestrator cleanly
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("KrishiAI starting up...")
    validate_production_settings()
    await orchestrator.startup()

    try:
        from services import weather_cache
        log.info("Cache backend: %s", weather_cache.cache.__class__.__name__)
    except Exception as e:
        log.warning("Cache init check failed: %s", e)

    try:
        from db.migration import run_migrations
        run_migrations()
    except Exception as e:
        log.error("Failed to run schema migrations: %s", e)

    try:
        from db.session import engine, Base
        from db import models
        if engine:
            Base.metadata.create_all(bind=engine)
            log.info("Database tables created/verified.")
            try:
                from core.config import is_dev_founder_seeding_enabled
                if is_dev_founder_seeding_enabled():
                    from db.seed_founders import seed_founders
                    seed_founders()
                else:
                    log.info("Founder seeding skipped: disabled in current environment (production/default secure mode).")
            except Exception as se:
                log.warning("Founder seeding warning: %s", se)

            try:
                from services.marketplace_import import seed_marketplace_catalogue
                from services.labour_seed_data import seed_labour_reference_data
                from services.schemes_seed_service import seed_verified_schemes
                from db.session import SessionLocal
                if SessionLocal:
                    with SessionLocal() as db_session:
                        seed_marketplace_catalogue(db_session)
                        seed_labour_reference_data(db_session)
                        seed_verified_schemes(db_session)
            except Exception as me:
                log.warning("Marketplace, Labour or Schemes seeding warning: %s", me)
    except Exception as e:
        log.error("DB init error: %s", e)

    import asyncio
    from services.whatsapp.inbox import run_worker
    from core.config import is_whatsapp_configured
    inbox_worker = asyncio.create_task(run_worker()) if is_whatsapp_configured() else None
    from services.mandi_watchlist import run_worker as run_mandi_worker
    mandi_worker = asyncio.create_task(run_mandi_worker())
    try:
        yield
    finally:
        mandi_worker.cancel()
        try:
            await mandi_worker
        except asyncio.CancelledError:
            pass
        if inbox_worker:
            inbox_worker.cancel()
            try:
                await inbox_worker
            except asyncio.CancelledError:
                pass

    log.info("KrishiAI shutting down...")
    await orchestrator.shutdown()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="AI-first agricultural platform for Indian farmers.",
    lifespan=lifespan,
)

if _HAS_SLOWAPI and limiter is not None:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)
    log.info("Rate limiting enabled: %d req/min per IP", settings.RATE_LIMIT_PER_MINUTE)
else:
    log.warning("slowapi not installed - rate limiting disabled")

def get_effective_cors_origins() -> list[str]:
    raw_origins = list(settings.ALLOWED_ORIGINS)
    # Security: Never permit wildcard '*' with allow_credentials=True
    if "*" in raw_origins:
        log.warning("Wildcard '*' in ALLOWED_ORIGINS cannot be used with allow_credentials=True. Stripping wildcard.")
        raw_origins = [o for o in raw_origins if o != "*"]

    # Security: In production (DEBUG=False), exclude localhost/loopback development fallbacks
    if not settings.DEBUG:
        raw_origins = [
            o for o in raw_origins
            if not (o.startswith("http://localhost") or o.startswith("http://127.0.0.1"))
        ]
    return raw_origins

effective_origins = get_effective_cors_origins()
_cors_kwargs = dict(
    allow_origins=effective_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Weather-Provider", "X-Weather-Cached"],
)
if settings.ALLOWED_ORIGIN_REGEX:
    _cors_kwargs["allow_origin_regex"] = settings.ALLOWED_ORIGIN_REGEX
log.info("===== CORS CONFIG =====")
log.info("EFFECTIVE ALLOWED_ORIGINS = %r", effective_origins)
log.info("ALLOWED_ORIGIN_REGEX = %r", settings.ALLOWED_ORIGIN_REGEX)
log.info("CORS KWARGS = %r", _cors_kwargs)
app.add_middleware(CORSMiddleware, **_cors_kwargs)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    log.exception("Unhandled exception on %s %s", request.method, request.url.path)
    if settings.DEBUG:
        detail = f"{type(exc).__name__}: {exc}"
    else:
        detail = "Internal server error"
    return JSONResponse(
        status_code=500,
        content={"detail": detail},
    )

app.include_router(weather.router, prefix="/api/weather", tags=["Weather"])
app.include_router(schemes.router, prefix="/api/schemes", tags=["Schemes"])
app.include_router(ml.router, prefix="/api/ml", tags=["Machine Learning"])
app.include_router(chatbot.router, prefix="/api/chat", tags=["Chatbot"])
app.include_router(mandi.router, prefix="/api/mandi", tags=["Mandi"])
from api.mandi_preferences import router as mandi_preferences_router
app.include_router(mandi_preferences_router, prefix="/api/mandi/preferences", tags=["Mandi Preferences"])
app.include_router(worker_connect.router, prefix="/api/worker-connect", tags=["AgriLabour"])
app.include_router(sensor.router, prefix="/api/sensor", tags=["Sensors"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(admin.router, prefix="/api/admin", tags=["Private Admin"])
app.include_router(content.router, prefix="/api/content", tags=["Public Content"])
app.include_router(media.router, prefix="/api/media", tags=["Media"])
app.include_router(reviews.router, prefix="/api/reviews", tags=["Reviews"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["Feedback"])
app.include_router(testimonials.router, prefix="/api/testimonials", tags=["Testimonials"])
app.include_router(farmer_profile.router, prefix="/api/farmer", tags=["Farmer Profile"])
app.include_router(farmer_fields.router, prefix="/api/farmer", tags=["Farmer Fields"])
app.include_router(farm_api.router, prefix="/api/farmer", tags=["Farm Context & Diary"])
app.include_router(disease_api.router, prefix="/api/disease", tags=["Disease"])
app.include_router(soil_tests_api.router, prefix="/api/farmer", tags=["Soil Tests"])
app.include_router(recommendations_api.router, prefix="/api/farmer", tags=["Recommendations"])
app.include_router(tasks_api.router, prefix="/api/farmer", tags=["Farm Tasks"])
app.include_router(marketplace_api.router, prefix="/api/marketplace", tags=["Marketplace"])
app.include_router(sarvam_api.router, prefix="/api/sarvam", tags=["Legacy Compatibility"])
app.include_router(translation_api.router, prefix="/api/translate", tags=["Translation"])
app.include_router(satellite_api.router, prefix="/api/satellite", tags=["Satellite Intelligence"])
app.include_router(voice_api.router, prefix="/api/voice", tags=["Voice OS"])
app.include_router(whatsapp_api.router, prefix="/api/whatsapp", tags=["WhatsApp Business"])


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frontend_path = os.path.join(BASE_DIR, "frontend")

uploads_dir = os.path.join(BASE_DIR, "backend", "data", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/static/uploads", StaticFiles(directory=uploads_dir), name="uploads")

if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/", include_in_schema=False)
def read_root():
    index_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {
        "name": settings.PROJECT_NAME,
        "status": "ok",
        "docs": "/docs",
        "endpoints": {
            "weather_current": "/api/weather/current?lat=&lon=",
            "weather_forecast": "/api/weather/forecast?lat=&lon=&days=5",
            "weather_search": "/api/weather/search?q=",
            "weather_geoip": "/api/weather/geoip",
            "weather_health": "/api/weather/health",
        },
    }


@app.get("/health", include_in_schema=False)
def ping():
    """Tiny liveness probe — doesn't hit providers.

    Designed for UptimeRobot / Render health checks. Returns 200 OK
    immediately so external pings stay cheap and the free tier won't
    sleep when this URL is pinged every 5 minutes.
    """
    return {"status": "ok", "service": "krishiai"}
