// Episode 22: real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: monitoring (project -> main -> Monitoring: requests, errors, response time -> Build tab) -> record (Profiler tab,
// Start recording, Stop and show) -> graph (totals, flame graph, click on _delivery_rate: file and line) -> after (the chart
// of the next day). `graph` shows the recording made by `record`: run them in this order, after reset_ep22.py.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep22');
const VO = path.join(WORK, 'vo_ep22', 'timings.json');
const INFO_FILE = path.join(WORK, 'ep22_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const sessionToken = info.token;
const PRIMARY_URL = 'http://127.0.0.1:8000/';
const GAP = 0.28;
const LEAD = 0.35;
const TAIL = 0.8;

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

async function clickAt(page) {
  await page.mouse.down();
  await sleep(90);
  await page.mouse.up();
}

async function boxOf(locator) {
  const box = await locator.first().boundingBox();
  if (!box) throw new Error('element without bounding box');
  return { x: Math.round(box.x + box.width / 2), y: Math.round(box.y + box.height / 2), box };
}

async function hoverEl(page, locator, { moveMs = 460, dx = 0, dy = 0 } = {}) {
  const b = await boxOf(locator);
  await glide(page, b.x + dx, b.y + dy, moveMs);
  return b;
}

async function clickEl(page, locator, { moveMs = 380, pre = 90 } = {}) {
  const b = await boxOf(locator);
  await glide(page, b.x, b.y, moveMs);
  await sleep(pre);
  await clickAt(page);
  return b;
}

async function scrollEl(page, selector, target, dur = 500) {
  await page.evaluate(([selector, target, dur]) => new Promise(res => {
    const el = document.querySelector(selector);
    if (!el) return res();
    const max = el.scrollHeight - el.clientHeight;
    target = target === 'top' ? 0 : target === 'bottom' ? max : Math.max(0, Math.min(target, max));
    const start = el.scrollTop;
    if (Math.abs(target - start) < 2) return res();
    const t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      el.scrollTop = start + (target - start) * e;
      if (k < 1) requestAnimationFrame(step); else { el.scrollTop = target; res(); }
    };
    requestAnimationFrame(step);
  }), [selector, target, dur]);
  await sleep(120);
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

// the browser's clock is the story's: Date moved by a fixed amount, timers untouched
const DATE_JS = (now) => {
  const shift = now - Date.now(), D = Date;
  window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(D.now() + shift); } static now() { return D.now() + shift; } };
};

async function openAt(browser, scene, hashPath, readyFn, storyNow = '2026-12-28T15:40:00Z') {
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'light', timezoneId: 'Europe/Rome',
  });
  await ctx.addInitScript(DATE_JS, Date.parse(storyNow));
  await ctx.addInitScript(CURSOR_JS);
  await ctx.addInitScript((token) => {
    try {
      localStorage.setItem('forgia.lang', 'en');
      localStorage.setItem('forgia.theme', 'light');
      localStorage.setItem('forgia.token', token);
      localStorage.setItem('forgia.acc', JSON.stringify({ staging: true, dev: true }));
    } catch (e) {}
  }, sessionToken);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[console] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => { const s = String(e).slice(0, 120); if (!/localStorage/.test(s)) console.log('[console pageerror]', s); });
  const t0 = Date.now();
  await page.goto(PRIMARY_URL + hashPath, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await readyFn(page);
  await page.waitForTimeout(650);
  await page.mouse.move(1100, 720);
  await sleep(450);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until, t0 };
}


// scroll the page (or the element's own scrolling parent) so that the element sits `top` pixels from the window's top
async function bring(page, selector, top, dur = 900) {
  await page.evaluate(([selector, top, dur]) => new Promise(res => {
    const el = document.querySelector(selector); if (!el) throw new Error('missing ' + selector);
    let p = el.parentElement; while (p && !(p.scrollHeight > p.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(p).overflowY))) p = p.parentElement;
    p = p || document.scrollingElement;
    const start = p.scrollTop, goal = Math.max(0, Math.min(start + el.getBoundingClientRect().top - top, p.scrollHeight - p.clientHeight)), t0 = performance.now();
    const step = now => { const k = Math.min(1, (now - t0) / dur), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      p.scrollTop = start + (goal - start) * e; if (k < 1) requestAnimationFrame(step); else res(); };
    requestAnimationFrame(step);
  }), [selector, top, dur]);
}

// a point of a chart: hour (Rome) as a share of the 24 hours shown, y as a share of the height
async function chartPoint(page, k, at, y) {
  const b = await page.locator(`.hchart[data-k="${k}"] svg`).boundingBox();
  const now = await page.evaluate(() => Date.now());
  const share = 1 - (now - Date.parse(at)) / 864e5;
  return { x: b.x + b.width * (58 + share * 734) / 800, y: b.y + b.height * y };
}

