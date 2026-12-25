# KisaanBuddy Knowledge Hub — Maintenance & Operations Guide

> Covers architecture, content workflows, localization, feature availability, screenshots, search indexing, tutorial versioning, and automated verification on `frontend-next/src/lib/knowledge-hub` and `frontend-next/src/components/knowledge-hub`.

---

## 1. Architecture Overview

| Layer | Purpose | Key Files |
| :--- | :--- | :--- |
| **Routes (Server Components)** | Metadata, SEO (`buildPublicMetadata`), strict draft exclusion (`notFound()` for drafts), SSR shells | `frontend-next/src/app/learn/page.tsx`<br>`frontend-next/src/app/learn/getting-started/page.tsx`<br>`frontend-next/src/app/learn/guides/page.tsx`<br>`frontend-next/src/app/learn/guides/[slug]/page.tsx`<br>`frontend-next/src/app/learn/faq/page.tsx`<br>`frontend-next/src/app/learn/blogs/page.tsx`<br>`frontend-next/src/app/learn/blogs/[slug]/page.tsx` |
| **Authoritative Feature Matrix** | Single source of truth for feature availability (`operational` \| `conditional` \| `unavailable`), auth gates, roles, prerequisites, routes | `frontend-next/src/lib/knowledge-hub/feature-matrix.ts` |
| **Typed Registry & Search** | Guides (`FEATURE_GUIDES`), FAQs (`ALL_FAQS`), Published Blogs (`PUBLISHED_ARTICLES`), Glossary (`AGRICULTURAL_GLOSSARY`), Pathways, multilingual alias search | `frontend-next/src/lib/knowledge-hub/types.ts`<br>`frontend-next/src/lib/knowledge-hub/guides-core.ts`<br>`frontend-next/src/lib/knowledge-hub/guides-agronomy.ts`<br>`frontend-next/src/lib/knowledge-hub/guides.ts`<br>`frontend-next/src/lib/knowledge-hub/faqs.ts`<br>`frontend-next/src/lib/knowledge-hub/articles-published.ts`<br>`frontend-next/src/lib/knowledge-hub/glossary.ts`<br>`frontend-next/src/lib/knowledge-hub/index.ts` |
| **Draft Isolation (Server-Only)** | Holds unreviewed article drafts (`articles-drafts.server.ts`); never imported by client barrels or search indexes | `frontend-next/src/lib/knowledge-hub/articles-drafts.server.ts`<br>`frontend-next/src/lib/knowledge-hub/articles.ts` |
| **Client Learning State & Speech** | Versioned `localStorage` persistence (`kisaanbuddy_kb_learning_v1`), bookmarks, history, safe Web Speech `speechSynthesis` controls | `frontend-next/src/lib/knowledge-hub/learning-store.ts`<br>`frontend-next/src/lib/knowledge-hub/voice-reader.ts` |
| **UI Components & Contextual Help** | Shared sub-nav, annotated screenshots, 3-level guides, FAQ accordion, blog/glossary views, contextual pills in feature pages | `frontend-next/src/components/knowledge-hub/*` |

---

## 2. How to Add a New Feature Guide

1. **Verify Reality First (`AGENTS.md`)**: Inspect the actual client page and backend endpoints. Confirm whether the feature is `operational`, `conditional`, or `unavailable`. Never document unbuilt functionality or reactivate disabled AI/ML paths.
2. **Register in `feature-matrix.ts`**:
   - Add the new union member to `FeatureId`.
   - Add its entry to `FEATURE_COVERAGE_MATRIX` with exact `route`, `status`, `authRequired`, `roles`, `prerequisites`, `dependencies`, `workflowSummary`, and `statusNote`.
3. **Create the Guide Record**:
   - Add the guide to `guides-core.ts` (commerce/accounts) or `guides-agronomy.ts` (field/advisory), binding `status`, `statusNote`, and `route` directly from `FEATURE_COVERAGE_MATRIX[featureId]`.
   - Include:
     - `tutorialVersion` (e.g., `"2.0.0"`)
     - `quickGuide` (concise plain-language summary + essential steps)
     - `steps` (numbered walkthrough with optional `screenshot`, `annotations`, `expandedExplanation`, and `troubleshootingTip`)
     - Detailed fields (`whatItDoes`, `whoShouldUse`, `howItWorks`, `requiredInformation`, `interpretingResults`, `importantTerms`, `dataSources`, `commonMistakes`, `troubleshooting`, `limitations`)
     - Cross-links (`relatedFaqIds`, `relatedArticleSlugs`, `importantTerms`)
     - Optional `practiceMode` (strictly demonstration-only; never mutates real accounts/listings).
4. **Contextual Entry Point**: Add `<ContextualHelpLink guideSlug="<slug>" />` cleanly to the feature's page header if the feature is accessible to users.
5. **Validate**: Run `node scripts/validate_knowledge_hub.mjs`.

---

## 3. How to Add FAQs

1. Open `frontend-next/src/lib/knowledge-hub/faqs.ts`.
2. Append a new `FaqItem` with a unique `id` (used for `#faq-id` deep links), `category` (`KnowledgeCategory`), `question`, `answer` (`en` and `hi` required; add `kn` where verified), optional `relatedGuideSlug`, `sourceNote`, and `tags`.
3. Do not invent platform metrics or claim usage popularity ("Most Popular") without real telemetry.

