"""Standalone KisaanBuddy WhatsApp V2 Phase 1 background worker entrypoint.

Runs the independent conversation, delivery, and recovery workers out-of-band from the FastAPI web process.
"""
from __future__ import annotations

import asyncio
import logging

from core.config import settings, validate_production_settings
from services.whatsapp.v2_workers import run_all_workers

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("krishiai.whatsapp.worker_entrypoint")


def main() -> None:
    validate_production_settings()
    log.info("Starting KisaanBuddy WhatsApp V2 independent worker runtime...")
    try:
        asyncio.run(run_all_workers())
    except KeyboardInterrupt:
        log.info("Worker runtime stopped via KeyboardInterrupt.")


if __name__ == "__main__":
    main()
