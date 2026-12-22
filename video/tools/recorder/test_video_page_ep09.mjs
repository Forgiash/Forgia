import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const errs = [];

// Italian page: all 9 players, Ep. 09 poster/source/tracks, subtitle menu works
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
const ep09 = info.find(x => x.id === 'ep09Video');
await page.evaluate(() => {
  const s = document.getElementById('ep09Subs'); s.value = 'it'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep09Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
});
await page.waitForTimeout(400);
await page.evaluate(() => { const v = document.getElementById('ep09Video'); v.currentTime = 9.5; v.play().catch(() => {}); });
await page.waitForTimeout(1500);
const it = await page.evaluate(() => {
  const v = document.getElementById('ep09Video');
  return { t: v.currentTime, dur: v.duration, w: v.videoWidth, h: v.videoHeight, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep09').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep09.png' });
await ctx.close();

// French page: Ep. 09 French subtitles selectable and fetched
const ctx2 = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'fr-FR' });
const p2 = await ctx2.newPage();
const resp = [];
p2.on('response', r => { if (r.url().includes('ep09') && r.url().includes('.vtt')) resp.push(r.status() + ' ' + r.headers()['content-type'] + ' ' + r.url().split('/').pop()); });
p2.on('console', m => { if (m.type() === 'error') errs.push('fr: ' + m.text()); });
p2.on('pageerror', e => errs.push('fr PAGEERROR ' + e.message));
await p2.goto('http://127.0.0.1:8099/fr/videos.html', { waitUntil: 'load' });
await p2.waitForTimeout(1200);
await p2.evaluate(() => { const v = document.getElementById('ep09Video'); v.muted = true; v.scrollIntoView({ block: 'center' }); v.currentTime = 9.5; v.play().catch(() => {}); });
await p2.waitForTimeout(1800);
const fr = await p2.evaluate(() => {
  const v = document.getElementById('ep09Video');
  const h2 = document.querySelector('#ep09 h2')?.innerText;
  return { h2, poster: v.poster.split('/').pop(), t: v.currentTime, w: v.videoWidth, h: v.videoHeight,
    tracks: [...v.textTracks].map(t => ({ lang: t.language, mode: t.mode, cues: t.cues ? t.cues.length : null, active: t.activeCues ? [...t.activeCues].map(c => c.text) : null })) };
});
await p2.locator('#ep09').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep09_fr.png' });
await ctx2.close();
await browser.close();
console.log(JSON.stringify({ count: info.length, ep09, it, fr, resp, errs }, null, 1));
