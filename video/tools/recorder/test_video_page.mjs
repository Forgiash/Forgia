import { chromium } from 'playwright';
const url = process.argv[2] || 'http://127.0.0.1:8099/video.html';
const shot = process.argv[3] || 'C:/odoo/forgia/video/_work/video_page2.png';
const browser = await chromium.launch({ args: ['--host-resolver-rules=MAP forgiash.com 185.199.108.153'] });
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
await page.goto(url, { waitUntil: 'load' });
await page.waitForTimeout(1500);
const info = await page.evaluate(() => [...document.querySelectorAll('.video-wrap')].map(w => {
  const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select');
  return { id: v.id, select: s.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(','), w: Math.round(w.getBoundingClientRect().width) };
}));
// ep02: switch to Spanish, mute, play 7.5s, read cue
await page.evaluate(() => {
  const s = document.getElementById('ep02Subs'); s.value = 'es'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep02Video'); v.muted = true; v.scrollIntoView({ block: 'center' });
  v.play().catch(() => {});
});
await page.waitForTimeout(7600);
const info2 = await page.evaluate(() => {
  const v = document.getElementById('ep02Video'); v.pause();
  return { t: v.currentTime, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) };
});
await page.locator('#ep02').screenshot({ path: shot });
await page.setViewportSize({ width: 390, height: 844 });
await page.waitForTimeout(600);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
console.log(JSON.stringify({ info, info2, mob, errs }, null, 1));
await browser.close();