// editing effect: a small label over the page
async function badge(page, text) {
  await page.evaluate(text => {
    let d = document.getElementById('__badge');
    if (!text) { d?.remove(); return; }
    d = document.createElement('div'); d.id = '__badge'; d.textContent = text;
    d.style.cssText = 'position:fixed;right:40px;bottom:36px;padding:10px 20px;border-radius:99px;background:#0d1319;color:#fff;font:600 18px "Instrument Sans",sans-serif;z-index:99999';
    document.body.append(d);
  }, text);
}

const ready = async p => { await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5 && document.querySelector('#pane ul.hist li'), null, { timeout: 20000 }); };
const URL_MAIN = `#/p/${info.project}/b/${info.main}`;
const tab = (page, t) => page.locator(`button[data-t="${t}"]`);

async function recordMonitoring(browser) {
  const scene = 'monitoring', st = sentenceStarts(scene), end = sceneEnd(scene), D = timings.scenes[scene].sentences.map(s => s.dur);
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, scene, '#/', async p => { await p.waitForSelector('.pc .go', { timeout: 15000 }); });
  await until(st[0] + 1.4);
  await clickEl(page, page.locator('.pc .go'), { moveMs: 700, pre: 120 });
  await ready(page);
  await until(st[0] + D[0] - 1.3);
  await clickEl(page, tab(page, 'mon'), { moveMs: 600, pre: 100 });
  await page.waitForSelector('.hchart[data-k="ms"] polyline', { timeout: 10000 });
  await until(st[1] + 0.2);
  await glide(page, 1000, 560, 500);
  await until(st[1] + 0.9);
  await bring(page, '.hchart[data-k="req"]', 78, 1500);
  await until(st[2] + 0.1);
  let q = await chartPoint(page, 'req', '2026-12-28T08:00:00Z', .35); await glide(page, q.x, q.y, 600);
  q = await chartPoint(page, 'req', '2026-12-28T13:40:00Z', .35); await glide(page, q.x, q.y, 1700);
  await until(st[2] + D[2] - 1.9);
  { const r = await page.locator('.hchart[data-k="err"] svg rect').nth(2).boundingBox(); await glide(page, r.x + r.width / 2, r.y + r.height / 2, 600); }
  await until(st[3] - 0.1);
  await bring(page, '.hchart[data-k="ms"]', 330, 800);
  q = await chartPoint(page, 'ms', '2026-12-28T08:45:00Z', .7); await glide(page, q.x, q.y, 600);
  await until(st[3] + 2.0);
  q = await chartPoint(page, 'ms', '2026-12-28T09:40:00Z', .4); await glide(page, q.x, q.y, 1100);
  await until(st[3] + D[3] - 2.0);
  q = await chartPoint(page, 'ms', '2026-12-28T13:40:00Z', .4); await glide(page, q.x, q.y, 1700);
  await until(st[4] - 0.1);
  await bring(page, '.tabs', 236, 700).catch(() => {});
  await page.evaluate(() => { document.scrollingElement.scrollTop = 0; });
  await until(st[4] + 0.9);
  await clickEl(page, tab(page, 'build'), { moveMs: 600, pre: 100 });
  await page.waitForSelector('#pane ul.hist li');
  await until(st[4] + 2.9);
  await hoverEl(page, page.locator('#pane ul.hist li .lnk').first(), { moveMs: 600 });
  await until(end + 0.15);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordRecord(browser) {
  const scene = 'record', st = sentenceStarts(scene), end = sceneEnd(scene), D = timings.scenes[scene].sentences.map(s => s.dur);
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, scene, URL_MAIN, ready);
  await until(st[0] + 2.2);
  await clickEl(page, tab(page, 'prof'), { moveMs: 700, pre: 100 });
  await page.waitForSelector('[data-a="pfgo"]');
  await until(st[0] + D[0] - 2.2);
  await hoverEl(page, page.locator('#pane p.note').first(), { moveMs: 700 });
  await until(st[1] - 0.1);
  await clickEl(page, page.locator('[data-a="pfgo"]'), { moveMs: 600, pre: 100 });
  await page.waitForSelector('[data-a="pfstop"]', { timeout: 5000 });
  await badge(page, '⏩ Time-lapse');
  await until(st[1] + 1.8);
  await glide(page, 900, 620, 700);
  await until(st[1] + D[1] - 1.1);
  await hoverEl(page, page.locator('[data-a="pfstop"]'), { moveMs: 700 });
  await until(st[1] + D[1] + 0.1);
  await clickAt(page);
  await badge(page, '');
  await page.waitForSelector('#pfG i[data-pn]', { timeout: 10000 });
  await until(st[2] + 1.0);
  await glide(page, 1250, 760, 800);
  await until(end + 0.15);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordGraph(browser) {
  const scene = 'graph', st = sentenceStarts(scene), end = sceneEnd(scene), D = timings.scenes[scene].sentences.map(s => s.dur);
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, scene, URL_MAIN, async p => {
    await ready(p); await tab(p, 'prof').click(); await p.waitForSelector('#pfG i[data-pn]', { timeout: 10000 });
  });
  const cell = i => page.locator('.pfs > div').nth(i);
  await until(st[0] + 0.6);
  await hoverEl(page, cell(1).locator('strong'), { moveMs: 600, dx: -100 });
  await until(st[0] + 1.9);
  await hoverEl(page, cell(2).locator('strong'), { moveMs: 600, dx: -60 });
  await until(st[0] + D[0] - 2.4);
  await hoverEl(page, cell(3).locator('strong'), { moveMs: 600, dx: -60 });
  await until(st[1] - 0.1);
  await bring(page, '.pfs', 70, 900);
  const g = await page.locator('#pfG').boundingBox();
  await glide(page, g.x + 120, g.y + 32, 500);
  await glide(page, g.x + g.width - 260, g.y + 32, 1500);
  await until(st[1] + D[1] - 2.4);
  const box = page.locator('#pfG i.pf-own', { hasText: '_delivery_rate' });
  await hoverEl(page, box, { moveMs: 900, dx: -140 });
  await until(st[2] - 0.35);
  await clickAt(page);
  await sleep(250);
  const text = await page.locator('#pfI').innerText();
  if (!text.includes('stock_picking.py:61')) throw new Error('unexpected info line: ' + text);
  console.log('info:', text);
  await until(st[2] + 1.6);
  // editing effect: the line grows and gets a tint; the pointer stays on the box, which keeps the line on it
  await page.evaluate(() => {
    const p = document.querySelector('#pfI'), w = document.createElement('span');
    w.append(...p.childNodes); p.append(w); p.style.position = 'relative'; p.style.zIndex = 5;
    w.style.cssText = 'display:inline-block;transform-origin:0 40%;transition:transform .6s ease,background .6s;border-radius:6px;padding:4px 9px;margin-left:-9px;color:#141a20';
    requestAnimationFrame(() => requestAnimationFrame(() => { w.style.transform = 'scale(1.55)'; w.style.background = '#ffd9c9'; }));
  });
  await until(end + 0.15);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordAfter(browser) {
  const scene = 'after', st = sentenceStarts(scene), end = sceneEnd(scene), D = timings.scenes[scene].sentences.map(s => s.dur);
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, scene, URL_MAIN, async p => {
    await ready(p); await tab(p, 'mon').click(); await p.waitForSelector('.hchart[data-k="ms"] polyline', { timeout: 10000 });
    await bring(p, '.hchart[data-k="ms"]', 330, 50);
  }, '2026-12-29T10:40:00Z');
  await until(st[0] + 1.6);
  let q = await chartPoint(page, 'ms', '2026-12-28T15:00:00Z', .4); await glide(page, q.x, q.y, 800);
  await until(st[0] + D[0] - 3.0);
  q = await chartPoint(page, 'ms', '2026-12-28T17:20:00Z', .6); await glide(page, q.x, q.y, 700);
  q = await chartPoint(page, 'ms', '2026-12-29T08:30:00Z', .6); await glide(page, q.x, q.y, 2000);
  await until(end + 0.15);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main
