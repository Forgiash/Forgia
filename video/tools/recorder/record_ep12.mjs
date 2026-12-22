// Episode 12 — real recording of the comparison page (forgiash.com/en/comparison.html) in Chrome:
// hero, feature-by-feature table, "Where Forgia wins / Where Odoo.sh wins" cards, numbers and call to action.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep12');
const VO = path.join(WORK, 'vo_ep12', 'timings.json');
const SITE = 'http://127.0.0.1:8099/en/comparison.html';
const GAP = 0.28;
const LEAD = 0.35;
const TAIL = 0.8;

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
function sentenceStarts(scene) {
  const out = [];
  let t = LEAD;
  for (const s of timings.scenes[scene].sentences) { out.push(t); t += s.dur + GAP; }
  return out;
}
function sceneEnd(scene) {
  const sc = timings.scenes[scene];
  return LEAD + sc.total + GAP * (sc.sentences.length - 1) + TAIL;
}

const CURSOR_JS = `(() => {
  const install = () => {
    if (document.getElementById('__cur')) return;
    const st = document.createElement('style');
    st.textContent = '#__cur{position:fixed;left:-100px;top:-100px;width:20px;height:20px;margin:-10px 0 0 -10px;border-radius:50%;background:rgba(255,74,28,.22);border:2px solid rgba(255,74,28,.95);box-shadow:0 2px 6px rgba(0,0,0,.28);z-index:2147483647;pointer-events:none;transition:width .1s,height .1s,margin .1s,background .1s}#__cur.down{width:34px;height:34px;margin:-17px 0 0 -17px;background:rgba(255,74,28,.42)}';
    document.documentElement.appendChild(st);
    const c = document.createElement('div'); c.id = '__cur'; document.documentElement.appendChild(c);
    window.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    window.addEventListener('mousedown', () => c.classList.add('down'), true);
    window.addEventListener('mouseup', () => c.classList.remove('down'), true);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install); else install();
})();`;

const sleep = ms => new Promise(r => setTimeout(r, Math.max(0, ms)));

async function cursorPos(page) {
  return page.evaluate(() => {
    const c = document.getElementById('__cur');
    if (!c) return { x: 0, y: 0 };
    const x = parseFloat(c.style.left), y = parseFloat(c.style.top);
    return { x: isFinite(x) ? x : 0, y: isFinite(y) ? y : 0 };
  }).catch(() => ({ x: 0, y: 0 }));
}

async function glide(page, x, y, ms = 480) {
  const from = await cursorPos(page);
  const started = Date.now();
  const dur = Math.max(120, ms);
  for (;;) {
    const k = Math.min(1, (Date.now() - started) / dur);
    const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    await page.mouse.move(from.x + (x - from.x) * e, from.y + (y - from.y) * e);
    if (k >= 1) break;
    await sleep(10);
  }
}

function row(page, name) {
  return page.locator('table.compare tbody tr').filter({ has: page.locator('td:first-child', { hasText: name }) }).first();
}

async function scrollToLoc(page, locator, { offset = 130, dur = 650, instant = false } = {}) {
  const target = await locator.first().evaluate((el, offset) => Math.max(0, el.getBoundingClientRect().top + window.scrollY - offset), offset);
  if (instant) {
    await page.evaluate((y) => window.scrollTo(0, y), target);
    await sleep(250);
    return target;
  }
  await page.evaluate(([y, dur]) => new Promise(res => {
    const start = window.scrollY;
    const t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      window.scrollTo(0, start + (y - start) * e);
      if (k < 1) requestAnimationFrame(step); else res();
    };
    requestAnimationFrame(step);
  }), [target, dur]);
  await sleep(220);
  return target;
}

async function hoverLoc(page, locator, { fx = 0.35, fy = 0.5, moveMs = 460, dx = 0, dy = 0 } = {}) {
  const box = await locator.first().boundingBox().catch(() => null);
  if (!box) return;
  const x = Math.round(box.x + Math.min(box.width * fx, box.width - 20));
  const y = Math.round(box.y + Math.min(box.height * fy, box.height - 8));
  await glide(page, x + dx, y + dy, moveMs);
}

