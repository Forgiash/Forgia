// Episode 5 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: branch feature/report > Branch tab > Public link for clients: turn on, Odoo user
// marc.demo, expiry 30 days, Save -> link + Copy -> New link -> confirm -> new URL -> System > Activity.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep05');
const VO = path.join(WORK, 'vo_ep05', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep05_session_token.txt');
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
    permissions: ['clipboard-read', 'clipboard-write'],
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

  const branchTab = () => page.locator('button[data-t="branch"]').first();
  const pubSet = () => page.locator('#pubSet');
  const savePub = () => page.locator('#pubSet button[data-a="pubsave"]');
  const newLink = () => page.locator('#pubSet button[data-a="pubnew"]');
  const confirmBtn = page.locator('#askForm button.pri').first();

  // ---- C1: Branch tab, scroll to Public link for clients
  await until(st[0] + 0.4);
  await hoverEl(page, branchTab(), { moveMs: 650 });
  await until(st[0] + 1.3);
  await clickEl(page, branchTab(), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#brSet', { timeout: 8000 }).catch(() => {});
  await page.waitForSelector('#pubBox #pbOn', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[0] + 2.8);
  await scrollToEl(page, pubSet(), 'center');
  await until(st[0] + 3.6);
  await hoverEl(page, pubSet().locator('h4'), { moveMs: 650 });
  await until(st[0] + 5.0);
  { const b = await boxOf(pubSet().locator('p.note').first()); await glide(page, b.x - 60, b.y + 2, 600); }

  // ---- C2: turn on Public link
  await until(st[1] + 0.4);
  await hoverEl(page, page.locator('#pbOn'), { moveMs: 600, dx: -16 });
  await until(st[1] + 1.2);
  await clickEl(page, page.locator('#pbOn'), { moveMs: 220, pre: 100 });
  await sleep(450);
  await until(st[1] + 2.6);
  { const b = await boxOf(page.locator('#pbOn')); await glide(page, b.x + 60, b.y + 2, 450); }

  // ---- C3: type marc.demo, expiry 30 days, Save
  const loginInp = page.locator('#pbLogin');
  await until(st[2] + 0.2);
  await clickEl(page, loginInp, { moveMs: 450, pre: 90 });
  await loginInp.pressSequentially('marc.demo', { delay: 58 });
  await sleep(300);
  const daysSel = page.locator('#pbDays');
  await until(st[2] + 2.2);
  await hoverEl(page, daysSel, { moveMs: 550 });
  await sleep(450);
  await until(st[2] + 3.5);
  { const b = await boxOf(daysSel); await glide(page, b.x, b.y + 2, 250); }
  await until(st[2] + 4.3);
  await hoverEl(page, savePub(), { moveMs: 550 });
  await until(st[2] + 5.2);
  await clickEl(page, savePub(), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#pbUrl', { timeout: 8000 }).catch(() => {});
  await sleep(900);

  // ---- C4: link shown, Copy, note with expiry and Odoo user
  await until(st[3] + 0.2);
  await scrollToEl(page, page.locator('#pbUrl'), 'center');
  await until(st[3] + 0.9);
  await hoverEl(page, page.locator('#pbUrl'), { moveMs: 550 });
  await until(st[3] + 2.1);
  const copyBtn = page.locator('#pubBox button[data-copy]');
  await hoverEl(page, copyBtn, { moveMs: 550 });
  await until(st[3] + 2.9);
  await clickEl(page, copyBtn, { moveMs: 220, pre: 100 });
  await sleep(500);
  await until(st[3] + 4.0);
  await hoverEl(page, copyBtn, { moveMs: 300 });
  await until(st[3] + 5.2);
  { const b = await boxOf(pubSet().locator('p.note').first()); await glide(page, b.x - 100, b.y + 2, 600); }
  await until(st[3] + 7.2);
  { const b = await boxOf(page.locator('#pbLogin')); await glide(page, b.x - 40, b.y + 2, 600); }

  // ---- C5: New link, confirm, new URL
  await until(st[4] + 0.4);
  await hoverEl(page, newLink(), { moveMs: 600 });
  await until(st[4] + 1.5);
  await clickEl(page, newLink(), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(450);
  await until(st[4] + 2.6);
  await hoverEl(page, page.locator('#askP'), { moveMs: 550, dx: 40 });
  await until(st[4] + 3.3);
  await hoverEl(page, confirmBtn, { moveMs: 550 });
  await until(st[4] + 4.0);
  await clickEl(page, confirmBtn, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#pbUrl', { timeout: 8000 }).catch(() => {});
  await sleep(900);
  await until(st[4] + 5.0);
  await scrollToEl(page, page.locator('#pbUrl'), 'center');
  await until(st[4] + 5.8);
  await hoverEl(page, page.locator('#pbUrl'), { moveMs: 550 });

  // ---- C6: System > Activity (audit log)
  await until(st[5] + 0.2);
  const sysBtn = page.locator('#sysBtn');
  await hoverEl(page, sysBtn, { moveMs: 650 });
  await until(st[5] + 1.2);
  await clickEl(page, sysBtn, { moveMs: 220, pre: 100 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-st]').length > 5, null, { timeout: 8000 }).catch(() => {});
  await sleep(600);
  const actTab = page.locator('button[data-st="registro"]');
  await until(st[5] + 2.4);
  await hoverEl(page, actTab, { moveMs: 650 });
  await until(st[5] + 3.2);
  await clickEl(page, actTab, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#auList .aud', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[5] + 4.4);
  await hoverEl(page, page.locator('#auList .aud').first(), { moveMs: 650, dx: -180 });
  await until(st[5] + 6.0);
  { const b = await boxOf(page.locator('#auList .aud').first().locator('span.tag')); await glide(page, b.x, b.y + 2, 550); }
  await until(st[5] + 7.2);
  { const b = await boxOf(page.locator('#auList .aud').nth(1)); await glide(page, b.x - 160, b.y + 2, 600); }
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
