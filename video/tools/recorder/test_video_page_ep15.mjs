import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const errs = [];

const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
page.on('console', m => { if (m.type() === 'error') errs.push('it: ' + m.text()); });
page.on('pageerror', e => errs.push('it PAGEERROR ' + e.message));
await page.goto('http://127.0.0.1:8099/video.html', { waitUntil: 'load' });
await page.waitForTimeout(1200);
const info = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => {
  const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select');
  return { id: v.id, select: s && s.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(','), poster: v.poster.split('/').pop(), src: v.currentSrc.split('/').pop() };
}));
const ep15 = info.find(x => x.id === 'ep15Video');
await page.evaluate(() => {
  const s = document.getElementById('ep15Subs'); s.value = 'it'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep15Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
});
await page.waitForTimeout(400);
await page.evaluate(() => { const v = document.getElementById('ep15Video'); v.currentTime = 12.0; v.play().catch(() => {}); });
await page.waitForTimeout(1500);
const it = await page.evaluate(() => {
  const v = document.getElementById('ep15Video');
  return { t: v.currentTime, dur: v.duration, w: v.videoWidth, h: v.videoHeight, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep15').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep15.png' });
await ctx.close();

const ctx2 = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'fr-FR' });
const p2 = await ctx2.newPage();
const resp = [];
p2.on('response', r => { if (r.url().includes('ep15') && r.url().includes('.vtt')) resp.push(r.status() + ' ' + r.headers()['content-type'] + ' ' + r.url().split('/').pop()); });
p2.on('console', m => { if (m.type() === 'error') errs.push('fr: ' + m.text()); });
p2.on('pageerror', e => errs.push('fr PAGEERROR ' + e.message));
await p2.goto('http://127.0.0.1:8099/fr/videos.html', { waitUntil: 'load' });
await p2.waitForTimeout(1200);
await p2.evaluate(() => { const v = document.getElementById('ep15Video'); v.muted = true; v.scrollIntoView({ block: 'center' }); v.currentTime = 52.0; v.play().catch(() => {}); });
await p2.waitForTimeout(1800);
const fr = await p2.evaluate(() => {
  const v = document.getElementById('ep15Video');
  const h2 = document.querySelector('#ep15 h2')?.innerText;
  return { h2, poster: v.poster.split('/').pop(), t: v.currentTime, w: v.videoWidth, h: v.videoHeight,
    tracks: [...v.textTracks].map(t => ({ lang: t.language, mode: t.mode, cues: t.cues ? t.cues.length : null, active: t.activeCues ? [...t.activeCues].map(c => c.text) : null })) };
});
await p2.locator('#ep15').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep15_fr.png' });
await ctx2.close();

const ctx3 = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'es-ES' });
const p3 = await ctx3.newPage();
p3.on('console', m => { if (m.type() === 'error') errs.push('es: ' + m.text()); });
p3.on('pageerror', e => errs.push('es PAGEERROR ' + e.message));
await p3.goto('http://127.0.0.1:8099/es/videos.html', { waitUntil: 'load' });
await p3.waitForTimeout(1200);
const es = await p3.evaluate(() => {
  const v = document.getElementById('ep15Video');
  return { h2: document.querySelector('#ep15 h2')?.innerText, select: document.getElementById('ep15Subs')?.value, desc: document.querySelector('#ep15 .video-ep-desc')?.innerText.slice(0, 90),
    tracks: [...v.textTracks].map(t => t.language + ':' + t.mode) };
});
await ctx3.close();

const ctx4 = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'en-US' });
const p4 = await ctx4.newPage();
p4.on('console', m => { if (m.type() === 'error') errs.push('en: ' + m.text()); });
await p4.goto('http://127.0.0.1:8099/en/videos.html', { waitUntil: 'load' });
await p4.waitForTimeout(1200);
const en = await p4.evaluate(() => {
  const v = document.getElementById('ep15Video');
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent).join('\n');
  return { h2: document.querySelector('#ep15 h2')?.innerText, aria: v.getAttribute('aria-label'), select: document.getElementById('ep15Subs')?.value,
    ld15: /#ep15/.test(ld), dur: (ld.match(/PT1M54S/g) || []).length };
});
await ctx4.close();

await browser.close();
console.log(JSON.stringify({ count: info.length, ep15, it, fr, es, en, resp, errs }, null, 1));