async function hoverRow(page, name, { fx = 0.35, fy = 0.5, moveMs = 460 } = {}) {
  await hoverLoc(page, row(page, name), { fx, fy, moveMs });
}

async function hoverVerdict(page, name) {
  const tr = row(page, name);
  const v = tr.locator('.verdict').first();
  if (await v.count()) {
    const box = await v.boundingBox().catch(() => null);
    if (box) { await glide(page, Math.round(box.x + box.width / 2), Math.round(box.y + box.height / 2), 460); return; }
  }
  await hoverRow(page, name);
}

async function finishClip(ctx, page, scene, t0, lead) {
  const video = page.video();
  await page.close();
  const tmp = await video.path();
  await ctx.close().catch(() => {});
  const out = path.join(REC, `${scene}.webm`);
  fs.copyFileSync(tmp, out);
  const wall = (Date.now() - t0) / 1000;
  console.log(`recorded ${scene}: wall=${wall.toFixed(1)}s lead=${lead.toFixed(2)}s`);
  return { video: out, lead, wall };
}

async function openCompare(browser, dir, prep = null) {
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'light',
  });
  await ctx.addInitScript(CURSOR_JS);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[page] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(SITE, { waitUntil: 'load', timeout: 30000 });
  await page.waitForSelector('table.compare tbody tr', { timeout: 15000 });
  if (prep === 'cards') {
    await scrollToLoc(page, page.locator('.grid-2 .card').first(), { offset: 150, instant: true });
  } else if (prep) {
    await scrollToLoc(page, row(page, prep), { offset: 130, instant: true });
  }
  await page.mouse.move(780, 560);
  await sleep(850);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until, t0 };
}

// ------------------------------------------------------------------ scenes

