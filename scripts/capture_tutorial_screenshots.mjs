import fs from "node:fs";
import path from "node:path";
import { chromium } from "../frontend-next/node_modules/@playwright/test/index.mjs";

const BASE_URL = "http://localhost:3000";
const OUT_DIR = path.resolve("frontend-next/public/images/learn/tutorials");
const TMP_DIR = path.resolve(".tmp_tutorial_shots");

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

const TARGETS = [
  { name: "mandi-live-prices", route: "/mandi" },
  { name: "weather-forecast", route: "/crop-predictor", scrollY: 160 },
  { name: "marketplace-catalog", route: "/marketplace" },
  { name: "worker-connect-jobs", route: "/worker-connect" },
  { name: "worker-connect-portal", route: "/worker-connect?tab=worker_portal", scrollY: 420 },
  { name: "schemes-finder", route: "/schemes" },
  { name: "khet-diary-ledger", route: "/khet-diary" },
  { name: "soil-health-calculator", route: "/soil-health", scrollY: 420 },
  { name: "satellite-map", route: "/satellite" },
  { name: "crop-doctor-upload", route: "/disease" },
  { name: "crop-recommendation-form", route: "/crop-predictor", scrollY: 420 },
  { name: "ai-advisor-chat", route: "/chatbot" },
  { name: "account-login", route: "/login", waitForInput: true },
  { name: "soil-monitor-hardware", route: "/soil-monitor" },
];

async function main() {
  const filterArg = process.argv[2]?.trim();
  const list = filterArg ? TARGETS.filter((t) => t.name === filterArg) : TARGETS;

  const browser = await chromium.launch({
    executablePath: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    headless: true,
  });

  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
  });

  await context.addInitScript(() => {
    try {
      window.sessionStorage.setItem("kisaanbuddy_session_lang", "en");
      window.sessionStorage.setItem("kisaanbuddy_announcement_seen_v2", "1");
      window.sessionStorage.setItem("kisaanbuddy_mobile_services_seen_v3", "true");
      window.localStorage.setItem("kisaanbuddy_announcement_seen", "true");
    } catch {}
  });

  for (const target of list) {
    const page = await context.newPage();
    const url = `${BASE_URL}${target.route}`;
    try {
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 20000 });
      if (target.waitForInput) {
        await page.getByText(/Verifying secure session/i).waitFor({ state: "detached", timeout: 12000 }).catch(() => {});
        await page.locator("input").first().waitFor({ state: "visible", timeout: 12000 }).catch(() => {});
      }
      if (target.scrollY) {
        await page.waitForTimeout(800);
        await page.evaluate((y) => window.scrollTo(0, y), target.scrollY);
      }
      await page.waitForTimeout(1000);

      const dialog = page.locator('[role="dialog"]').first();
      if (await dialog.isVisible().catch(() => false)) {
        const dismissBtn = dialog.getByRole("button", { name: /Continue Exploring Website|Close|Skip/i }).first();
        if (await dismissBtn.isVisible().catch(() => false)) {
          await dismissBtn.click().catch(() => {});
          await page.waitForTimeout(300);
        }
      }

      const outPng = path.join(TMP_DIR, `${target.name}.png`);
      await page.screenshot({ path: outPng, fullPage: false });
      console.log(`Captured ${target.name} (${page.url()}) -> ${outPng}`);
    } catch (err) {
      console.error(`Failed ${target.name}:`, err.message);
    } finally {
      await page.close();
    }
  }

  await browser.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
