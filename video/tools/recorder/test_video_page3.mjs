import { chromium } from 'playwright';
const url = process.argv[2] || 'http://127.0.0.1:8099/video.html';
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
const bad = [];
page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
await page.goto(url, { waitUntil: 'load' });
await page.waitForTimeout(1800);
const info = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => {
  const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select');
  return { id: v.id, select: s.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(','), w: Math.round(w.getBoundingClientRect().width), ready: v.readyState, dur: Math.round(v.duration || 0) };
}));
// ep03: switch to Spanish, mute, play ~11.5s, read cue
await page.evaluate(() => {
  const s = document.getElementById('ep03Subs'); s.value = 'es'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep03Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
  v.play().catch(() => {});
});
await page.waitForTimeout(11500);
const info3 = await page.evaluate(() => {
  const v = document.getElementById('ep03Video'); v.pause();
  return { t: v.currentTime, dur: v.duration, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep03').screenshot({ path: 'C:/odoo/forgia/video/_work/video_page3_ep03.png' });
// also check FR page
await page.goto('http://127.0.0.1:8099/fr/videos.html', { waitUntil: 'load' });
await page.waitForTimeout(1200);
const fr = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => { const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select'); return { id: v.id, select: s.value, active: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language).join(',') }; }));
const frHead = await page.evaluate(() => ({ lang: document.documentElement.lang, h2: document.querySelector('#ep03 h2')?.textContent, desc: document.querySelector('#ep03 .video-ep-desc')?.textContent?.slice(0, 90), tag: document.querySelector('#prossimi .video-tag')?.textContent }));
await page.setViewportSize({ width: 390, height: 844 });
await page.waitForTimeout(500);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
console.log(JSON.stringify({ info, info3, fr, frHead, mob, bad, errs }, null, 1));
await browser.close();
