/**
 * KisaanBuddy Mobile UI Verification Suite
 * Automated Playwright test verifying mobile header hitboxes, copy, CTAs, bottom nav, and responsiveness.
 *
 * Execution:
 *   npm run test:mobile
 *   or: node scripts/verify-mobile-ui.mjs
 */

import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const BASE_URL = process.env.TEST_URL || 'http://localhost:3000';
const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const REPO_SCREENSHOT_DIR = path.join(PROJECT_ROOT, 'screenshots');
const PUBLIC_SCREENSHOT_DIR = path.resolve(__dirname, '..', 'public', 'screenshots');

// Ensure output directories exist
for (const dir of [REPO_SCREENSHOT_DIR, PUBLIC_SCREENSHOT_DIR]) {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
}

// Locate Chrome or Chromium
function getChromePath() {
  const possiblePaths = [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    process.env.CHROME_PATH
  ].filter(Boolean);

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) return p;
  }
  return undefined; // Fall back to Playwright bundled chromium
}

const VIEWPORTS = [
  { name: 'mobile-320px', width: 320, height: 600, isMobile: true },
  { name: 'mobile-360px', width: 360, height: 740, isMobile: true },
  { name: 'mobile-375px', width: 375, height: 667, isMobile: true },
  { name: 'mobile-390px', width: 390, height: 844, isMobile: true },
  { name: 'mobile-414px', width: 414, height: 896, isMobile: true },
  { name: 'mobile-430px', width: 430, height: 932, isMobile: true },
  { name: 'desktop-1366px', width: 1366, height: 768, isMobile: false },
  { name: 'desktop-1440px', width: 1440, height: 900, isMobile: false }
];

async function setupSession(page) {
  await page.addInitScript(() => {
    sessionStorage.setItem('kisaanbuddy_session_confirmed', 'true');
    sessionStorage.setItem('kisaanbuddy_session_lang', 'en');
    sessionStorage.setItem('kisaanbuddy_whatsapp_brand_announcement_seen', 'true');
  });
}

