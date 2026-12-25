import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const ts = require(path.resolve("frontend-next/node_modules/typescript"));

const SRC_ROOT = path.resolve("frontend-next/src");
const PUBLIC_ROOT = path.resolve("frontend-next/public");
const KB_ROOT = path.join(SRC_ROOT, "lib/knowledge-hub");

const moduleCache = new Map();

function resolveTsFile(specifier, fromDir) {
  let base;
  if (specifier.startsWith("@/")) {
    base = path.join(SRC_ROOT, specifier.slice(2));
  } else if (specifier.startsWith(".")) {
    base = path.resolve(fromDir, specifier);
  } else {
    return null;
  }

  const candidates = [
    base,
    `${base}.ts`,
    `${base}.tsx`,
    path.join(base, "index.ts"),
    path.join(base, "index.tsx"),
  ];
  return candidates.find((p) => fs.existsSync(p) && fs.statSync(p).isFile()) || null;
}

function loadTsModule(filePath) {
  const absPath = path.resolve(filePath);
  if (moduleCache.has(absPath)) return moduleCache.get(absPath).exports;

  const source = fs.readFileSync(absPath, "utf8");
  const transpiled = ts.transpileModule(source, {
    fileName: absPath,
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2020,
      esModuleInterop: true,
      jsx: ts.JsxEmit.React,
    },
  });

  const mod = { exports: {} };
  moduleCache.set(absPath, mod);

  const customRequire = (spec) => {
    if (spec === "react") {
      return { useState: (v) => [v, () => {}], useEffect: () => {}, useCallback: (fn) => fn };
    }
    if (spec === "@/lib/language") {
      return { Lang: {} };
    }
    const resolved = resolveTsFile(spec, path.dirname(absPath));
    if (resolved) return loadTsModule(resolved);
    return {};
  };

  const fn = new vm.Script(
    `(function(exports, require, module, __filename, __dirname) {\n${transpiled.outputText}\n})`,
    { filename: absPath }
  );
  const compiled = fn.runInThisContext();
  compiled(mod.exports, customRequire, mod, absPath, path.dirname(absPath));
  return mod.exports;
}

function routeExistsInApp(route) {
  const clean = route.split("?")[0].replace(/^\/+/, "");
  const pageTsx = clean
    ? path.join(SRC_ROOT, "app", clean, "page.tsx")
    : path.join(SRC_ROOT, "app/page.tsx");
  return fs.existsSync(pageTsx);
}

function collectFiles(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...collectFiles(full));
    else out.push(full);
  }
  return out;
}