const FUNCS = { monitoring: recordMonitoring, record: recordRecord, graph: recordGraph, after: recordAfter };
const only = process.argv.slice(2);
fs.mkdirSync(REC, { recursive: true });
const metaFile = path.join(REC, 'rec.json');
const meta = fs.existsSync(metaFile) && only.length ? JSON.parse(fs.readFileSync(metaFile, 'utf8')) : {};
const browser = await chromium.launch({ ...(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : { channel: 'chrome' }), headless: true, args: ['--force-device-scale-factor=1', '--lang=en-US'] });
let bad = 0;
for (const name of only.length ? only : Object.keys(FUNCS)) {
  if (name === 'after') { // the fix, deployed at 17:50 in the story
    const { DatabaseSync } = await import('node:sqlite');
    const db = new DatabaseSync(info.db);
    db.prepare(`insert into builds (branch_id, "commit", message, author, trigger, status, log, created_at, started_at, finished_at)
      select branch_id, 'e19f3c2', 'perf: search the delivery rates once', author, trigger, status, log, '2026-12-28 16:50:00.000000', '2026-12-28 16:50:00.000000', '2026-12-28 16:51:00.000000'
      from builds where branch_id = ? and "commit" = '8c41d9a' and not exists (select 1 from builds where "commit" = 'e19f3c2')`).run(info.main);
    db.close();
  }
  try { meta[name] = await FUNCS[name](browser); } catch (e) { console.log(`ERROR in ${name}:`, e.message); bad = 1; }
  fs.writeFileSync(metaFile, JSON.stringify(meta, null, 1));
}
await browser.close();
process.exit(bad);