async function runVerification() {
  console.log(`\n======================================================`);
  console.log(`RUNNING KISAANBUDDY MOBILE UI VERIFICATION SUITE`);
  console.log(`Target URL: ${BASE_URL}`);
  console.log(`======================================================\n`);

  const executablePath = getChromePath();
  const launchOptions = { headless: true };
  if (executablePath) {
    launchOptions.executablePath = executablePath;
  }

  const browser = await chromium.launch(launchOptions);
  let allPassed = true;
  const results = [];

  // 1. Viewport & Geometry Verification
  console.log(`--- 1. Testing Viewports & Responsive Geometry ---`);
  for (const vp of VIEWPORTS) {
    const context = await browser.newContext({
      viewport: { width: vp.width, height: vp.height },
      deviceScaleFactor: 1
    });
    const page = await context.newPage();
    await setupSession(page);
    await page.goto(BASE_URL, { waitUntil: 'domcontentloaded', timeout: 15000 });
    await page.waitForTimeout(600);

    // Save screenshots to both repository folder and public folder
    const filename = `${vp.name}.png`;
    const repoPath = path.join(REPO_SCREENSHOT_DIR, filename);
    const pubPath = path.join(PUBLIC_SCREENSHOT_DIR, filename);

    await page.screenshot({ path: repoPath, fullPage: false });
    fs.copyFileSync(repoPath, pubPath);

    // Check overflow and layout
    const check = await page.evaluate((vpWidth) => {
      const docWidth = document.documentElement.scrollWidth;
      const profile = document.querySelector('.global-header-mobile a[aria-label="Account profile"]');
      let profileRight = 0;
      let profileClipped = false;
      if (profile) {
        const rect = profile.getBoundingClientRect();
        profileRight = rect.right;
        profileClipped = rect.right > vpWidth;
      }
      return {
        docWidth,
        hasOverflow: docWidth > vpWidth,
        profileRight,
        profileClipped
      };
    }, vp.width);

    const vpPassed = !check.hasOverflow && !check.profileClipped;
    if (!vpPassed) allPassed = false;

    console.log(`  [${vpPassed ? 'PASS' : 'FAIL'}] ${vp.name} (${vp.width}x${vp.height}): Overflow=${check.hasOverflow}, ProfileClipped=${check.profileClipped}`);
    results.push({ test: `Viewport: ${vp.name}`, passed: vpPassed });
    await context.close();
  }

  // 2. Interactive Components & Hitboxes
  console.log(`\n--- 2. Testing Header Touch Hitboxes & Components (375px) ---`);
  {
    const context = await browser.newContext({ viewport: { width: 375, height: 667 } });
    const page = await context.newPage();
    await setupSession(page);
    await page.goto(BASE_URL, { waitUntil: 'domcontentloaded', timeout: 15000 });
    await page.waitForTimeout(600);

    // Measure Header Hitboxes
    const hitboxes = await page.evaluate(() => {
      const menu = document.querySelector('.global-header-mobile button[aria-label*="menu"]');
      const lang = document.querySelector('.global-header-mobile button[aria-label*="Select language"]');
      const notif = document.querySelector('.global-header-mobile button[aria-label*="Notifications"]');
      const profile = document.querySelector('.global-header-mobile a[aria-label*="profile"]');

      return {
        menu: menu ? { w: menu.getBoundingClientRect().width, h: menu.getBoundingClientRect().height } : null,
        lang: lang ? { w: lang.getBoundingClientRect().width, h: lang.getBoundingClientRect().height } : null,
        notif: notif ? { w: notif.getBoundingClientRect().width, h: notif.getBoundingClientRect().height } : null,
        profile: profile ? { w: profile.getBoundingClientRect().width, h: profile.getBoundingClientRect().height } : null
      };
    });

    const menuHitboxOk = hitboxes.menu && hitboxes.menu.w >= 36 && hitboxes.menu.h >= 36;
    const notifHitboxOk = hitboxes.notif && hitboxes.notif.w >= 36 && hitboxes.notif.h >= 36;
    const profileHitboxOk = hitboxes.profile && hitboxes.profile.w >= 36 && hitboxes.profile.h >= 36;
    const langHitboxOk = hitboxes.lang && hitboxes.lang.h >= 36;

    console.log(`  [${menuHitboxOk ? 'PASS' : 'FAIL'}] Hamburger Menu Hitbox: ${hitboxes.menu?.w.toFixed(1)}x${hitboxes.menu?.h.toFixed(1)}px (>= 36px)`);
    console.log(`  [${notifHitboxOk ? 'PASS' : 'FAIL'}] Notification Bell Hitbox: ${hitboxes.notif?.w.toFixed(1)}x${hitboxes.notif?.h.toFixed(1)}px (>= 36px)`);
    console.log(`  [${profileHitboxOk ? 'PASS' : 'FAIL'}] Profile Avatar Hitbox: ${hitboxes.profile?.w.toFixed(1)}x${hitboxes.profile?.h.toFixed(1)}px (>= 36px)`);
    console.log(`  [${langHitboxOk ? 'PASS' : 'FAIL'}] Language Pill Hitbox: Height=${hitboxes.lang?.h.toFixed(1)}px (>= 36px)`);

    const hitboxesPass = menuHitboxOk && notifHitboxOk && profileHitboxOk && langHitboxOk;
    if (!hitboxesPass) allPassed = false;
    results.push({ test: 'Header Interactive Hitboxes', passed: hitboxesPass });

    // 3. Hero Copy & CTA Hierarchy
    console.log(`\n--- 3. Testing Hero Copy & CTA Hierarchy ---`);
    const h1Text = (await page.locator('h1').innerText()).replace(/\s+/g, ' ');
    const pText = (await page.locator('section p').first().innerText()).replace(/\s+/g, ' ');

    const h1Valid = h1Text.includes('Smarter') && h1Text.includes('Farming');
    const pValid = pText.includes('Get crop advice, weather updates and mandi prices');

    console.log(`  [${h1Valid ? 'PASS' : 'FAIL'}] Hero Heading: "${h1Text}"`);
    console.log(`  [${pValid ? 'PASS' : 'FAIL'}] Hero Subtitle: "${pText}"`);

    const primaryCta = page.locator('a[href="/chatbot"]').first();
    const primaryCtaText = (await primaryCta.innerText()).trim();
    const primaryCtaValid = primaryCtaText.includes('Talk to KisaanBuddy') || primaryCtaText.includes('KisaanBuddy');

    const voiceBtn = page.locator('button[aria-label*="बोलकर पूछें"]').first();
    const voiceBtnVisible = await voiceBtn.isVisible();

    const tertiaryCta = page.locator('a[href="#capabilities"]').first();
    const tertiaryCtaValid = await tertiaryCta.isVisible();

    console.log(`  [${primaryCtaValid ? 'PASS' : 'FAIL'}] Primary CTA: "${primaryCtaText}" -> /chatbot`);
    console.log(`  [${voiceBtnVisible ? 'PASS' : 'FAIL'}] Secondary CTA (Voice): Visible`);
    console.log(`  [${tertiaryCtaValid ? 'PASS' : 'FAIL'}] Tertiary CTA (Explore): Visible -> #capabilities`);

    const ctaPass = h1Valid && pValid && primaryCtaValid && voiceBtnVisible && tertiaryCtaValid;
    if (!ctaPass) allPassed = false;
    results.push({ test: 'Hero Copy & CTA Hierarchy', passed: ctaPass });

    // 4. WhatsApp Floating Button Position
    console.log(`\n--- 4. Testing WhatsApp Floating Button ---`);
    const waLink = page.locator('div.fixed a[aria-label*="WhatsApp"]').first();
    const waHref = await waLink.getAttribute('href');
    const waBox = await waLink.boundingBox();
    const navBox = await page.locator('nav[aria-label="Primary mobile navigation"]').boundingBox();

    const waHrefValid = waHref && waHref.includes('wa.me/916209856252');
    const waClearsNav = waBox && navBox && (waBox.y + waBox.height <= navBox.y);

    console.log(`  [${waHrefValid ? 'PASS' : 'FAIL'}] WhatsApp Href: ${waHref}`);
    console.log(`  [${waClearsNav ? 'PASS' : 'FAIL'}] WhatsApp Clears Bottom Nav: ButtonBottom=${Math.round(waBox?.y + waBox?.height)}px <= NavTop=${Math.round(navBox?.y)}px`);

    const waPass = waHrefValid && waClearsNav;
    if (!waPass) allPassed = false;
    results.push({ test: 'WhatsApp Floating Action', passed: waPass });

    // 5. Bottom Navigation & Readability
    console.log(`\n--- 5. Testing Bottom Navigation Typography & Readability ---`);
    const navItems = await page.$$eval('nav[aria-label="Primary mobile navigation"] a', items => {
      return items.map(el => {
        const textSpan = el.querySelector('span:last-child');
        const style = window.getComputedStyle(textSpan);
        return {
          href: el.getAttribute('href'),
          text: textSpan ? textSpan.innerText.trim() : '',
          fontSize: style.fontSize
        };
      });
    });

    console.log(`  Found ${navItems.length} bottom navigation destinations:`);
    let navFontOk = true;
    for (const item of navItems) {
      const px = parseFloat(item.fontSize);
      const isOk = px >= 10;
      if (!isOk) navFontOk = false;
      console.log(`    - [${isOk ? 'OK' : 'WARN'}] ${item.text} (${item.href}): Font size = ${item.fontSize} (>= 10px)`);
    }

    const navPass = navItems.length === 5 && navFontOk;
    if (!navPass) allPassed = false;
    results.push({ test: 'Bottom Navigation Labels (>= 10px)', passed: navPass });

    // 6. Language Toggle (English <-> Kannada)
    console.log(`\n--- 6. Testing Language Toggle (English <-> Kannada) ---`);
    const langBtn = page.locator('.global-header-mobile button[aria-label="Select language"]');
    await langBtn.click();
    await page.waitForTimeout(500);

    const knBtn = page.locator('div.fixed.bottom-0 button:has-text("ಕನ್ನಡ")').first();
    await knBtn.click();
    await page.waitForTimeout(800);

    const h1Kn = (await page.locator('h1').innerText()).replace(/\s+/g, ' ');
    const knValid = h1Kn.includes('ಬುದ್ಧಿವಂತ') && h1Kn.includes('ಆರಂಭ');

    await langBtn.click();
    await page.waitForTimeout(500);
    const enBtn = page.locator('div.fixed.bottom-0 button:has-text("English")').first();
    await enBtn.click();
    await page.waitForTimeout(800);

    const h1En = (await page.locator('h1').innerText()).replace(/\s+/g, ' ');
    const enValid = h1En.includes('Smarter') && h1En.includes('Farming');

    console.log(`  [${knValid ? 'PASS' : 'FAIL'}] Kannada H1 Applied: "${h1Kn}"`);
    console.log(`  [${enValid ? 'PASS' : 'FAIL'}] English H1 Restored: "${h1En}"`);

    const langPass = knValid && enValid;
    if (!langPass) allPassed = false;
    results.push({ test: 'Multilingual Dynamic Switching', passed: langPass });

    await context.close();
  }

  await browser.close();

  console.log(`\n======================================================`);
  console.log(`SUMMARY: ${allPassed ? 'ALL TESTS PASSED (100%)' : 'SOME TESTS FAILED'}`);
  console.log(`Screenshots saved to:`);
  console.log(`  - ${REPO_SCREENSHOT_DIR}`);
  console.log(`  - ${PUBLIC_SCREENSHOT_DIR}`);
  console.log(`======================================================\n`);

  if (!allPassed) {
    process.exit(1);
  }
}

runVerification().catch(err => {
  console.error("Verification failed with error:", err);
  process.exit(1);
});
