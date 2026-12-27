"""Tests for Talk to Kisan equipment KisaanBuddy links and live agricultural web search."""
from __future__ import annotations

import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-testing-only")
os.environ.setdefault("DEBUG", "1")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db.models import EquipmentCatalog, EquipmentListing
from db.session import Base
from services.chat import prompts, tools


def test_prompts_enforce_kisaanbuddy_equipment_links_and_fertilizer_web_search():
    assert "search_rental_equipment" in prompts.BASE_SYSTEM_PROMPT
    assert "search_agri_web" in prompts.BASE_SYSTEM_PROMPT
    assert "NEVER invent URLs or link to external shopping/competitor sites" in prompts.BASE_SYSTEM_PROMPT
    assert "search_agri_web" in prompts.TOOL_NAMES


def test_equipment_and_marketplace_tools_return_kisaanbuddy_urls():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        cat = EquipmentCatalog(
            manufacturer="Tirth Agro Technology",
            brand="Shaktiman",
            model_name="SRT-6 Rotavator",
            category="tillage",
            hp_rating=50.0,
            indicative_price=115000.0,
            provenance_source="Manufacturer spec sheet",
            provenance_license="Manufacturer Public Spec",
            is_active=True,
        )
        eq = EquipmentListing(
            listing_type="rent",
            title="Mahindra 575 DI Tractor",
            brand="Mahindra",
            model_name="575 DI",
            category="tractors",
            hp_rating=45.0,
            price=850.0,
            price_unit="per hour",
            availability_status="available",
            owner_name="Ramesh Kumar",
            owner_phone="9876543210",
            district="Karnal",
            state="Haryana",
            is_archived=False,
        )
        db.add_all([cat, eq])
        db.commit()
        db.refresh(cat)
        db.refresh(eq)
        eq_id = eq.id
        cat_id = cat.id

    try:
        with patch("db.session.SessionLocal", TestingSessionLocal):
            res_live = asyncio.run(tools._tool_search_rental_equipment(query="mahindra"))
            assert res_live["live_rental_count"] == 1
            assert res_live["rental_listings"][0]["listing_url"].startswith(
                f"https://www.kisaanbuddy.com/marketplace?listing={eq_id}"
            )
            assert res_live["rental_listings"][0]["is_reference_only"] is False
            assert "kisaanbuddy.com/marketplace?q=mahindra" in res_live["marketplace_url"]

            res_ref = asyncio.run(tools._tool_search_rental_equipment(query="rotavator"))
            assert res_ref["live_rental_count"] == 0
            assert len(res_ref["reference_catalog_models"]) == 1
            assert res_ref["reference_catalog_models"][0]["catalog_url"].startswith(
                f"https://www.kisaanbuddy.com/marketplace?catalog={cat_id}"
            )
            assert res_ref["reference_catalog_models"][0]["is_reference_only"] is True

            res_mkt = asyncio.run(tools._tool_search_marketplace(query="mahindra"))
            assert res_mkt["count"] == 1
            assert res_mkt["listings"][0]["listing_url"].startswith(
                f"https://www.kisaanbuddy.com/marketplace?listing={eq_id}"
            )
            assert "kisaanbuddy.com/marketplace?q=mahindra" in res_mkt["marketplace_url"]

            res_prod = asyncio.run(tools._tool_search_agri_products(query="urea"))
            assert "kisaanbuddy.com/marketplace?q=urea" in res_prod["marketplace_url"]
    finally:
        Base.metadata.drop_all(bind=engine)


def test_search_agri_web_parses_live_sources_and_wikipedia_fallback():
    ddg_html = (
        '<a class="result-link" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Ficar.org.in%2Ffertilizer-wheat">'
        'ICAR Wheat Fertilizer Schedule</a>'
        '<td class="result-snippet">Recommended NPK 120:60:40 kg/ha for irrigated wheat.</td>'
    )
    ddg_resp = MagicMock(status_code=200, text=ddg_html)
    wiki_resp = MagicMock(
        status_code=200,
        json=lambda: {
            "query": {
                "search": [
                    {"title": "Diammonium phosphate", "snippet": "Widely used phosphorus <span>fertilizer</span>."}
                ]
            }
        },
    )

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.post = AsyncMock(return_value=ddg_resp)
    mock_client.get = AsyncMock(return_value=wiki_resp)

    with patch("httpx.AsyncClient", return_value=mock_client):
        res = asyncio.run(tools._tool_search_agri_web(query="wheat DAP Urea dose", topic="fertilizer", limit=3))

    assert res["count"] == 2
    assert res["results"][0]["url"] == "https://icar.org.in/fertilizer-wheat"
    assert res["results"][0]["title"] == "ICAR Wheat Fertilizer Schedule"
    assert res["results"][1]["source"] == "en.wikipedia.org"
    assert "retrieved_at" in res
