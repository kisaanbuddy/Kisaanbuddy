# 25 — Frontend Next.js & Crop Doctor Vision Verification

> **Isolated Toolchains Used:**
> - **Node.js:** Official `v20.18.1` (`node-v20.18.1-win-x64`) using existing `frontend-next/node_modules`
> - **Python / Vision:** Isolated Python `3.11.9` venv with CPU PyTorch (`torch 2.15.0+cpu`, `torchvision`) + `pytest-cov`

---

## 1. Next.js Frontend Verification (`frontend-next/`)

| Check | Command | Result | Details |
|---|---|---|---|
| **Production Build** | `npm run build` (`next build`, Next.js `14.2.3`) | **PASS** | Compiled cleanly; `50/50` static pages generated + dynamic SSR routes built; ESLint warnings only, zero fatal errors. *(Also refreshed `.next/types` cleanly after `/weather` route removal.)* |
| **TypeScript Typecheck** | `npx tsc --noEmit` | **PASS** | Exit code `0`, zero type errors. |
| **ESLint Check** | `npm run lint` | **PASS** | Exit code `0` (warnings only, zero errors). |
| **SEO Source Invariants** | `python scripts/test_seo_source_invariants.py` | **PASS** | `ALL SOURCE SEO INVARIANTS PASSED (24 public routes, 14 noindex routes).` |
| **Digital Mandi Logic** | `node scripts/test-digital-mandi.cjs` | **PASS** | `14` assertions passed (`14/14`). |
| **Mobile UI Suite** | `node scripts/test-mobile-ui.cjs` | **PASS** | `20` subtests passed (`20/20`, `hi`/`en`/`kn` routes, CSS media scoping, welcome modal rules). |
| **Voice Command Suite** | `node scripts/test-voice.cjs` | **FAIL (Pre-existing `origin/main`)** | `95 passed, 11 failed` out of `106`. All `11` failures test stale `/weather` voice navigation removed by `origin/main` commit `b0c7c92` in `src/lib/voice/commands.ts` without updating `test-voice.cjs` (`0` lines modified since `1c7e2fb`). |
| **Playwright Mobile UI E2E** | `node scripts/verify-mobile-ui.mjs` | **NOT RUN (Requires live `localhost:3000`)** | Browser E2E harness requires running dev/prod Next.js server; documented in [19_REMAINING_ISSUES.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/19_REMAINING_ISSUES.md) & CI. |

---

## 2. Crop Doctor PyTorch Vision Verification (`ml/crop_doctor`)

Executed `pytest -q tests/test_disease_classifier.py tests/test_field_pilot.py tests/test_safety_audit.py` with CPU `torch 2.15.0+cpu`:

- **Overall Result:** **`11 passed, 8 failed`** (`13.17s`)
  - `tests/test_field_pilot.py`: **`8 passed, 0 failed`**
  - `tests/test_disease_classifier.py`: **`2 passed, 3 failed`**
  - `tests/test_safety_audit.py`: **`1 passed, 5 failed`**

### Root Cause & Reality-First Compliance
- **Repository Weight Check:** `0` `.pth` files exist inside `ml/` in the repository (`PTH_COUNT=0`).
- **Expected External Checkpoint Paths ([service.py](file:///C:/Users/hellb/Kisaanbuddy/ml/crop_doctor/inference/service.py#L54-L57)):**
  1. `CROP_DOCTOR_MODEL_PATH` env var (configured in [render.yaml](file:///C:/Users/hellb/Kisaanbuddy/render.yaml#L36-L37) as `ml/crop_doctor/artifacts/experiments/exp_c2_efficientnet_b0_pretrained_224/best_model.pth`)
  2. `ml/crop_doctor/artifacts/experiments/exp_c1_mobilenet_v3_pretrained_224/best_model.pth`
  3. `ml/crop_doctor/artifacts/mobilenet_v3_small/best_model.pth`
- **Observed Fail-Closed Behavior:** When checkpoints are absent, `CropDoctorInferenceService` refuses to fabricate mock predictions (`WARNING: Checkpoint ... best_model.pth not found. Model unavailable.`), returning `status: "model_unavailable"` and HTTP `503` on `/api/disease/predict`. All `8` failures are caused strictly by absent external model weights rather than code defects; deploy environments must mount/provision the trained `.pth` artifact cleanly before enabling vision diagnostics.