---

## 4. Creating, Reviewing & Publishing Blog Articles

1. **Draft First**: Author unreviewed articles in `frontend-next/src/lib/knowledge-hub/articles-drafts.server.ts` with `status: "draft"`. Drafts are excluded from `getPublishedArticles()`, unified search, client bundles, and `/sitemap.ts`.
2. **Pre-Publish Review Checklist**:
   - Every statistic, dosage rule, scheme figure, or agronomic threshold has an authoritative source in `references` (ICAR, CIBRC, IMD, CACP, AGMARKNET, MoA&FW, NABARD).
   - No fabricated expert names, fake review quotes, or invented publication dates.
   - `agriculturalLimitations` clearly states seasonal/regional caveats.
   - At least English (`en`) and Hindi (`hi`) translations are complete and reviewed (`kn` recommended).
   - Any `coverImage` exists under `frontend-next/public/` and matches the topic.
3. **Publish**: Move the reviewed object into `PUBLISHED_ARTICLES` in `articles-published.ts` and change `status: "published"`. Add it to `/learn/blogs/[slug]` links if cross-referenced in guides.

---

## 5. Maintaining Translations & Fallback Behavior

- **UI strings**: Edit `frontend-next/src/lib/knowledge-hub/i18n.ts` (`en`, `hi`, `kn` dictionaries).
- **Content localization helpers**: `resolveLocalizedText()` and `resolveLocalizedList()` in `types.ts` check the requested language (`en`, `hi`, `kn`) and gracefully fall back to English (`en`) or Hindi (`hi` for `hi_en`) with `usedFallback: true`, rendering an honest fallback notice banner (`LearnSubNav showPartialNotice`) instead of machine-guessing unverified copy.

---

## 6. Updating Feature Availability

Update `status`, `statusNote`, and `prerequisites` in **only one place**:
`frontend-next/src/lib/knowledge-hub/feature-matrix.ts`

Guides and overview UI read availability directly from `FEATURE_COVERAGE_MATRIX`. Marking a feature `unavailable` automatically disables its launch buttons in `GuidesExplorerClient`, `GuideDetailClient`, and search results.

---

## 7. Replacing Tutorial Screenshots

1. Build and run the app locally on `http://localhost:3000`:
   ```powershell
   cd frontend-next; npm run build; npx next start -p 3000
   ```
2. Capture raw screenshots at `1280x720`:
   ```powershell
   node scripts/capture_tutorial_screenshots.mjs
   ```
3. Compress PNGs to WebP (`<= 1024px` wide) under `frontend-next/public/images/learn/tutorials/*.webp`.
4. Visually inspect each updated `.webp` image and adjust percentage coordinates (`xPct`, `yPct`, 0–100) in `guides-core.ts` / `guides-agronomy.ts` so pin badges align with real UI controls.
5. Bump `tutorialVersion` on modified guides so stale user `localStorage` step progress resets cleanly with an explanatory notice.

---

## 8. How Search Indexing Works

`searchKnowledgeHub(rawQuery, categoryFilter)` in `frontend-next/src/lib/knowledge-hub/index.ts`:
- Normalizes punctuation/casing.
- Expands farmer-friendly transliterated aliases via `SEARCH_ALIASES` (e.g., `mandi bhav`, `tractor rent`, `mausam`, `fasal`, `npk kya hai`, `mazdoor`).
- Scores exact title/heading matches above body/alias matches across `FEATURE_GUIDES`, `ALL_FAQS`, `PUBLISHED_ARTICLES` (`status === "published"` only), and `AGRICULTURAL_GLOSSARY`.
- Also powers the Knowledge Hub section of global `SearchModal.tsx`.

---

## 9. How Tutorial Progress Persistence Works

Managed in `frontend-next/src/lib/knowledge-hub/learning-store.ts`:
- Uses versioned key `kisaanbuddy_kb_learning_v1` (`LEARNING_SCHEMA_VERSION = 1`).
- Stores only non-sensitive tutorial step indices (`stepIndex`, `completed`, `tutorialVersion`), `bookmarkedSlugs`, `completedSlugs`, and the last 8 `recentlyViewed` items (`guide` or `blog`).
- Never persists user names, phone numbers, coordinates, or farm account data.
- `resolveTutorialProgressForVersion()` detects `tutorialVersion` changes and starts the user cleanly from Step 1 while surfacing a non-intrusive notice.
- Wrapped in `try/catch` for restricted storage modes and includes a user-initiated **Reset History** action.

---

## 10. Running Automated Tests

From repository root (`C:\Users\hellb\Kisaanbuddy`):

```powershell
# 1. Knowledge Hub content & integrity validator
node scripts/validate_knowledge_hub.mjs

# 2. Existing SEO, Navigation & Mobile Nav invariant suites
python scripts/test_seo_source_invariants.py
python scripts/test_navigation_architecture.py
python scripts/test_mobile_nav_complete.py

# 3. Frontend lint, production build & TypeScript check
cd frontend-next
npm run lint
npm run build
npx tsc --noEmit

# 4. Playwright E2E suite (start `npx next start -p 3000` in another terminal or let playwright reuse/run)
npx playwright test
```
