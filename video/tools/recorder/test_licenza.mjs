import { chromium } from 'playwright';
const browser = await chromium.launch();
const pages = [['/licenza.html','it','Licenza AGPLv3.'], ['/en/license.html','en','AGPLv3 licence.'], ['/fr/licence.html','fr','Licence AGPLv3.'], ['/es/licencia.html','es','Licencia AGPLv3.']];
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 } });
const page = await ctx.newPage();
const errs = [], bad = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
const out = {};
for (const [path, lang, h1] of pages) {
  await page.goto('http://127.0.0.1:8099' + path, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  out[lang] = await page.evaluate(() => {
    const nav = [...document.querySelectorAll('#navLinks a')].map(a => ({ t: a.textContent.trim(), href: a.getAttribute('href'), cur: a.getAttribute('aria-current') }));
    const ft = [...document.querySelectorAll('.footer-col a')].map(a => a.textContent.trim());
    const bc = document.querySelector('.breadcrumb')?.innerText.replace(/\s+/g, ' ');
    return { lang: document.documentElement.lang, h1: document.querySelector('h1')?.textContent, nav, ftHasLic: ft.includes('Licence') || ft.includes('Licencia') || ft.includes('Licenza'), bc,
      jsonld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => JSON.parse(s.textContent)['@type']) };
  }).catch(e => ({ err: String(e) }));
  out[lang].h1expected = h1;
}
// width checks on FR and ES and IT home+license
const widths = [1001, 1024, 1100, 1200, 1400];
const navChecks = {};
for (const url of ['/licenza.html', '/fr/licence.html', '/es/licencia.html', '/en/license.html', '/fr/index.html', '/es/index.html']) {
  navChecks[url] = {};
  for (const w of widths) {
    await page.setViewportSize({ width: w, height: 900 });
    await page.goto('http://127.0.0.1:8099' + url, { waitUntil: 'load' });
    await page.waitForTimeout(150);
    navChecks[url][w] = await page.evaluate(() => {
      const links = [...document.querySelectorAll('#navLinks a')];
      const ys = links.map(a => Math.round(a.getBoundingClientRect().top));
      const nl = document.querySelector('#navLinks').getBoundingClientRect();
      const right = document.querySelector('.nav-right').getBoundingClientRect();
      return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, rows: new Set(ys).size, gap: Math.round(right.left - nl.right), lastR: Math.round(links[links.length-1].getBoundingClientRect().right), lsLeft: Math.round(right.left), toggleVisible: getComputedStyle(document.querySelector('.nav-toggle')).display !== 'none' };
    });
  }
}
await page.setViewportSize({ width: 1400, height: 950 });
await page.goto('http://127.0.0.1:8099/licenza.html', { waitUntil: 'load' });
await page.waitForTimeout(600);
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/licenza_it.png', fullPage: true });
await page.goto('http://127.0.0.1:8099/fr/licence.html', { waitUntil: 'load' });
await page.waitForTimeout(600);
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/licence_fr.png', fullPage: true });
await page.setViewportSize({ width: 390, height: 844 });
await page.goto('http://127.0.0.1:8099/es/licencia.html', { waitUntil: 'load' });
await page.waitForTimeout(400);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
// open mobile menu
await page.locator('.nav-toggle').click();
await page.waitForTimeout(300);
const mobMenu = await page.evaluate(() => ({ open: document.querySelector('.nav-toggle').getAttribute('aria-expanded'), items: [...document.querySelectorAll('#navLinks a')].filter(a => a.offsetParent).map(a => a.textContent.trim()) }));
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/licencia_es_mobile.png', fullPage: false });
console.log(JSON.stringify({ out, navChecks, mob, mobMenu, bad, errs }, null, 1));
await browser.close();