async function recordIntro(browser) {
  const scene = 'intro';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openCompare(browser, dir, null);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.45);
  await hoverLoc(page, page.locator('h1'), { fx: 0.4, moveMs: 550 });
  await until(st[0] + 2.0);
  await hoverLoc(page, page.locator('.page-hero p').first(), { fx: 0.4, moveMs: 520 });
  await until(st[0] + 4.2);
  await hoverLoc(page, page.locator('.nav-links a', { hasText: 'Comparison' }), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 5.5);
  await hoverLoc(page, page.locator('.page-hero p').first(), { fx: 0.5, moveMs: 520 });
  await until(st[1] - 0.35);
  await scrollToLoc(page, row(page, 'Infrastructure and data'), { offset: 150, dur: 780 });
  mark('table');
  await until(st[1] + 0.9);
  await hoverRow(page, 'Infrastructure and data', { fx: 0.18, moveMs: 500 });
  await until(st[1] + 2.2);
  await hoverVerdict(page, 'Infrastructure and data');
  await until(st[1] + 3.2);
  await hoverVerdict(page, 'Cost');
  await until(st[1] + 4.5);
  await hoverVerdict(page, 'Backups');
  await until(st[1] + 5.9);
  await hoverRow(page, 'Backups', { fx: 0.55, moveMs: 460 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordForgia(browser) {
  const scene = 'forgia';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openCompare(browser, dir, 'Cost');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: cost, backups, environments
  await until(st[0] + 0.45);
  await hoverVerdict(page, 'Cost');
  await until(st[0] + 2.2);
  await hoverRow(page, 'Cost', { fx: 0.58, moveMs: 480 });
  await until(st[0] + 4.0);
  await hoverVerdict(page, 'Backups');
  await until(st[0] + 5.6);
  await hoverRow(page, 'Backups', { fx: 0.56, moveMs: 480 });
  await until(st[0] + 7.5);
  await scrollToLoc(page, row(page, 'Environments and deploys'), { offset: 140, dur: 560 });
  await until(st[0] + 8.1);
  await hoverVerdict(page, 'Environments and deploys');
  await until(st[0] + 9.4);
  await hoverRow(page, 'Environments and deploys', { fx: 0.58, moveMs: 460 });

  // sentence 2: access, API, alerts
  await until(st[1] - 0.25);
  await scrollToLoc(page, row(page, 'Access and roles'), { offset: 140, dur: 700 });
  await until(st[1] + 0.6);
  await hoverVerdict(page, 'Access and roles');
  await until(st[1] + 1.8);
  await hoverRow(page, 'Access and roles', { fx: 0.55, moveMs: 460 });
  await until(st[1] + 3.0);
  await scrollToLoc(page, row(page, 'Audit and API'), { offset: 140, dur: 550 });
  await until(st[1] + 3.6);
  await hoverVerdict(page, 'Audit and API');
  await until(st[1] + 4.9);
  await hoverRow(page, 'Audit and API', { fx: 0.55, moveMs: 440 });
  await until(st[1] + 6.2);
  await scrollToLoc(page, row(page, 'Alerts'), { offset: 140, dur: 520 });
  await until(st[1] + 6.8);
  await hoverVerdict(page, 'Alerts');
  await until(st[1] + 8.0);
  await scrollToLoc(page, row(page, 'Language and help'), { offset: 140, dur: 550 });

  // sentence 3: languages, assistant, extensions
  await until(st[2] + 0.45);
  await hoverVerdict(page, 'Language and help');
  await until(st[2] + 1.9);
  await scrollToLoc(page, row(page, 'Manual assistant'), { offset: 140, dur: 550 });
  await until(st[2] + 2.5);
  await hoverVerdict(page, 'Manual assistant');
  await until(st[2] + 3.9);
  await scrollToLoc(page, row(page, 'Extensions and system'), { offset: 140, dur: 560 });
  await until(st[2] + 4.5);
  await hoverVerdict(page, 'Extensions and system');
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordOdoosh(browser) {
  const scene = 'odoosh';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openCompare(browser, dir, 'Developer tools');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: developer tools, monitoring, high availability
  await until(st[0] + 0.45);
  await hoverVerdict(page, 'Developer tools');
  await until(st[0] + 2.8);
  await scrollToLoc(page, row(page, 'Monitoring'), { offset: 140, dur: 560 });
  await until(st[0] + 3.4);
  await hoverVerdict(page, 'Monitoring');
  await until(st[0] + 6.2);
  await scrollToLoc(page, row(page, 'High availability'), { offset: 140, dur: 700 });
  await until(st[0] + 6.9);
  await hoverVerdict(page, 'High availability');
  await until(st[0] + 9.0);
  await hoverRow(page, 'High availability', { fx: 0.55, moveMs: 460 });
  await until(st[0] + 10.8);
  await scrollToLoc(page, row(page, 'Enterprise modules'), { offset: 140, dur: 560 });

  // sentence 2: core updates, migrations (par), public links, version life cycle
  await until(st[1] - 0.35);
  await scrollToLoc(page, row(page, 'Core updates'), { offset: 140, dur: 650 });
  await until(st[1] + 0.5);
  await hoverVerdict(page, 'Core updates');
  await until(st[1] + 1.9);
  await scrollToLoc(page, row(page, 'Version migration'), { offset: 140, dur: 520 });
  await until(st[1] + 2.5);
  await hoverVerdict(page, 'Version migration');
  await until(st[1] + 4.1);
  await scrollToLoc(page, row(page, 'GitHub integration'), { offset: 140, dur: 650 });
  await until(st[1] + 4.7);
  await hoverVerdict(page, 'GitHub integration');
  await until(st[1] + 5.6);
  await scrollToLoc(page, row(page, 'Public access and demo links'), { offset: 140, dur: 700 });
  await until(st[1] + 6.2);
  await hoverVerdict(page, 'Public access and demo links');
  await until(st[1] + 7.4);
  await scrollToLoc(page, row(page, 'Version life cycle'), { offset: 140, dur: 520 });
  await until(st[1] + 8.0);
  await hoverVerdict(page, 'Version life cycle');

  // sentence 3: limits: not managed, Enterprise sources, high availability
  await until(st[2] + 0.25);
  await scrollToLoc(page, row(page, 'Enterprise modules'), { offset: 140, dur: 800 });
  await until(st[2] + 0.9);
  await hoverVerdict(page, 'Enterprise modules');
  await until(st[2] + 2.9);
  await scrollToLoc(page, row(page, 'High availability'), { offset: 140, dur: 520 });
  await until(st[2] + 3.5);
  await hoverVerdict(page, 'High availability');
  await until(st[2] + 5.4);
  await hoverRow(page, 'High availability', { fx: 0.56, moveMs: 480 });
  await until(st[2] + 7.2);
  await hoverRow(page, 'High availability', { fx: 0.56, fy: 0.72, moveMs: 440 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordCards(browser) {
  const scene = 'cards';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openCompare(browser, dir, 'cards');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const cards = page.locator('.grid-2 .card');
  const cardF = cards.nth(0);
  const cardO = cards.nth(1);

  await until(st[0] + 0.45);
  await hoverLoc(page, cardF, { fx: 0.35, fy: 0.18, moveMs: 520 });
  await until(st[0] + 1.8);
  await hoverLoc(page, cardF.locator('li').nth(1), { fx: 0.5, fy: 0.5, moveMs: 500 });
  await until(st[0] + 3.1);
  await hoverLoc(page, cardO, { fx: 0.4, fy: 0.15, moveMs: 560 });
  await until(st[0] + 4.6);
  await hoverLoc(page, cardO.locator('li').nth(3), { fx: 0.5, fy: 0.5, moveMs: 520 });
  await until(st[0] + 6.2);
  await hoverLoc(page, cardF.locator('li').nth(0), { fx: 0.5, fy: 0.5, moveMs: 560 });
  await until(st[0] + 7.8);
  await hoverLoc(page, cardO.locator('li').nth(2), { fx: 0.5, fy: 0.5, moveMs: 520 });

  // sentence 2: full comparison on forgiash.com, numbers + call to action
  await until(st[1] - 0.45);
  const stats = page.locator('.stats').first();
  const numHeading = page.locator('.section-head h2', { hasText: 'complete platform' }).first();
  await scrollToLoc(page, numHeading, { offset: 150, dur: 720 });
  mark('numbers');
  await until(st[1] + 0.45);
  await hoverLoc(page, stats.locator('.stat').nth(1), { fx: 0.5, fy: 0.5, moveMs: 520 });
  await until(st[1] + 1.35);
  const cta = page.locator('h2', { hasText: 'Choose control' }).first();
  await scrollToLoc(page, cta, { offset: 240, dur: 720 });
  mark('cta');
  await until(st[1] + 2.1);
  await hoverLoc(page, cta, { fx: 0.35, moveMs: 560 });
  await until(st[1] + 3.2);
  await hoverLoc(page, page.locator('a.btn', { hasText: /Get started|Install|Start/i }).first(), { fx: 0.5, moveMs: 520 }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['intro', 'forgia', 'odoosh', 'cards'];
const FUNCS = { intro: recordIntro, forgia: recordForgia, odoosh: recordOdoosh, cards: recordCards };

fs.mkdirSync(REC, { recursive: true });
const metaFile = path.join(REC, 'rec.json');
const meta = fs.existsSync(metaFile) && only.length ? JSON.parse(fs.readFileSync(metaFile, 'utf8')) : {};
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--force-device-scale-factor=1'] });
try {
  for (const name of RUN) {
    try {
      meta[name] = await FUNCS[name](browser);
    } catch (e) {
      console.log(`ERROR in ${name}:`, e.message);
      meta[name] = { error: String(e.message) };
    }
    fs.writeFileSync(metaFile, JSON.stringify(meta, null, 1));
  }
} finally {
  await browser.close();
}
console.log('meta written to', metaFile);
