// Episode 8 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: production branch (main) -> create staging branch staging/invoicing, see the build
// copy and neutralize the production database -> Branch tab -> create development branch
// feature/invoicing -> Branch tab -> Deploy to production (confirm dialog) -> production build with
// pre-deploy backup -> Backup tab.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep08');
const VO = path.join(WORK, 'vo_ep08', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep08_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep08_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const CONSOLE_URL = `http://127.0.0.1:8000/#/p/${info.pid}/b/${info.main}`;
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

// Center of the first on-screen occurrence of a text inside rootSel (for the build log lines).
async function textPoint(page, rootSel, sub) {
  const p = await page.evaluate(([rootSel, sub]) => {
    const root = document.querySelector(rootSel);
    if (!root) return null;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = w.nextNode())) {
      const i = n.textContent.indexOf(sub);
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i); r.setEnd(n, i + sub.length);
      const rect = r.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) return { x: rect.left + Math.min(rect.width / 2, 200), y: rect.top + rect.height / 2 };
    }
    return null;
  }, [rootSel, sub]).catch(() => null);
  if (!p) throw new Error('text not found in ' + rootSel + ': ' + sub);
  return p;
}

async function hoverLog(page, sub, { moveMs = 420, dx = 0 } = {}) {
  const p = await textPoint(page, '#logT', sub);
  await glide(page, p.x + dx, p.y + 2, moveMs);
  return p;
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
      localStorage.setItem('forgia.lang', 'en');
      localStorage.setItem('forgia.theme', 'light');
      localStorage.setItem('forgia.token', token);
      localStorage.setItem('forgia.acc', JSON.stringify({ staging: true, dev: true }));
    } catch (e) {}
  }, sessionToken);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[pageerror]', String(e).slice(0, 200)));

  const t0 = Date.now();
  await page.goto(CONSOLE_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await sleep(800);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[console] lead=${lead.toFixed(2)}s, scene end=${end.toFixed(2)}s`);
  console.log('[starts]', st.map(x => x.toFixed(1)).join(' '));

  const tabBtn = (name) => page.locator('button[data-t]').filter({ hasText: new RegExp('^' + name + '$') }).first();
  await page.mouse.move(1320, 780);

  // ---- C1: production is main; Branch tab note
  await until(st[0] + 0.35);
  await glide(page, 520, 130, 600);
  await until(st[0] + 1.05);
  await glide(page, 560, 315, 500);
  await until(st[0] + 1.5);
  await hoverEl(page, tabBtn('Branch'), { moveMs: 550 });
  await until(st[0] + 2.05);
  await clickEl(page, tabBtn('Branch'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#pane p.note', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[0] + 3.1);
  {
    const note = page.locator('#pane p.note').filter({ hasText: /production branch/i }).first();
    await hoverEl(page, note, { moveMs: 650, dx: -160 });
  }
  await until(st[0] + 4.8);
  await hoverEl(page, page.locator('#pane #sAuto'), { moveMs: 650 });
  await until(st[0] + 5.9);
  {
    const note = page.locator('#pane p.note').filter({ hasText: /production branch/i }).first();
    await hoverEl(page, note, { moveMs: 600, dx: -120 });
  }

  // ---- C2: create staging branch staging/invoicing
  await until(st[1] + 0.05);
  const addStaging = page.locator('button.addbr[data-stage="staging"]');
  await hoverEl(page, addStaging, { moveMs: 380 });
  await until(st[1] + 0.55);
  await clickEl(page, addStaging, { moveMs: 150, pre: 80 });
  await page.waitForSelector('#brDlg[open]', { timeout: 6000 });
  await sleep(300);
  mark('staging dialog open');
  await hoverEl(page, page.locator('#bName'), { moveMs: 250 });
  await sleep(60);
  await clickEl(page, page.locator('#bName'), { moveMs: 100, pre: 50 });
  await page.locator('#bName').pressSequentially('staging/invoicing', { delay: 30 });
  await hoverEl(page, page.locator('#bStage'), { moveMs: 300 });
  const createStaging = page.locator('#brForm button.pri');
  await hoverEl(page, createStaging, { moveMs: 300 });
  await sleep(80);
  await clickEl(page, createStaging, { moveMs: 140, pre: 70 });
  mark('staging create clicked');
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Running'), null, { timeout: 8000 }).catch(() => {});
  await sleep(350);
  await hoverEl(page, page.locator('#logH'), { moveMs: 450, dx: -80 });
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Succeeded'), null, { timeout: 15000 }).catch(() => {});
  mark('staging build succeeded');
  await sleep(200);

  // ---- C3: the first staging build copies production and neutralizes it
  await until(st[2] + 0.6);
  await hoverLog(page, 'Staging: copy of the production database', { moveMs: 550 });
  await until(st[2] + 2.2);
  await hoverLog(page, '$ odoo neutralize', { moveMs: 550 });
  await until(st[2] + 4.0);
  await hoverLog(page, 'Outgoing emails captured', { moveMs: 550 });
  await until(st[2] + 5.6);
  await hoverLog(page, 'Service started', { moveMs: 550 });
  await until(st[2] + 6.7);
  await hoverLog(page, 'Outgoing emails captured', { moveMs: 550 });

  // ---- C4: Branch tab -> copy production again / automatic build
  await until(st[3] + 0.15);
  await hoverEl(page, tabBtn('Branch'), { moveMs: 500 });
  await until(st[3] + 0.7);
  await clickEl(page, tabBtn('Branch'), { moveMs: 180, pre: 90 });
  await page.waitForSelector('#sRefresh', { timeout: 8000 }).catch(() => {});
  await sleep(650);
  await until(st[3] + 1.75);
  await hoverEl(page, page.locator('#sRefresh'), { moveMs: 520, dx: -10 });
  await until(st[3] + 2.9);
  {
    const lab = page.locator('label.chk').filter({ hasText: /Copy the production database again/i }).first();
    await hoverEl(page, lab, { moveMs: 520, dx: -120 });
  }
  await until(st[3] + 4.0);
  await hoverEl(page, page.locator('#sAuto'), { moveMs: 520, dx: -60 });
  await until(st[3] + 5.2);
  {
    const note = page.locator('#pane p.note').filter({ hasText: /Every push to this branch/i }).first();
    await hoverEl(page, note, { moveMs: 520, dx: -90 });
  }

  // ---- C5: create development branch feature/invoicing
  await until(st[4] + 0.05);
  const addDev = page.locator('button.addbr[data-stage="dev"]');
  await hoverEl(page, addDev, { moveMs: 380 });
  await until(st[4] + 0.55);
  await clickEl(page, addDev, { moveMs: 150, pre: 80 });
  await page.waitForSelector('#brDlg[open]', { timeout: 6000 });
  await sleep(300);
  mark('dev dialog open');
  await hoverEl(page, page.locator('#bName'), { moveMs: 250 });
  await sleep(60);
  await clickEl(page, page.locator('#bName'), { moveMs: 100, pre: 50 });
  await page.locator('#bName').pressSequentially('feature/invoicing', { delay: 30 });
  await hoverEl(page, page.locator('#bStage'), { moveMs: 300 });
  const createDev = page.locator('#brForm button.pri');
  await hoverEl(page, createDev, { moveMs: 300 });
  await sleep(80);
  await clickEl(page, createDev, { moveMs: 140, pre: 70 });
  mark('dev create clicked');
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Running'), null, { timeout: 8000 }).catch(() => {});
  await sleep(350);
  await hoverEl(page, page.locator('#logH'), { moveMs: 450, dx: -80 });
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Succeeded'), null, { timeout: 15000 }).catch(() => {});
  mark('dev build succeeded');
  await sleep(200);
  await until(st[4] + 6.3);
  await hoverEl(page, tabBtn('Branch'), { moveMs: 400 });
  await sleep(60);
  await clickEl(page, tabBtn('Branch'), { moveMs: 150, pre: 70 });
  await page.waitForSelector('#sDb', { timeout: 8000 }).catch(() => {});
  await sleep(550);
  mark('dev branch tab');
  await hoverEl(page, page.locator('#sDb'), { moveMs: 450 });
  await sleep(150);
  {
    const hint = page.locator('#pane p.note').filter({ hasText: /Keeping the database/i }).first();
    await hoverEl(page, hint, { moveMs: 450, dx: -100 });
  }

  // ---- C6: Deploy to production from feature/invoicing
  await until(st[5] + 0.6);
  const deploy = page.locator('button[data-a="merge"].pri').first();
  await hoverEl(page, deploy, { moveMs: 550 });
  await sleep(100);
  await clickEl(page, deploy, { moveMs: 160, pre: 80 });
  await page.waitForSelector('#askDlg[open]', { timeout: 6000 }).catch(() => {});
  await sleep(400);
  mark('confirm dialog open');
  await hoverEl(page, page.locator('#askP'), { moveMs: 500, dx: -120 });
  await until(st[5] + 3.45);
  await hoverEl(page, page.locator('#askOk'), { moveMs: 500 });
  await sleep(100);
  await clickEl(page, page.locator('#askOk'), { moveMs: 150, pre: 70 });
  mark('confirm clicked (production build starts)');
  await sleep(400);
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Running'), null, { timeout: 8000 }).catch(() => {});
  await sleep(300);
  await hoverEl(page, page.locator('#logH'), { moveMs: 450, dx: -80 });
  await page.waitForFunction(() => document.querySelector('#logH')?.textContent.includes('Succeeded'), null, { timeout: 15000 }).catch(() => {});
  mark('production build succeeded');
  await sleep(200);

  // ---- C7: pre-deploy backup in the log and in the Backup tab
  await until(st[6] + 0.45);
  await hoverLog(page, 'Backup completed', { moveMs: 600 });
  await until(st[6] + 1.45);
  await hoverLog(page, 'Pre-deploy backup', { moveMs: 550 });
  await until(st[6] + 2.3);
  await hoverEl(page, tabBtn('Backup'), { moveMs: 600 });
  await until(st[6] + 2.9);
  await clickEl(page, tabBtn('Backup'), { moveMs: 200, pre: 100 });
  await page.waitForFunction(() => /Before deploy/i.test(document.querySelector('#pane')?.innerText || ''), null, { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[6] + 3.9);
  {
    const row = page.locator('#pane').locator('text=Before deploy').first();
    await hoverEl(page, row, { moveMs: 650, dx: -90 });
  }
  await until(st[6] + 5.0);
  {
    const btn = page.locator('#pane button').filter({ hasText: /^Restore here$/ }).first();
    await hoverEl(page, btn, { moveMs: 600 });
  }
  await until(st[6] + 5.5);
  await hoverEl(page, page.locator('#pane').locator('text=Before deploy').first(), { moveMs: 550, dx: -50 });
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
