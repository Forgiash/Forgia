import { chromium } from 'playwright';
const url = process.argv[2] || 'http://127.0.0.1:8099/video.html';
const live = process.argv[3] === 'live';
const browser = await chromium.launch(live ? { args: ['--host-resolver-rules=MAP forgiash.com 185.199.108.153'] } : {});
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
const errs = [], bad = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
await page.goto(url, { waitUntil: 'load' });
await page.waitForTimeout(1800);
const info = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => {
  const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select');
  return { id: v.id, select: s.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(','), dur: Math.round(v.duration || 0) };
}));
const lds = await page.evaluate(() => [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => { try { const j = JSON.parse(s.textContent); return j['@type'] === 'VideoObject' ? j.name : null; } catch (e) { return null; } }).filter(Boolean));
// ep07: switch to Spanish, mute, play ~15s, read cue
await page.waitForFunction(() => document.getElementById('ep07Video').readyState >= 1, null, { timeout: 15000 });
await page.evaluate(() => {
  const s = document.getElementById('ep07Subs'); s.value = 'es'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep07Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
  v.play().catch(() => {});
});
await page.waitForTimeout(15000);
const info5 = await page.evaluate(() => {
  const v = document.getElementById('ep07Video'); v.pause();
  return { t: Math.round(v.currentTime * 10) / 10, dur: v.duration, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep07').screenshot({ path: 'C:/odoo/forgia/video/_work/video_page5_ep07.png' });
const base = url.replace(/\/[^/]*$/, '');
await page.goto(base + (live ? '/fr/videos.html?cb=' + Date.now() : '/fr/videos.html'), { waitUntil: 'load' });
await page.waitForTimeout(1500);
const fr = await page.evaluate(() => ({ head: document.querySelector('#ep07 h2')?.textContent, desc: document.querySelector('#ep07 .video-ep-desc')?.textContent?.slice(0, 110), sels: [...document.querySelectorAll('.video-sub-select')].map(s => s.value).join(','), active: [...document.querySelectorAll('.video-wrap video')].map(v => v.id + ':' + [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language).join('')).join(' | '), tag: document.querySelector('#prossimi .video-tag')?.textContent || null, upcoming: !!document.querySelector('#prossimi') }));
await page.setViewportSize({ width: 390, height: 844 });
await page.waitForTimeout(500);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
console.log(JSON.stringify({ info, lds, info5, fr, mob, bad, errs }, null, 1));
await browser.close();



