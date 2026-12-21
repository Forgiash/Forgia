import { chromium } from 'playwright';
const url = process.argv[2] || 'http://127.0.0.1:8099/installazione.html';
const prefix = process.argv[3] || 'C:/odoo/forgia/video/_work/site_video';
const browser = await chromium.launch({ args: ['--host-resolver-rules=MAP forgiash.com 185.199.108.153'] });
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 } });
const page = await ctx.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
await page.goto(url, { waitUntil: 'load' });
await page.waitForTimeout(1200);
await page.locator('#ep01Video').scrollIntoViewIfNeeded();
await page.waitForTimeout(700);
const info = await page.evaluate(() => {
  const v = document.getElementById('ep01Video');
  const s = document.getElementById('ep01Subs');
  return {
    lang: document.documentElement.lang, readyState: v.readyState, duration: v.duration, videoWidth: v.videoWidth,
    tracks: [...v.textTracks].map(t => ({ lang: t.language, mode: t.mode, cues: t.cues ? t.cues.length : null })),
    selectValue: s.value, scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth,
  };
});
// switch to French subtitles, mute and play for ~7 seconds, then pause and read the active cue
await page.evaluate(() => {
  const s = document.getElementById('ep01Subs'); s.value = 'fr'; s.dispatchEvent(new Event('change', { bubbles: true }));
  const v = document.getElementById('ep01Video'); v.muted = true; v.play().catch(() => {});
});
await page.waitForTimeout(7200);
const info2 = await page.evaluate(() => {
  const v = document.getElementById('ep01Video'); v.pause();
  return { t: v.currentTime, active: [...v.textTracks].filter(t => t.mode === 'showing').map(t => ({ lang: t.language, cue: t.activeCues && t.activeCues.length ? t.activeCues[0].text : null })) };
});
await page.locator('.video-wrap').screenshot({ path: prefix + '_desk.png' });
await page.setViewportSize({ width: 390, height: 844 });
await page.waitForTimeout(700);
const mob = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
await page.locator('#ep01Video').scrollIntoViewIfNeeded();
await page.waitForTimeout(400);
await page.screenshot({ path: prefix + '_mob.png' });
console.log(JSON.stringify({ info, info2, mob, errs }, null, 1));
await browser.close();


