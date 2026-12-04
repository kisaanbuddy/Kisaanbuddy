# Digital Mandi implementation — 3 December 2026

## Implemented
- New compact price-discovery interface replacing the old multipurpose terminal, with sourced crop/category photographs, search, state/district/crop/variety/mandi/date/price filters and sorting.
- Dated cards with source attribution, min/max/modal prices, genuine prior-observation movement only, watchlist actions and dedicated /mandi/prices/[id] details.
- Interactive historical chart, dated observation table and available periods only; no fabricated missing dates, prices or arrivals.
- Same-crop/variety/unit comparison, editable quantity and selling costs, gross/expenses/net estimates and highest-estimate indication. Costs default to explicitly disclosed zero until edited.
- Authenticated database crop/mandi favourites, editable targets, durable deduplicated in-app notifications and preferences. Legacy alert routes now enforce ownership/admin checks.
- Market discovery and Leaflet map for sourced coordinates only. Geolocation is requested by an explicit user action. No fabricated coordinates/contacts.
- Evidence-based market assistant using deterministic summaries; this is not an LLM or price forecaster.
- Server-only API proxy replaces static price/history fallbacks. AGMARKNET importer validates, deduplicates and retains history. Background refresh and alert evaluation reuse backend infrastructure.
- English/Hindi copy; other selected languages use the existing translation service with readable English fallback. Translation quality is not independently validated.

## Main files
Frontend: src/components/mandi/DigitalMandi.tsx, MarketDetail.tsx, MarketHistory.tsx, MarketComparison.tsx, MarketWatchlist.tsx, MarketMap.tsx, MarketPhoto.tsx, useMandiText.ts, digital-mandi.css; src/lib/digital-mandi.ts, mandi-catalog.ts, mandi-proxy.ts; app/mandi routes and app/api/mandi routes.
Backend: api/mandi_prices.py, api/mandi_preferences.py, api/mandi.py; services/mandi_prices.py, mandi_watchlist.py, mandi_alert_worker.py, marketplace_import/agmarknet_importer.py; db/mandi_preferences.py, db/models.py, main.py; migration 011_mandi_preferences.py.
Photo provenance: docs/mandi-image-provenance.json, IMAGE-SOURCES.md. Source/access verification: docs/digital-mandi-data-sources.md.

## Checks performed
- TypeScript noEmit: passed.
- next lint: passed with existing warnings elsewhere; new history-hook warning corrected.
- Production next build: passed (initial sandbox EPERM resolved with elevated build).
- Isolated backend tests/test_mandi_preferences.py and test_mandi_price_redesign.py: 34 passed, including discovery filters, invalid ranges, overflow rejection, mixed dates and filtered report timestamps.
- scripts/test-digital-mandi.cjs: 14 assertions passed (cost calculations, overflow/invalid values, known equivalent varieties/units and source URL safety).
- Live OGD demonstration probe: HTTP429, not a successful live price verification.
- Browser QA: the updated production build served successfully at 127.0.0.1:3197, backed by actual Mandi routes over an empty in-memory test database. Checked 390px mobile and 1366px desktop widths without document overflow, empty prices, expanded filters, invalid price-range feedback in discovery, clear-filter recovery and empty comparison, crop shortcut/reset, final navigation, Hindi labels and signed-out watchlist sign-in prompt. Account-service requests to the existing configured remote backend failed with ECONNRESET; authenticated browser actions and populated chart/card journeys remain unverified. Backend tests cover watchlist ownership, persistence, alerts and real-series history using explicitly isolated synthetic fixtures. No test prices were inserted into the browser preview or production data.

## Deployment dependencies and limitations
Apply migration011 using the normal deployment process before serving watchlist requests. Configure DATA_GOV_API_KEY only in backend secrets and verify a successful authorized import. eNAM redistribution access is not integrated or assumed. MANDI_DIRECTORY_PATH must contain an independently checked official market directory before maps/distances are populated; without it the UI states coordinates unavailable. In-app alerts are implemented; this change does not promise SMS/WhatsApp delivery. Existing provider configuration remains separate.

At the initial implementation checkpoint, no production writes or deployment had been performed. Deployment progress is recorded below; verified official data access and remaining browser QA are separate release checks.

