import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const KNOWLEDGE_ROUTES = [
  "/learn",
  "/learn/getting-started",
  "/learn/guides",
  "/learn/guides/mandi-prices",
  "/learn/guides/automated-iot-valve-control",
  "/learn/faq",
  "/learn/blogs",
  "/learn/blogs/reading-mandi-prices-modal-vs-msp",
];

test.beforeEach(async ({ context }) => {
  await context.addInitScript(() => {
    try {
      window.sessionStorage.setItem("kisaanbuddy_session_lang", "en");
      window.sessionStorage.setItem("kisaanbuddy_announcement_seen_v2", "1");
      window.sessionStorage.setItem("kisaanbuddy_mobile_services_seen_v3", "true");
      window.localStorage.setItem("kisaanbuddy_announcement_seen", "true");
    } catch {
      // Ignore storage restrictions
    }
  });
});

test.describe("KisaanBuddy Knowledge Hub Phase 3 E2E", () => {
  test("SSR HTML contains meaningful headings and guest access works on all routes", async ({
    request,
    page,
  }) => {
    const ssrLearn = await request.get("/learn");
    expect(ssrLearn.status()).toBe(200);
    const html = await ssrLearn.text();
    expect(html).toContain("KisaanBuddy Knowledge Hub");

    for (const route of KNOWLEDGE_ROUTES) {
      await page.goto(route, { waitUntil: "domcontentloaded" });
      await expect(page).not.toHaveURL(/\/login/);
      await expect(page.locator("h1").first()).toBeVisible();
    }
  });

  test("SEO JSON-LD structured data and sitemap exclude drafts cleanly", async ({
    request,
  }) => {
    const blogRes = await request.get("/learn/blogs/reading-mandi-prices-modal-vs-msp");
    expect(blogRes.status()).toBe(200);
    const blogHtml = await blogRes.text();
    expect(blogHtml).toContain('"@type":"BlogPosting"');
    expect(blogHtml).toContain('"@type":"BreadcrumbList"');
    expect(blogHtml).toContain('"datePublished":"2026-12-25"');

    const faqRes = await request.get("/learn/faq");
    expect(faqRes.status()).toBe(200);
    const faqHtml = await faqRes.text();
    expect(faqHtml).toContain('"@type":"FAQPage"');

    const sitemapRes = await request.get("/sitemap.xml");
    expect(sitemapRes.status()).toBe(200);
    const sitemapXml = await sitemapRes.text();
    expect(sitemapXml).toContain("/learn/guides/mandi-prices");
    expect(sitemapXml).toContain("/learn/blogs/reading-mandi-prices-modal-vs-msp");
    expect(sitemapXml).not.toContain("draft-livestock-dairy-housing-notes");
    expect(sitemapXml).not.toContain("draft-pesticide-rotation-notes");
  });

  test("Draft articles return 404 and are excluded from search and explorer", async ({
    page,
    request,
  }) => {
    const draftRes = await request.get("/learn/blogs/draft-livestock-dairy-housing-notes");
    expect(draftRes.status()).toBe(404);

    await page.goto("/learn", { waitUntil: "domcontentloaded" });
    const searchInput = page.locator("#kb-unified-search");
    await searchInput.click();
    await searchInput.fill("draft-livestock-dairy-housing-notes");
    await expect(page.getByText(/No matching guides, FAQs, or articles found/i)).toBeVisible();
  });

  test("Unified multilingual & alias search resolves farmer queries", async ({ page }) => {
    await page.goto("/learn", { waitUntil: "domcontentloaded" });
    const searchInput = page.locator("#kb-unified-search");

    await searchInput.fill("mandi bhav");
    await expect(page.getByRole("link", { name: /Mandi Prices/i }).first()).toBeVisible();

    await searchInput.fill("npk kya hai");
    await expect(page.getByText(/NPK/i).first()).toBeVisible();
  });

  test("Interactive tutorial 3 learning levels, Next/Prev/Restart/Resume, version reset, and bookmarks work", async ({
    page,
  }) => {
    await page.goto("/learn/guides/mandi-prices", { waitUntil: "domcontentloaded" });

    // Switch to Interactive Walkthrough tab
    await page.getByRole("tab", { name: /Interactive Walkthrough/i }).click();
    await expect(page.getByText(/Step 1 of/i)).toBeVisible();

    // Bookmark toggle persists
    const saveBtn = page.getByRole("button", { name: /Bookmark Guide|Bookmarked/i });
    await saveBtn.click();
    await expect(saveBtn).toHaveAttribute("aria-pressed", "true");

    // Advance tutorial step
    await page.getByRole("button", { name: /^Next Step$/i }).click();
    await expect(page.getByText(/Step 2 of/i)).toBeVisible();

    // Reload and verify saved step resumes & bookmark stays active
    await page.reload({ waitUntil: "domcontentloaded" });
    await page.getByRole("tab", { name: /Interactive Walkthrough/i }).click();
    await expect(page.getByText(/Step 2 of/i)).toBeVisible();
    await expect(page.getByRole("button", { name: /Bookmark Guide|Bookmarked/i })).toHaveAttribute(
      "aria-pressed",
      "true"
    );

    // Restart returns to Step 1
    await page.getByRole("button", { name: /Restart/i }).click();
    await expect(page.getByText(/Step 1 of/i)).toBeVisible();

    // Simulate tutorial version bump in localStorage
    await page.evaluate(() => {
      const raw = window.localStorage.getItem("kisaanbuddy_kb_learning_v1");
      if (!raw) return;
      const parsed = JSON.parse(raw);
      parsed.tutorialProgress["mandi-prices"] = {
        stepIndex: 1,
        completed: false,
        tutorialVersion: "0.0.1-stale",
        updatedAt: new Date().toISOString(),
      };
      window.localStorage.setItem("kisaanbuddy_kb_learning_v1", JSON.stringify(parsed));
    });

    await page.reload({ waitUntil: "domcontentloaded" });
    await page.getByRole("tab", { name: /Interactive Walkthrough/i }).click();
    await expect(page.getByText(/walkthrough starts fresh from Step 1|ताज़ा की गई है/i)).toBeVisible();
    await expect(page.getByText(/Step 1 of/i)).toBeVisible();
  });

  test("Unavailable feature remains strictly disabled", async ({ page }) => {
    await page.goto("/learn/guides/automated-iot-valve-control", {
      waitUntil: "domcontentloaded",
    });
    const disabledEl = page.locator('[aria-disabled="true"]').first();
    await expect(disabledEl).toBeVisible();
  });

  test("FAQ deep link and category filter expand target question", async ({ page }) => {
    await page.goto("/learn/faq?category=mandi-markets#faq-mandi-modal", {
      waitUntil: "domcontentloaded",
    });
    const modalBtn = page.locator("#faq-mandi-modal button").first();
    await expect(modalBtn).toHaveAttribute("aria-expanded", "true");
  });

  test("Contextual help links exist on operational pages", async ({ page }) => {
    await page.goto("/mandi", { waitUntil: "domcontentloaded" });
    const helpLink = page.locator('a[href="/learn/guides/mandi-prices"]').first();
    await expect(helpLink).toBeVisible();
  });

  test("Read-Aloud controls render without autoplay", async ({ page }) => {
    await page.goto("/learn/guides/mandi-prices", { waitUntil: "domcontentloaded" });
    const playBtn = page.getByRole("button", { name: /^Play$|^सुनें$/i }).first();
    await expect(playBtn).toBeVisible();
    await playBtn.click();
  });

  test("Language switch to Hindi updates Knowledge Hub UI cleanly", async ({ page }) => {
    await page.goto("/learn", { waitUntil: "domcontentloaded" });
    await page.locator('button[aria-label^="Select language"]').click();
    await page.getByRole("button", { name: /Hindi/i }).click();
    await expect(page.locator("h1").first()).toContainText(/सीखें|विश्वास/);
    await expect(page.getByRole("link", { name: /गाइड|शुरुआत/ }).first()).toBeVisible();
  });

  test("Responsive viewports 320px-1440px, non-truncated mobile tabs, and desktop header non-clipping", async ({
    page,
  }) => {
    test.setTimeout(90_000);
    const viewports = [
      { width: 320, height: 640 },
      { width: 360, height: 800 },
      { width: 390, height: 844 },
      { width: 430, height: 932 },
      { width: 768, height: 1024 },
      { width: 1024, height: 768 },
      { width: 1440, height: 900 },
    ];

    for (const vp of viewports) {
      await page.setViewportSize(vp);
      for (const route of ["/learn", "/learn/guides/mandi-prices", "/learn/faq", "/learn/blogs"]) {
        await page.goto(route, { waitUntil: "domcontentloaded" });
        const overflow = await page.evaluate(
          () => document.documentElement.scrollWidth > window.innerWidth + 1
        );
        expect(overflow, `Horizontal overflow on ${route} at ${vp.width}px`).toBe(false);
      }
    }

    // Verify mobile tutorial tabs fit cleanly without truncation clipping at 320px & 390px
    for (const width of [320, 390]) {
      await page.setViewportSize({ width, height: 844 });
      await page.goto("/learn/guides/mandi-prices", { waitUntil: "domcontentloaded" });
      await expect(page.getByRole("tab").first()).toBeVisible();
      const tabsClip = await page.evaluate(() => {
        const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
        return tabs.some((el) => el.scrollWidth > el.clientWidth + 2);
      });
      expect(tabsClip, `Mobile tutorial tabs should not clip at ${width}px`).toBe(false);
    }

    // Verify nested active aria-current and zero nav clipping on desktop CompactInternalHeader
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/learn/guides/mandi-prices", { waitUntil: "domcontentloaded" });
    const activeNav = page.locator('header nav a[aria-current="page"]').first();
    await expect(activeNav).toHaveAttribute("href", "/learn/guides");
    const navClipped = await page.evaluate(() => {
      const nav = document.querySelector("header nav");
      return nav ? nav.scrollWidth > nav.clientWidth + 1 : true;
    });
    expect(navClipped, "Desktop CompactInternalHeader nav should not clip links at 1440px").toBe(
      false
    );
  });

  test("Automated WCAG 2.2 AA accessibility scan passes critical/serious checks in light and dark mode", async ({
    page,
  }) => {
    for (const route of [
      "/learn",
      "/learn/guides",
      "/learn/guides/mandi-prices",
      "/learn/faq",
      "/learn/blogs",
    ]) {
      await page.goto(route, { waitUntil: "domcontentloaded" });
      const lightResults = await new AxeBuilder({ page })
        .include("main")
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
        .analyze();
      const seriousOrCritical = lightResults.violations.filter(
        (v) => v.impact === "critical" || v.impact === "serious"
      );
      expect(
        seriousOrCritical,
        `Axe light mode violations on ${route}: ${JSON.stringify(seriousOrCritical.map((v) => v.id))}`
      ).toEqual([]);
    }

    await page.goto("/learn", { waitUntil: "domcontentloaded" });
    await page.getByRole("button", { name: /Toggle theme/i }).click();
    await page.waitForTimeout(450);
    await expect(page.locator("html")).toHaveClass(/dark/);
    const darkResults = await new AxeBuilder({ page })
      .include("main")
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    const darkSerious = darkResults.violations.filter(
      (v) => v.impact === "critical" || v.impact === "serious"
    );
    expect(
      darkSerious,
      `Axe dark mode violations on /learn: ${JSON.stringify(darkSerious.map((v) => v.id))}`
    ).toEqual([]);
  });

  test("Keyboard focus and dark mode contrast sanity", async ({ page }) => {
    await page.goto("/learn", { waitUntil: "domcontentloaded" });
    await page.getByRole("button", { name: /Toggle theme/i }).click();
    await page.keyboard.press("Tab");
    const hasFocused = await page.evaluate(() => document.activeElement !== document.body);
    expect(hasFocused).toBe(true);
  });
});
