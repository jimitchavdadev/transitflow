import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from '/home/zoro/Roger/Projects/All-Stack/Urban/civicos/frontend/node_modules/playwright/index.mjs';

const BASE_URL = process.env.E2E_WEB_URL || 'http://127.0.0.1:13104';
const OUT_DIR = path.resolve(process.cwd(), '../test-results');
fs.mkdirSync(OUT_DIR, { recursive: true });

const browser = await chromium.launch({
  executablePath: '/home/zoro/.cache/ms-playwright/chromium-1243/chrome-linux64/chrome',
  args: ['--no-sandbox', '--disable-gpu'],
});

const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
const consoleErrors = [];
const pageErrors = [];
page.on('console', (m) => {
  if (m.type() === 'error') consoleErrors.push(m.text());
});
page.on('pageerror', (e) => pageErrors.push(e.message));

try {
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });
  await page.getByRole('heading', { name: 'TransitFlow · Public Transport Optimizer' }).waitFor();
  await page.locator('article').first().waitFor();

  // 1. Telemetry ingestion -> crowding alert
  const busId = `BUS-E2E-${Date.now().toString().slice(-3)}`;
  await page.getByLabel('Vehicle ID').fill(busId);
  await page.getByLabel('Passengers').fill('58');
  await page.getByLabel('Schedule delay seconds').fill('90');
  await page.getByRole('button', { name: 'Ingest Vehicle Telemetry' }).click();
  await page.locator('[role="status"]', { hasText: busId }).waitFor();

  await page.reload({ waitUntil: 'networkidle' });
  await page.locator(`text=${busId}`).first().waitFor();

  // 2. Filter playback by route
  await page.getByLabel('Filter playback by route').selectOption('R-38');
  await page.waitForTimeout(200);
  await page.getByLabel('Filter playback by route').selectOption('');

  // 3. Disruption validation & publish + resolve
  await page.getByRole('button', { name: 'Publish Disruption Notice' }).click();
  await page.locator('[role="alert"]', { hasText: 'Disruption title and details are required' }).waitFor();

  const title = `E2E Signal Delay ${Date.now()}`;
  await page.getByLabel('Disruption title').fill(title);
  await page.getByLabel('Disruption details').fill('Automated E2E signal check');
  await page.getByRole('button', { name: 'Publish Disruption Notice' }).click();
  await page.locator(`text=${title}`).waitFor();

  await page.reload({ waitUntil: 'networkidle' });
  const row = page.locator('div', { hasText: title }).filter({ has: page.getByRole('button', { name: 'Resolve' }) }).last();
  await row.getByRole('button', { name: 'Resolve' }).click();
  await page.locator('[role="status"]', { hasText: 'resolved' }).waitFor();
  await page.reload({ waitUntil: 'networkidle' });
  assert.equal(await page.locator(`text=${title}`).count(), 0, 'Resolved disruption should not reappear');

  // 4. Responsive checks
  for (const vp of [
    { name: 'desktop', width: 1280, height: 800 },
    { name: 'tablet', width: 768, height: 1024 },
    { name: 'mobile', width: 375, height: 812 },
  ]) {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.waitForTimeout(150);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    assert.equal(overflow, false, `Horizontal overflow detected at ${vp.name} (${vp.width}px)`);
    await page.screenshot({ path: path.join(OUT_DIR, `transitflow-${vp.name}.png`), fullPage: true });
  }

  assert.deepEqual(consoleErrors, [], `Console errors: ${consoleErrors.join('; ')}`);
  assert.deepEqual(pageErrors, [], `Page errors: ${pageErrors.join('; ')}`);
  console.log('TRANSITFLOW E2E PASSED (desktop, tablet, mobile, persistence, validation, zero console errors)');
} finally {
  await browser.close();
}