## Follow-up fixes
- Discovery now forwards and applies every displayed search/crop/variety/market/category/date/price/distance filter, with matching validation and debouncing.
- Latest-report metadata reflects the selected records instead of an unrelated commodity's newer report.
- Calculator rejects arithmetic overflow and unknown comparison units; mixed reporting dates are explicitly disclosed.
- Crop shortcuts resolve available reported names, with a category-scoped search for broader crop names.
- Category labels use the shared language hook; collect-mandi-phrases.cjs includes dynamic tab/field/catalogue labels in translation requests.
- Removed unsupported Live eNAM/Live APMC navigation badges and obsolete Mandi header controls; corrected unsupported live-price wording in the shared footer. Digital Mandi owns the current working tabs.
- Watchlist explains account-service loading rather than displaying an unexplained skeleton. Direct view links now support nearby, comparison and watchlist.
- Reusable read-only empty preview: from backend run `..\.venv-whatsapp\Scripts\python.exe -m tests.mandi_preview`; set frontend BACKEND_API_URL to http://127.0.0.1:8765. This uses memory only and starts no imports or notification workers.

## Release preparation — 3 December 2026
- Added tests/test_mandi_release.py: real HTTPS cookie login, watchlist save/edit/delete, session refresh, logout/revoked-cookie rejection, migration repeatability and preservation of existing user rows. The three Mandi test files now pass 40 tests. These tests use isolated memory databases; authenticated production browser verification remains outstanding.
- Removed a pre-existing hardcoded administrator-password bypass from api/auth.py. Login no longer provisions/elevates/reactivates accounts or replaces password hashes. Existing accounts retain their stored hashes; affected operators must rotate any previously shared/default passwords through the normal secure account process. No production credentials were changed.
- Migration011 now contains a fixed schema rather than importing live application models. Standalone execution initially exposed an unresolved foreign-key metadata dependency; this was corrected and upgrade/repeated-upgrade/downgrade preservation checks passed.
- Prepared only the three new Mandi tables in the local workspace SQLite database after taking a consistent SQLite backup: output/mandi-release/before-mandi-schema-20261203T153213Z.sqlite. No Alembic revision was stamped and no production database was accessed for writes. The normal production migration remains required.
- Added scripts/check_mandi_readiness.py. It checks configuration, optionally inspects the configured database, and can validate a five-record official sample without storing it. It never prints keys, connection URLs or raw provider exceptions. Run from backend: `python scripts/check_mandi_readiness.py --check-db --probe-feed`. Exit2 means prerequisites are missing; missing map coordinates are an explicit warning.
- Local readiness: new tables present, zero eligible official observations, no configured DATA_GOV_API_KEY and no eligible official location directory. Sanitized output: output/mandi-release/readiness.json.
- Both deployed health endpoints returned HTTP200. The frontend endpoint reports its server key configured, while the Render backend reports api_key_configured=false and latest_arrival_date=2026-10-19. This checks existing deployment state only; it does not verify current official prices.
- Added DATA_GOV_API_KEY as a backend-only secret declaration in render.yaml. Configure the authorized key in Render's secure environment; do not paste it into chat or commit it. A key held only by the previous frontend importer does not configure the new backend importer.
- At this checkpoint, remaining release work was: configure backend key; apply migration011 via the normal deployment process; verify a successful authorized import and its report dates; supply an independently checked directory if maps are enabled; verify the signed-in deployed browser journey.

## Production release preparation — 4 December 2026
- Rebased the release files onto current main (8a8edbb), retaining the newer administrator security and founder-seeding restrictions. Unrelated local home/mobile edits are excluded.
- Backend validation: 67 Mandi and administrator-security tests passed. After fixing trusted API host handling, all 33 authentication/release regression tests passed again using the actual Render Host and website Origin combination. Frontend calculation/source checks: 14 assertions passed.
- Mandi proxy forwards Origin, Referer and Sec-Fetch-Site so cookie mutations retain CSRF validation. TRUSTED_API_HOSTS explicitly permits the existing Render API hostname without adding new CORS origins.
- Marked the feedback proxy as dynamic and bounded its upstream request, fixing a production-build timeout caused by attempting to fetch runtime feedback during static generation.
- The existing Vercel DATA_GOV_API_KEY is Sensitive and cannot be read back through the provider API. An owner must enter the authorized key directly into Render's secure environment; no secret is included in this release.
- Prepared an interactive owner-operated administrator reset script. It updates an existing active administrator only, accepts hidden input and revokes all sessions. Preparing the script does not change any production password.

- Final production Next.js build passed after the feedback route fix; only existing unrelated lint warnings remain. HTTPX request logging now redacts the official API query key; the new secret-redaction test and 28 existing release/ingestion tests passed.
