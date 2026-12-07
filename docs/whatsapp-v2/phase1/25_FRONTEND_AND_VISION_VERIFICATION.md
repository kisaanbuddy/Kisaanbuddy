# 25 — Frontend Next.js & Crop Doctor Vision Verification

> **Toolchains Used:**
> - **Frontend Local:** Node.js `v20.18.1` (`frontend-next/node_modules`) + Python `3.11.9`
> - **Remote CI:** GitHub Actions [frontend-build-and-seo](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896834) (`success`)
> - **Vision Local:** Python `3.11.9` venv with CPU PyTorch (`torch 2.15.0+cpu`, `torchvision`)

---

## 1. Next.js Frontend Verification (`frontend-next/`, Commit `acc9510`)

| Check | Command | Local Result | Remote CI Result |
|---|---|---|---|
| **Production Build** | `npm run build` (`next build`, Next.js `14.2.3`) | **PASS** (`50/50` static pages + dynamic SSR) | **PASS** |
| **TypeScript Typecheck** | `tsc --noEmit` | **PASS** (`exit 0`) | **PASS** |
| **ESLint Check** | `npm run lint` | **PASS** (`exit 0`, warnings only) | **PASS** |
| **SEO Source Invariants** | `python scripts/test_seo_source_invariants.py` | **PASS** (`24` public, `14` `noindex`) | **PASS** |
| **Digital Mandi Logic** | `node scripts/test-digital-mandi.cjs` | **PASS (`14/14`)** | **PASS** |
| **Mobile UI Suite** | `node scripts/test-mobile-ui.cjs` | **PASS (`20/20`)** | **PASS** |
| **Voice Command Suite** | `node scripts/test-voice.cjs` | **PASS (`106/106`, `0` fail)** | **PASS** |
| **Playwright Mobile UI E2E** | `node scripts/verify-mobile-ui.mjs` | **NOT RUN** (requires running `http://localhost:3000` server) | — |

### Voice Navigation Fix Summary (Requirement #7)
- Commit `b0c7c92` removed `/weather` and mapped `/chatbot` to `/weather|mausam|मौसम.../i` in `ROUTE_COMMANDS`, but left out weather/mausam/mosam/barish/मौसम/बारिश aliases from `routeAliases["/chatbot"]` inside [commands.ts](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/lib/voice/commands.ts#L62) and left `/weather` expectations in [test-voice.cjs](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/scripts/test-voice.cjs).
- Added the contextual weather aliases to `routeAliases["/chatbot"]` and updated the 8 stale `/weather` path assertions to `/chatbot` without restoring `/weather` or weakening ambiguity/question/negation checks (`106/106 passed`).

---

## 2. Crop Doctor PyTorch Vision Verification (Fail-Closed Preserved)

Executed `pytest -q tests/test_disease_classifier.py tests/test_field_pilot.py tests/test_safety_audit.py` on commit `acc9510` with CPU `torch 2.15.0+cpu`:

- **Overall Result:** **`11 passed, 8 failed`** (`12.73s`)
  - `tests/test_field_pilot.py`: **`8 passed, 0 failed`**
  - `tests/test_disease_classifier.py`: **`2 passed, 3 failed`**
  - `tests/test_safety_audit.py`: **`1 passed, 5 failed`**

### Missing Model Assets & Reality-First Compliance (Requirement #8)
- `0` `.pth` weight checkpoints are stored in git (`PTH_COUNT=0` across `ml/`).
- Expected external deployment paths ([service.py](file:///C:/Users/hellb/Kisaanbuddy/ml/crop_doctor/inference/service.py#L54-L57)):
  1. `CROP_DOCTOR_MODEL_PATH` (`ml/crop_doctor/artifacts/experiments/exp_c2_efficientnet_b0_pretrained_224/best_model.pth` per [render.yaml](file:///C:/Users/hellb/Kisaanbuddy/render.yaml#L36-L37))
  2. `ml/crop_doctor/artifacts/experiments/exp_c1_mobilenet_v3_pretrained_224/best_model.pth`
  3. `ml/crop_doctor/artifacts/mobilenet_v3_small/best_model.pth`
- Because genuine weights are absent locally, `CropDoctorInferenceService` refuses to invent diagnostic probabilities (`WARNING: Checkpoint ... best_model.pth not found. Model unavailable.`) and fails closed cleanly (`status: "model_unavailable"`, HTTP `503` on `/api/disease/predict`). External deployment must provision/mount the trained checkpoint prior to enabling vision diagnostics.
