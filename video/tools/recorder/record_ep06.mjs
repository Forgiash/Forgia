// Episode 6 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough on branch feature/report: Monitoring -> Slow queries -> Build log -> Server log
// -> Shell (odoo --version, psql) -> Email (caught emails, open one).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep06');
const VO = path.join(WORK, 'vo_ep06', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep06_session_token.txt');
const CONSOLE_URL = 'http://127.0.0.1:8000/#/p/1/b/3';

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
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

async function scrollToEl(page, locator, block = 'center') {
  await locator.first().evaluate((el, b) => el.scrollIntoView({ block: b, behavior: 'smooth' }), block).catch(() => {});
  await sleep(700);
}

async function hoverEl(page, locator, { moveMs = 480, dx = 0, dy = 0 } = {}) {
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x + dx, b.y + dy, moveMs);
  return b;
}

async function clickEl(page, locator, { moveMs = 480, pre = 120 } = {}) {
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x, b.y, moveMs);
  await sleep(pre);
  await clickAt(page);
  return b;
}

async function recordConsole(browser) {
  const scene = 'console';
  const st = sentenceStarts('console');
  const end = sceneEnd('console');
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'light',
  });
  await ctx.addInitScript(CURSOR_JS);
  await ctx.addInitScript((token) => {
    try {
      if (!localStorage.getItem('forgia.lang')) localStorage.setItem('forgia.lang', 'en');
      if (!localStorage.getItem('forgia.theme')) localStorage.setItem('forgia.theme', 'light');
      if (!localStorage.getItem('forgia.token')) localStorage.setItem('forgia.token', token);
    } catch (e) {}
  }, sessionToken);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });

  const t0 = Date.now();
  await page.goto(CONSOLE_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await sleep(800);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  console.log(`[console] lead=${lead.toFixed(2)}s, scene end=${end.toFixed(2)}s`);
  console.log('[starts]', st.map(x => x.toFixed(1)).join(' '));

  await page.mouse.move(1320, 780);

  const tab = (key) => page.locator(`button[data-t="${key}"]`).first();

  // ---- C1: Monitoring (live CPU/memory + history)
  await until(st[0] + 0.4);
  await hoverEl(page, tab('mon'), { moveMs: 650 });
  await until(st[0] + 1.3);
  await clickEl(page, tab('mon'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#histBox .hchart', { timeout: 8000 }).catch(() => {});
  await sleep(800);
  await until(st[0] + 3.0);
  await hoverEl(page, page.locator('#v-cpu'), { moveMs: 600, dx: 10 });
  await until(st[0] + 4.1);
  await hoverEl(page, page.locator('#v-mem'), { moveMs: 650, dx: 10 });
  await until(st[0] + 5.3);
  { const svg = page.locator('#histBox .hchart svg').first(); const b = await boxOf(svg); await glide(page, b.x - 80, b.y, 650); await sleep(700); }
  await until(st[0] + 7.0);
  await hoverEl(page, page.locator('#v-cpu'), { moveMs: 600, dx: 10 });

  // ---- C2: Slow queries: threshold, summary
  await until(st[1] + 0.4);
  await hoverEl(page, tab('slow'), { moveMs: 650 });
  await until(st[1] + 1.2);
  await clickEl(page, tab('slow'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#sqOut table.sq', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[1] + 2.6);
  await hoverEl(page, page.locator('#sqTh'), { moveMs: 600 });
  await until(st[1] + 3.8);
  await hoverEl(page, page.locator('#sqH'), { moveMs: 550 });
  await until(st[1] + 4.8);
  { const b = await boxOf(page.locator('#sqOut table.sq tbody tr').first()); await glide(page, b.x - 260, b.y + 2, 650); }

  // ---- C3: grouped queries, list newest first
  await until(st[2] + 0.3);
  { const b = await boxOf(page.locator('#sqOut table.sq tbody tr').first().locator('td').nth(2)); await glide(page, b.x, b.y + 2, 600); }
  await until(st[2] + 1.5);
  { const b = await boxOf(page.locator('#sqOut table.sq tbody tr').nth(1)); await glide(page, b.x - 240, b.y + 2, 650); }
  await until(st[2] + 2.9);
  await scrollToEl(page, page.locator('#sqT'), 'center');
  await until(st[2] + 3.7);
  { const b = await boxOf(page.locator('#sqT')); await glide(page, b.x - 180, b.y, 650); }
  await until(st[2] + 5.2);
  { const b = await boxOf(page.locator('#sqT')); await glide(page, b.x + 120, b.y + 120, 700); }

  // ---- C4: Build log
  await until(st[3] + 0.3);
  await scrollToEl(page, tab('log'), 'start');
  await until(st[3] + 0.8);
  await hoverEl(page, tab('log'), { moveMs: 500 });
  await until(st[3] + 1.3);
  await clickEl(page, tab('log'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#logT', { timeout: 8000 }).catch(() => {});
  await sleep(1800);
  await until(st[3] + 3.4);
  { const b = await boxOf(page.locator('#logT')); await glide(page, b.x - 150, b.y - 40, 650); }
  await until(st[3] + 4.9);
  { const b = await boxOf(page.locator('#logT')); await glide(page, b.x + 100, b.y + 90, 650); }
  await until(st[3] + 6.2);
  { const b = await boxOf(page.locator('#logT')); await glide(page, b.x - 60, b.y + 180, 600); }

  // ---- C5: Server log
  await until(st[4] + 0.4);
  await hoverEl(page, tab('server'), { moveMs: 650 });
  await until(st[4] + 1.2);
  await clickEl(page, tab('server'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#srvT', { timeout: 8000 }).catch(() => {});
  await sleep(900);
  await until(st[4] + 2.4);
  { const b = await boxOf(page.locator('#srvT')); await glide(page, b.x - 120, b.y - 80, 650); }
  await until(st[4] + 3.7);
  { const b = await boxOf(page.locator('#srvT')); await glide(page, b.x + 140, b.y + 30, 650); }
  await until(st[4] + 4.8);
  { const b = await boxOf(page.locator('#srvT')); await glide(page, b.x - 40, b.y + 100, 600); }

  // ---- C6: Shell: odoo --version, psql
  await until(st[5] + 0.4);
  await hoverEl(page, tab('shell'), { moveMs: 600 });
  await until(st[5] + 1.1);
  await clickEl(page, tab('shell'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#shIn', { timeout: 8000 }).catch(() => {});
  await sleep(900);
  const shIn = page.locator('#shIn');
  await until(st[5] + 2.0);
  await clickEl(page, shIn, { moveMs: 500, pre: 90 });
  await shIn.pressSequentially('odoo --version', { delay: 42 });
  await sleep(250);
  await shIn.press('Enter');
  await sleep(700);
  await until(st[5] + 3.9);
  await shIn.pressSequentially('psql -c "select count(*) from res_users"', { delay: 24 });
  await sleep(250);
  await shIn.press('Enter');
  await sleep(900);
  await until(st[5] + 5.6);
  { const b = await boxOf(page.locator('#shT')); await glide(page, b.x - 160, b.y - 20, 600); }
  await until(st[5] + 6.7);
  { const b = await boxOf(page.locator('#shT')); await glide(page, b.x + 100, b.y + 50, 600); }

  // ---- C7: Email tab: caught emails, open the first
  await until(st[6] + 0.3);
  await hoverEl(page, tab('mail'), { moveMs: 600 });
  await until(st[6] + 1.1);
  await clickEl(page, tab('mail'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('.mails [data-mail]', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[6] + 2.6);
  { const b = await boxOf(page.locator('.mails [data-mail]').first()); await glide(page, b.x - 180, b.y + 2, 650); }
  await until(st[6] + 3.8);
  await clickEl(page, page.locator('.mails [data-mail]').first(), { moveMs: 260, pre: 100 });
  await page.waitForSelector('#mailV.mailv', { timeout: 8000 }).catch(() => {});
  await sleep(1000);
  await until(st[6] + 5.2);
  { const b = await boxOf(page.locator('#mailV')); await glide(page, b.x - 120, b.y + 40, 650); }
  await until(st[6] + 6.5);
  { const b = await boxOf(page.locator('#mailV')); await glide(page, b.x + 80, b.y + 120, 650); }
  await until(st[6] + 7.4);
  await hoverEl(page, page.locator('.mails [data-mail]').nth(1), { moveMs: 600, dx: -120 });
  await until(end);

  const video = page.video();
  await page.close();
  const tmp = await video.path();
  await ctx.close();
  const out = path.join(REC, `${scene}.webm`);
  fs.copyFileSync(tmp, out);
  const wall = (Date.now() - t0) / 1000;
  console.log(`recorded console: wall=${wall.toFixed(1)}s lead=${lead.toFixed(2)}s`);
  return { video: out, lead, wall };
}

// ---------------------------------------------------------------- main

fs.mkdirSync(REC, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--force-device-scale-factor=1'] });
let meta = {};
try {
  meta.console = await recordConsole(browser);
} catch (e) {
  console.log('ERROR in console:', e.message);
  meta.console = { error: String(e.message) };
}
fs.writeFileSync(path.join(REC, 'rec.json'), JSON.stringify(meta, null, 1));
await browser.close();
console.log('meta written to', path.join(REC, 'rec.json'));
