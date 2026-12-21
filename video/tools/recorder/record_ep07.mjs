// Episode 7 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: top-bar console themes -> Your account: two-step verification (QR + TOTP code)
// -> Collaborators: project roles and a role change -> Open as dialog -> System > Activity (audit log).
import { chromium } from 'playwright';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep07');
const VO = path.join(WORK, 'vo_ep07', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep07_session_token.txt');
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

function base32Decode(s) {
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
  let bits = '';
  for (const c of s.replace(/=+$/, '').toUpperCase()) bits += alphabet.indexOf(c).toString(2).padStart(5, '0');
  const out = [];
  for (let i = 0; i + 8 <= bits.length; i += 8) out.push(parseInt(bits.slice(i, i + 8), 2));
  return Buffer.from(out);
}
function totp(secret) {
  const key = base32Decode(secret);
  const ctr = Buffer.alloc(8);
  ctr.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30000)));
  const h = crypto.createHmac('sha1', key).update(ctr).digest();
  const o = h[h.length - 1] & 15;
  const n = ((h[o] & 127) << 24) | ((h[o + 1] & 255) << 16) | ((h[o + 2] & 255) << 8) | (h[o + 3] & 255);
  return String(n % 1000000).padStart(6, '0');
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

  // ---- C1: console themes from the top bar
  const themeSel = page.locator('.top .themesel');
  await until(st[0] + 0.5);
  await hoverEl(page, themeSel, { moveMs: 650 });
  await until(st[0] + 1.2);
  await themeSel.selectOption('dark'); await sleep(900);
  await themeSel.selectOption('blue'); await sleep(900);
  await themeSel.selectOption('azure'); await sleep(900);
  await themeSel.selectOption('auto'); await sleep(700);
  await themeSel.selectOption('light'); await sleep(700);
  await hoverEl(page, themeSel, { moveMs: 350 });

  // ---- C2: Your account -> two-step verification
  await until(st[1] + 0.3);
  const who = page.locator('#who');
  await hoverEl(page, who, { moveMs: 650 });
  await until(st[1] + 1.0);
  await clickEl(page, who, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#pwDlg[open]', { timeout: 5000 }).catch(() => {});
  await page.waitForSelector('#tfaStart', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[1] + 2.3);
  { const b = await boxOf(page.locator('#tfaBox')); await glide(page, b.x - 100, b.y + 20, 600); }
  await until(st[1] + 3.0);
  await hoverEl(page, page.locator('#tfaStart'), { moveMs: 550 });
  await until(st[1] + 3.7);
  await clickEl(page, page.locator('#tfaStart'), { moveMs: 220, pre: 100 });
  await page.waitForSelector('#tfaBox svg', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[1] + 4.7);
  { const b = await boxOf(page.locator('#tfaBox svg')); await glide(page, b.x + 40, b.y - 40, 650); }
  const secret = (await page.locator('#tfaBox .mono').innerText()).replace(/\s+/g, '');
  const code = totp(secret);
  const codeInp = page.locator('#tfaCode');
  await until(st[1] + 5.6);
  await clickEl(page, codeInp, { moveMs: 550, pre: 90 });
  await codeInp.pressSequentially(code, { delay: 85 });
  await sleep(250);
  await until(st[1] + 6.7);
  const tfaConfirm = page.locator('#tfaOn button');
  await hoverEl(page, tfaConfirm, { moveMs: 500 });
  await until(st[1] + 7.3);
  await clickEl(page, tfaConfirm, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#tfaBox .tag.ok', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[1] + 8.3);
  await hoverEl(page, page.locator('#tfaBox .tag.ok'), { moveMs: 550 });

  // ---- C3: Collaborators tab, project roles, role change
  await until(st[2] + 0.2);
  await clickEl(page, page.locator('#pwDlg button[data-close]').first(), { moveMs: 550, pre: 100 });
  await sleep(500);
  const teamTab = page.locator('button[data-t="team"]').first();
  await until(st[2] + 1.1);
  await hoverEl(page, teamTab, { moveMs: 550 });
  await until(st[2] + 1.8);
  await clickEl(page, teamTab, { moveMs: 220, pre: 100 });
  await page.waitForFunction(() => document.querySelectorAll('#pane [data-mrole]').length >= 2, null, { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[2] + 2.9);
  { const b = await boxOf(page.locator('#pane > p.note').first()); await glide(page, b.x - 210, b.y + 2, 650); }
  await until(st[2] + 4.1);
  { const sel = page.locator('#pane [data-mrole]').first(); const b = await boxOf(sel); await glide(page, b.x, b.y, 600); }
  await until(st[2] + 5.0);
  const marcoSel = page.locator('#pane [data-mrole]').nth(1);
  await hoverEl(page, marcoSel, { moveMs: 550 });
  await until(st[2] + 5.8);
  await marcoSel.selectOption('tester');
  await sleep(900);
  await until(st[2] + 6.9);
  await hoverEl(page, page.locator('#pane [data-mrole]').nth(1), { moveMs: 500 });

  // ---- C4: Open as dialog
  await until(st[3] + 0.3);
  const openAsBtn = page.locator('button[data-a="openas"]').first();
  await hoverEl(page, openAsBtn, { moveMs: 600 });
  await until(st[3] + 1.0);
  await clickEl(page, openAsBtn, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#asDlg[open]', { timeout: 5000 }).catch(() => {});
  await page.waitForSelector('#asDlg [data-aslogin]', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[3] + 2.3);
  { const b = await boxOf(page.locator('#asDlg p.note')); await glide(page, b.x - 110, b.y + 2, 600); }
  await until(st[3] + 3.2);
  { const b = await boxOf(page.locator('#asDlg [data-aslogin]').first()); await glide(page, b.x - 150, b.y, 600); }
  await until(st[3] + 4.2);
  { const b = await boxOf(page.locator('#asDlg [data-aslogin]').nth(2)); await glide(page, b.x - 150, b.y, 650); }
  await until(st[3] + 5.2);
  { const b = await boxOf(page.locator('#asDlg [data-aslogin]').last()); await glide(page, b.x - 120, b.y, 600); }

  // ---- C5: System > Activity (audit log)
  await until(st[4] + 0.2);
  await clickEl(page, page.locator('#asDlg button[data-close]').first(), { moveMs: 550, pre: 100 });
  await sleep(450);
  const sysBtn = page.locator('#sysBtn');
  await until(st[4] + 1.0);
  await hoverEl(page, sysBtn, { moveMs: 600 });
  await until(st[4] + 1.6);
  await clickEl(page, sysBtn, { moveMs: 220, pre: 100 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-st]').length > 5, null, { timeout: 8000 }).catch(() => {});
  await sleep(700);
  const actTab = page.locator('button[data-st="registro"]');
  await until(st[4] + 2.7);
  await hoverEl(page, actTab, { moveMs: 600 });
  await until(st[4] + 3.4);
  await clickEl(page, actTab, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#auList .aud', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[4] + 4.6);
  await hoverEl(page, page.locator('#auList .aud').first(), { moveMs: 650, dx: -190 });
  await until(st[4] + 6.1);
  { const b = await boxOf(page.locator('#auList .aud').first().locator('span.tag')); await glide(page, b.x, b.y + 2, 550); }
  await until(st[4] + 7.4);
  { const b = await boxOf(page.locator('#auList .aud').nth(1)); await glide(page, b.x - 170, b.y + 2, 600); }
  await until(st[4] + 8.8);
  { const b = await boxOf(page.locator('#auList .aud').nth(2)); await glide(page, b.x - 150, b.y + 2, 600); }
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
