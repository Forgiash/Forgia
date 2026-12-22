import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const errs = []; const out = {};
{
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push('it: ' + m.text().slice(0, 140)); });
  page.on('pageerror', e => errs.push('it PAGEERROR ' + e.message));
  await page.goto('http://127.0.0.1:8099/video.html', { waitUntil: 'load' });
  await page.waitForTimeout(1100);
  out.static = await page.evaluate(() => {
    const cards = [...document.querySelectorAll('.ep-card')];
    const idx = [...document.querySelectorAll('.ep-index a')];
    const c = document.getElementById('ep17');
    return { cards: cards.length, idx: idx.length, lastCard: cards[cards.length - 1]?.id, idxEp17: idx.findIndex(a => a.getAttribute('href') === '#ep17'), idxEp17Text: idx.find(a => a.getAttribute('href') === '#ep17')?.innerText.replace(/\s+/g, ' '), cardCover: c?.querySelector('img')?.getAttribute('src'), title: c?.querySelector('h3 a')?.innerText, href: c?.querySelector('h3 a')?.getAttribute('href'), meta: c?.querySelector('.ep-card-meta')?.innerText.replace(/\s+/g, ' '), ld17: [...document.querySelectorAll('script[type="application/ld+json"]')].map(x => x.textContent).join('\n').includes('#ep17') };
  });
  await page.locator('#ep17').scrollIntoViewIfNeeded();
  await page.waitForTimeout(500);
  await page.locator('#ep17').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep17_card.png' });
  await page.locator('#ep17 h3 a').click();
  await page.waitForSelector('#epPlayer[open]', { timeout: 5000 });
  await page.waitForTimeout(2200);
  out.player = await page.evaluate(() => {
    const d = document.getElementById('epPlayer'); const v = d.querySelector('video');
    return { title: document.getElementById('epPlayerTitle')?.textContent, meta: document.getElementById('epPlayerMeta')?.textContent, text: document.getElementById('epPlayerText')?.innerText.replace(/\s+/g, ' ').slice(0, 220), src: (v.currentSrc || '').split('/').pop(), poster: (v.poster || '').split('/').pop(), t: +v.currentTime.toFixed(2), dur: +v.duration.toFixed(2), w: v.videoWidth, h: v.videoHeight, subs: document.getElementById('epSubs')?.value, tracks: [...v.textTracks].map(t => t.language + ':' + t.mode + ':' + (t.cues ? t.cues.length : 0)).join(','), cue: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language + '=' + (t.activeCues && t.activeCues[0] ? t.activeCues[0].text : null)), prevDisabled: d.querySelector('[data-ep-step="-1"]')?.disabled, nextDisabled: d.querySelector('[data-ep-step="1"]')?.disabled };
  });
  await page.locator('#epPlayer').screenshot({ path: 'C:/odoo/forgia/video/_work/site_ep17_player.png' });
  await ctx.close();
}
for (const [lang, url] of [['en', 'http://127.0.0.1:8099/en/videos.html#ep17'], ['fr', 'http://127.0.0.1:8099/fr/videos.html'], ['es', 'http://127.0.0.1:8099/es/videos.html']]) {
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: lang === 'en' ? 'en-US' : lang === 'fr' ? 'fr-FR' : 'es-ES' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(lang + ': ' + m.text().slice(0, 140)); });
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(1900);
  out[lang] = await page.evaluate(() => {
    const d = document.getElementById('epPlayer'); const v = d.querySelector('video'); const c = document.getElementById('ep17');
    return { cover: c?.querySelector('img')?.getAttribute('src'), title: c?.querySelector('h3 a')?.innerText, text: c?.querySelector('.ep-card-text')?.innerText,
      open: d.open, pTitle: document.getElementById('epPlayerTitle')?.textContent, src: (v.currentSrc || '').split('/').pop(), poster: (v.poster || '').split('/').pop(), subs: document.getElementById('epSubs')?.value, cues: [...v.textTracks].map(t => t.language + ':' + t.mode + ':' + (t.cues ? t.cues.length : 0)).join(','), idx17: [...document.querySelectorAll('.ep-index a')].find(a => a.getAttribute('href') === '#ep17')?.innerText.replace(/\s+/g, ' ') };
  });
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify({ out, errs }, null, 1));
