// Run manually in a clean Playwright installation. No accounts, form entries or orders.
const assert = require('node:assert/strict');
const { chromium, devices } = require('playwright');
const source = require('./home-navigation-r9.json').html.replace(/\r/g, '').trim();
const site = 'https://www.salus.solutions/';
async function check(browser, width, address) {
  const phone = width === 390;
  const page = await browser.newPage({
    ...(phone ? devices['iPhone 13'] : {}),
    viewport: { width, height: 920 }, screen: { width, height: 920 },
    deviceScaleFactor: 1, serviceWorkers: 'block'
  });
  try {
    const res = await page.goto(site + address, { waitUntil: 'domcontentloaded' });
    assert.equal(res.status(), 200);
    assert.ok((await res.text()).replace(/\r/g, '').includes(source), 'Check the published revision');
    await page.locator('#ssChoose').waitFor({ state: 'attached' });
    await page.locator('.salusReadButton').waitFor({ state: 'attached' });
    const menu = page.locator('header button.more:visible');
    await menu.click();
    await page.locator('.menuLinks a[href="/cart-page"]:visible').waitFor();
    const input = page.locator('.menu input:visible');
    if (!phone) {
      await input.fill('Search site');
      await page.locator('.menuLinks a[href="/search"]:visible').waitFor();
      assert.equal(await page.locator('.rail:visible').count(), 0);
    }
    await input.press('Escape');
    assert.equal(await menu.getAttribute('aria-expanded'), 'false');
    assert.ok(await menu.evaluate(e => e.matches(':focus')));
    assert.equal(await page.locator('link[rel="canonical"]').evaluate(e => e.href), site);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    if (!phone) await menu.click();
    await page.locator('a[href="/search"]:visible').click();
    await page.waitForURL(site + 'search');
    await page.locator('input:visible').first().waitFor();
    console.log('Verified', width, site + address);
  } finally {
    await page.close();
  }
}
(async () => {
  const browser = await chromium.launch(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {});
  try {
    for (const width of [390, 1366]) {
      await Promise.all(['', 'home'].map(address => check(browser, width, address)));
    }
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
