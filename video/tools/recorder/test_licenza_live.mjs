import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--host-resolver-rules=MAP forgiash.com 185.199.108.153'] });
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 } });
const page = await ctx.newPage();
const errs = [], bad = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
const cb = Date.now();
const urls = ['https://forgiash.com/licenza.html', 'https://forgiash.com/en/license.html', 'https://forgiash.com/fr/licence.html', 'https://forgiash.com/es/licencia.html'];
const res = {};
for (const u of urls) {
  await page.goto(u + '?cb=' + cb, { waitUntil: 'load' });
  await page.waitForTimeout(400);
  res[u.split('/').pop()] = await page.evaluate(() => ({
    title: document.title,
    h1: document.querySelector('h1')?.textContent,
    nav: [...document.querySelectorAll('#navLinks a')].map(a => a.textContent.trim()),
    active: document.querySelector('#navLinks a[aria-current="page"]')?.textContent.trim(),
    lead: document.querySelector('.page-hero p')?.textContent.slice(0, 80),
    cards: [...document.querySelectorAll('.card h3')].map(h => h.textContent),
    licHref: document.querySelector('.page-hero .btn-primary')?.getAttribute('href'),
    hasDataEn: document.documentElement.outerHTML.includes('data-en'),
  }));
}
// click path from home: Licenza link at the end of menu
await page.goto('https://forgiash.com/?cb=' + cb, { waitUntil: 'load' });
await page.waitForTimeout(500);
await page.locator('#navLinks a').last().click();
await page.waitForLoadState('load');
const clicked = { url: page.url(), h1: await page.locator('h1').textContent(), active: await page.locator('#navLinks a[aria-current="page"]').textContent() };
// FR home menu check and footer link present
await page.goto('https://forgiash.com/fr/?cb=' + cb, { waitUntil: 'load' });
const frHomeNav = await page.evaluate(() => ({ nav: [...document.querySelectorAll('#navLinks a')].map(a => a.textContent.trim() + '→' + a.getAttribute('href')), foot: [...document.querySelectorAll('.footer-col a')].map(a => a.textContent.trim()).filter(t => /Licence/.test(t)) }));
// mobile check
await page.setViewportSize({ width: 390, height: 844 });
await page.goto('https://forgiash.com/es/licencia.html?cb=' + cb, { waitUntil: 'load' });
await page.waitForTimeout(400);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
console.log(JSON.stringify({ res, clicked, frHomeNav, mob, bad, errs }, null, 1));
await browser.close();
