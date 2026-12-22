import { chromium } from 'playwright';
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
await page.goto('http://127.0.0.1:8099/video.html', { waitUntil: 'load' });
await page.waitForTimeout(1200);
const info = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => {
  const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select');
  return { id: v.id, select: s && s.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(','), poster: v.poster.split('/').pop() };
}));
await page.evaluate(() => {
  const s = document.getElementById('ep08Subs'); s.value = 'it'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep08Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
  v.play().catch(() => {});
});
await page.waitForTimeout(17000);
const info2 = await page.evaluate(() => {
  const v = document.getElementById('ep08Video');
  return { t: v.currentTime, dur: v.duration, w: v.videoWidth, h: v.videoHeight, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep08').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep08.png' });
console.log(JSON.stringify({ ep08: info.find(x => x.id === 'ep08Video'), count: info.length, info2, errs }, null, 1));
await browser.close();
