import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const errs = [];
const out = {};
// home IT
{
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push('home-it: ' + m.text().slice(0, 140)); });
  page.on('pageerror', e => errs.push('home-it PAGEERROR ' + e.message));
  await page.goto('http://127.0.0.1:8099/index.html', { waitUntil: 'load' });
  await page.waitForTimeout(1200);
  out.home = await page.evaluate(() => {
    const wraps = [...document.querySelectorAll('.video-wrap')].map(w => { const v = w.querySelector('video'); const s = w.querySelector('.video-sub-select'); return { id: v.id, select: s && s.value, poster: v.poster.split('/').pop(), src: (v.currentSrc || '').split('/').pop(), tracks: [...v.textTracks].map(t => t.language + ':' + t.mode).join(',') }; });
    const h2 = document.querySelector('#video h2')?.innerText; const kick = document.querySelector('#video .kicker')?.innerText;
    return { kick, h2, wraps, ep01onhome: !!document.getElementById('ep01Video') };
  });
  await page.evaluate(() => { const v = document.getElementById('trailerVideo'); v.muted = true; v.scrollIntoView({ block: 'center' }); v.currentTime = 10.0; v.play().catch(() => {}); });
  await page.waitForTimeout(1800);
  out.homePlay = await page.evaluate(() => { const v = document.getElementById('trailerVideo'); return { t: +v.currentTime.toFixed(2), dur: +v.duration.toFixed(2), w: v.videoWidth, h: v.videoHeight, cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) }; });
  await page.screenshot({ path: 'C:/odoo/forgia/video/_work/site_trailer_home.png', fullPage: false });
  await page.locator('#video').screenshot({ path: 'C:/odoo/forgia/video/_work/site_trailer_home_sec.png' });
  await ctx.close();
}
// video page FR
{
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'fr-FR' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push('video-fr: ' + m.text().slice(0, 140)); });
  page.on('pageerror', e => errs.push('video-fr PAGEERROR ' + e.message));
  await page.goto('http://127.0.0.1:8099/fr/videos.html#trailer', { waitUntil: 'load' });
  await page.waitForTimeout(1400);
  out.videoFr = await page.evaluate(() => {
    const wraps = [...document.querySelectorAll('.video-wrap')];
    const first = wraps[0]; const v = first.querySelector('video'); const s = first.querySelector('.video-sub-select');
    const sec = document.getElementById('trailer');
    return { wraps: wraps.length, first: v.id, select: s && s.value, h2: sec?.querySelector('h2')?.innerText, kicker: sec?.querySelector('.video-ep-num')?.innerText, poster: v.poster.split('/').pop(), src: (v.currentSrc || '').split('/').pop(), firstSectionId: first.closest('section')?.id, nextSection: first.closest('section')?.nextElementSibling?.id };
  });
  await page.evaluate(() => { const v = document.getElementById('trailerVideo'); v.muted = true; v.scrollIntoView({ block: 'center' }); v.currentTime = 21.0; v.play().catch(() => {}); });
  await page.waitForTimeout(1800);
  out.videoFrPlay = await page.evaluate(() => { const v = document.getElementById('trailerVideo'); return { t: +v.currentTime.toFixed(2), cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)) }; });
  await page.locator('#trailer').screenshot({ path: 'C:/odoo/forgia/video/_work/site_trailer_page_fr.png' });
  await ctx.close();
}
// home EN + ES quick
for (const [lang, url, sel] of [['en', 'http://127.0.0.1:8099/en/index.html', 'Trailer: Forgia in 60 seconds'], ['es', 'http://127.0.0.1:8099/es/index.html', 'Tráiler: Forgia en 60 segundos']]) {
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: lang === 'en' ? 'en-US' : 'es-ES' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(lang + ': ' + m.text().slice(0, 140)); });
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(1000);
  out[lang] = await page.evaluate((s) => { const v = document.getElementById('trailerVideo'); return { kicker: document.querySelector('#video .kicker')?.innerText, h2: document.querySelector('#video h2')?.innerText, aria: v.getAttribute('aria-label'), select: document.getElementById('trailerSubs')?.value, btn: document.querySelector('#video .hero-actions .btn')?.innerText, ok: !!s }; }, sel);
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify({ out, errs }, null, 1));