function main() {
  const errors = [];
  const warnings = [];

  const matrixMod = loadTsModule(path.join(KB_ROOT, "feature-matrix.ts"));
  const kbIndex = loadTsModule(path.join(KB_ROOT, "index.ts"));
  const draftsMod = loadTsModule(path.join(KB_ROOT, "articles-drafts.server.ts"));

  const matrix = matrixMod.FEATURE_COVERAGE_MATRIX;
  const guides = kbIndex.FEATURE_GUIDES || [];
  const faqs = kbIndex.ALL_FAQS || [];
  const publishedArticles = kbIndex.getPublishedArticles();
  const draftArticles = draftsMod.DRAFT_ARTICLES || [];
  const glossary = kbIndex.AGRICULTURAL_GLOSSARY || [];
  const pathways = kbIndex.LEARNING_PATHWAYS || [];

  const guideSlugSet = new Set();
  const faqIdSet = new Set();
  const articleSlugSet = new Set();
  const glossaryIdSet = new Set();

  // 1. Validate FAQs
  for (const faq of faqs) {
    if (faqIdSet.has(faq.id)) errors.push(`Duplicate FAQ id: ${faq.id}`);
    faqIdSet.add(faq.id);
    if (!faq.question?.en?.trim() || !faq.question?.hi?.trim()) {
      errors.push(`FAQ ${faq.id} missing en/hi question`);
    }
    if (!faq.answer?.en?.trim() || !faq.answer?.hi?.trim()) {
      errors.push(`FAQ ${faq.id} missing en/hi answer`);
    }
  }

  // 2. Validate Glossary
  for (const term of glossary) {
    if (glossaryIdSet.has(term.id)) errors.push(`Duplicate Glossary id: ${term.id}`);
    glossaryIdSet.add(term.id);
    if (!term.term?.en?.trim() || !term.term?.hi?.trim()) {
      errors.push(`Glossary ${term.id} missing en/hi term`);
    }
  }

  // 3. Validate Published & Draft Articles
  for (const art of publishedArticles) {
    if (articleSlugSet.has(art.slug)) errors.push(`Duplicate published article slug: ${art.slug}`);
    articleSlugSet.add(art.slug);
    if (art.status !== "published") errors.push(`Article ${art.slug} in PUBLISHED_ARTICLES does not have status='published'`);
    if (!art.title?.en?.trim() || !art.title?.hi?.trim()) errors.push(`Article ${art.slug} missing en/hi title`);
    if (!art.reviewedBy?.trim() || !art.publishedAt?.trim() || !art.agriculturalLimitations?.en?.trim()) {
      errors.push(`Article ${art.slug} missing required editorial metadata`);
    }
    if (!Array.isArray(art.references) || art.references.length === 0) {
      errors.push(`Published article ${art.slug} has zero references`);
    }
    if (art.coverImage?.src) {
      const imgPath = path.join(PUBLIC_ROOT, art.coverImage.src.replace(/^\/+/, ""));
      if (!fs.existsSync(imgPath)) {
        errors.push(`Published article ${art.slug} references missing coverImage: ${art.coverImage.src}`);
      }
    }
  }

  for (const draft of draftArticles) {
    if (articleSlugSet.has(draft.slug)) errors.push(`Draft slug collides with published slug: ${draft.slug}`);
    if (draft.status !== "draft") errors.push(`Draft ${draft.slug} does not have status='draft'`);
  }

  // 4. Validate Guides & Matrix Parity
  const matrixIds = new Set(Object.keys(matrix));
  const coveredFeatureIds = new Set();

  for (const g of guides) {
    if (guideSlugSet.has(g.slug)) errors.push(`Duplicate guide slug: ${g.slug}`);
    guideSlugSet.add(g.slug);
    coveredFeatureIds.add(g.featureId);

    const entry = matrix[g.featureId];
    if (!entry) {
      errors.push(`Guide ${g.slug} references unknown featureId: ${g.featureId}`);
    } else {
      if (g.status !== entry.status) {
        errors.push(`Guide ${g.slug} status (${g.status}) differs from FEATURE_COVERAGE_MATRIX (${entry.status})`);
      }
      if (g.route !== entry.route) {
        errors.push(`Guide ${g.slug} route (${g.route}) differs from matrix (${entry.route})`);
      }
    }

    if (!routeExistsInApp(g.route)) {
      errors.push(`Guide ${g.slug} route does not resolve to an App Router page.tsx: ${g.route}`);
    }

    if (!g.quickGuide?.summary?.en?.trim() || !g.quickGuide?.summary?.hi?.trim()) {
      errors.push(`Guide ${g.slug} missing quickGuide en/hi summary`);
    }
    if (!Array.isArray(g.steps) || g.steps.length === 0) {
      errors.push(`Guide ${g.slug} has zero tutorial steps`);
    }
    if (!g.tutorialVersion?.trim()) {
      errors.push(`Guide ${g.slug} missing tutorialVersion`);
    }

    for (const step of g.steps) {
      if (!step.title?.en?.trim() || !step.title?.hi?.trim()) {
        errors.push(`Guide ${g.slug} step ${step.id} missing en/hi title`);
      }
      if (step.screenshot?.src) {
        const shotPath = path.join(PUBLIC_ROOT, step.screenshot.src.replace(/^\/+/, ""));
        if (!fs.existsSync(shotPath)) {
          errors.push(`Guide ${g.slug} step ${step.id} references missing screenshot: ${step.screenshot.src}`);
        }
        for (const ann of step.screenshot.annotations || []) {
          if (ann.xPct < 0 || ann.xPct > 100 || ann.yPct < 0 || ann.yPct > 100) {
            errors.push(`Guide ${g.slug} annotation ${ann.id} has out-of-bounds coordinates (${ann.xPct}, ${ann.yPct})`);
          }
        }
      }
    }

    for (const fid of g.relatedFaqIds || []) {
      if (!faqIdSet.has(fid)) errors.push(`Guide ${g.slug} references missing FAQ id: ${fid}`);
    }
    for (const aslug of g.relatedArticleSlugs || []) {
      if (!articleSlugSet.has(aslug)) errors.push(`Guide ${g.slug} references unpublished/missing article: ${aslug}`);
    }
    for (const tid of g.importantTerms || []) {
      if (!glossaryIdSet.has(tid)) errors.push(`Guide ${g.slug} references missing glossary term: ${tid}`);
    }
  }

  for (const id of matrixIds) {
    if (!coveredFeatureIds.has(id)) {
      errors.push(`FEATURE_COVERAGE_MATRIX entry '${id}' has no guide in FEATURE_GUIDES`);
    }
  }

  // 5. Cross-check published article links & FAQs
  for (const faq of faqs) {
    if (faq.relatedGuideSlug && !guideSlugSet.has(faq.relatedGuideSlug)) {
      errors.push(`FAQ ${faq.id} references missing guide slug: ${faq.relatedGuideSlug}`);
    }
    if (!faq.question.kn) warnings.push(`FAQ ${faq.id} missing kn question (falls back to en)`);
  }
  for (const art of publishedArticles) {
    for (const gs of art.relatedGuideSlugs || []) {
      if (!guideSlugSet.has(gs)) errors.push(`Article ${art.slug} references missing guide: ${gs}`);
    }
    for (const fid of art.relatedFaqIds || []) {
      if (!faqIdSet.has(fid)) errors.push(`Article ${art.slug} references missing FAQ: ${fid}`);
    }
    for (const tid of art.importantTerms || []) {
      if (!glossaryIdSet.has(tid)) errors.push(`Article ${art.slug} references missing glossary term: ${tid}`);
    }
  }

  // 6. Client Draft Isolation Check
  const allSrcFiles = collectFiles(SRC_ROOT).filter((f) => /\.(ts|tsx)$/.test(f));
  for (const file of allSrcFiles) {
    if (file.endsWith("articles-drafts.server.ts")) continue;
    const raw = fs.readFileSync(file, "utf8");
    const isBlogsSlugPage = file.endsWith(path.join("learn", "blogs", "[slug]", "page.tsx"));
    if (/(from|import)\s+["'][^"']*articles-drafts\.server["']/.test(raw) && !isBlogsSlugPage) {
      errors.push(`Forbidden import of articles-drafts.server in ${path.relative(SRC_ROOT, file)}`);
    }
    if (/^\s*["']use client["']/.test(raw) && raw.includes("DRAFT_ARTICLES")) {
      errors.push(`Client file ${path.relative(SRC_ROOT, file)} references DRAFT_ARTICLES`);
    }
  }

  // 7. Search exclusion check for drafts
  for (const draft of draftArticles) {
    const matches = kbIndex.searchKnowledgeHub(draft.slug, "all");
    if (matches.some((m) => m.href.includes(draft.slug))) {
      errors.push(`Draft article ${draft.slug} leaked into searchKnowledgeHub`);
    }
  }

  console.log("=== KisaanBuddy Knowledge Hub Validation Summary ===");
  console.log(`Matrix features: ${matrixIds.size} | Guides: ${guides.length}`);
  console.log(`FAQs: ${faqs.length} | Glossary terms: ${glossary.length}`);
  console.log(`Published articles: ${publishedArticles.length} | Draft articles: ${draftArticles.length}`);
  console.log(`Learning pathways: ${pathways.length} | Warnings (kn fallback): ${warnings.length}`);

  if (errors.length > 0) {
    console.error("\nFAILED with errors:");
    for (const err of errors) console.error(` - ${err}`);
    process.exit(1);
  }
  console.log("ALL KNOWLEDGE HUB CONTENT VALIDATION CHECKS PASSED.");
}

main();
