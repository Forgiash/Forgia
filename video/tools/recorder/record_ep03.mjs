// Episode 3 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: Backup tab -> Back up production now -> Project tab (automatic backups + off-site SFTP)
// -> Backup tab -> Restore here -> Confirm -> Build tab -> Backup tab (import from Odoo.sh note).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep03');
const VO = path.join(WORK, 'vo_ep03', 'timings.json');
const CONSOLE_URL = 'http://127.0.0.1:8000/#/p/1';
const CONSOLE_TOKEN = 'f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3';

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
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
  const n = Math.max(6, Math.round(ms / 16));
  for (let i = 1; i <= n; i++) {
    const k = i / n;
    const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    await page.mouse.move(from.x + (x - from.x) * e, from.y + (y - from.y) * e);
    await sleep(16);
  }
}

async function clickAt(page, x, y) {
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
  await clickAt(page, b.x, b.y);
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
  }, CONSOLE_TOKEN);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });

  const t0 = Date.now();
  await page.goto(CONSOLE_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await sleep(800);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  const tabBtn = (name) => page.locator('button[data-t]').filter({ hasText: new RegExp('^' + name + '$') }).first();
  const scrollToSel = (sel, block = 'center') => page.evaluate(([s, b]) => { const el = document.querySelector(s); if (el) el.scrollIntoView({ block: b, behavior: 'smooth' }); }, [sel, block]);
  console.log(`[console] lead=${lead.toFixed(2)}s, scene end=${end.toFixed(2)}s`);

  await page.mouse.move(1320, 720);

  // ---- C1: open the Backup tab, look at the existing backups
  await until(st[0] + 0.8);
  await hoverEl(page, tabBtn('Backup'), { moveMs: 700 });
  await until(st[0] + 3.1);
  await tabBtn('Backup').click();
  await sleep(900);
  await until(st[0] + 4.6);
  await hoverEl(page, page.locator('#pane button[data-r]').first(), { moveMs: 700, dx: -260 });

  // ---- C2: Back up production now
  await until(st[1] + 0.2);
  const bkBtn = page.locator('#pane button[data-a="bk"]');
  await hoverEl(page, bkBtn, { moveMs: 700 });
  await until(st[1] + 1.5);
  await clickEl(page, bkBtn, { moveMs: 250, pre: 100 });
  await page.waitForFunction(() => document.querySelectorAll('#pane button[data-r]').length >= 2, null, { timeout: 15000 }).catch(() => {});
  await sleep(700);
  await until(st[1] + 3.6);
  { const b = await boxOf(page.locator('#pane button[data-r]').first()); await glide(page, b.x - 220, b.y + 2, 650); }
  await until(st[1] + 5.2);
  { const b = await boxOf(page.locator('#pane button[data-r]').first()); await glide(page, b.x - 120, b.y - 18, 550); }

  // ---- C3: Project tab -> automatic backups (frequency, time, keep days, staging)
  await until(st[2] + 1.0);
  await hoverEl(page, tabBtn('Project'), { moveMs: 550 });
  await until(st[2] + 1.9);
  await tabBtn('Project').click();
  await sleep(900);
  await until(st[2] + 3.2);
  await scrollToSel('#bFreq');
  await sleep(800);
  await until(st[2] + 5.0);
  await hoverEl(page, page.locator('#bFreq'), { moveMs: 650 });
  await until(st[2] + 6.6);
  await hoverEl(page, page.locator('#bHour'), { moveMs: 500 });
  await until(st[2] + 8.0);
  await hoverEl(page, page.locator('#bKeep'), { moveMs: 500 });
  await until(st[2] + 9.6);
  await hoverEl(page, page.locator('#bStaging'), { moveMs: 500, dx: -20 });
  await until(st[2] + 10.9);
  await scrollToSel('#pane .oName, #pane button[data-a="offadd"], #pane .off', 'center').catch(() => {});
  await page.evaluate(() => { const b = [...document.querySelectorAll('#pane button')].find(x => /Add destination/.test(x.innerText)); if (b) b.scrollIntoView({ block: 'center', behavior: 'smooth' }); });

  // ---- C4: add an off-site destination
  const addDest = page.locator('#pane button').filter({ hasText: /Add destination/ });
  await until(st[3] + 0.4);
  await hoverEl(page, addDest, { moveMs: 650 });
  await until(st[3] + 2.6);
  await addDest.click();
  await sleep(600);
  await until(st[3] + 3.8);
  { const b = await boxOf(page.locator('#pane .oName')); await glide(page, b.x, b.y, 550); }

  // ---- C5: SFTP fields: name, address, user, password
  await until(st[4] + 0.3);
  await clickEl(page, page.locator('#pane .oName'), { moveMs: 300, pre: 90 });
  await page.locator('#pane .oName').pressSequentially('Office NAS', { delay: 55 });
  await until(st[4] + 2.3);
  await clickEl(page, page.locator('#pane .oHost'), { moveMs: 420, pre: 90 });
  await page.locator('#pane .oHost').pressSequentially('nas.example.com', { delay: 42 });
  await until(st[4] + 4.6);
  await clickEl(page, page.locator('#pane .oUser'), { moveMs: 420, pre: 90 });
  await page.locator('#pane .oUser').pressSequentially('forgia', { delay: 50 });
  await until(st[4] + 6.0);
  await clickEl(page, page.locator('#pane .oPass'), { moveMs: 420, pre: 90 });
  await page.locator('#pane .oPass').pressSequentially('demo-password', { delay: 38 });
  await until(st[4] + 7.5);
  await hoverEl(page, page.locator('#pane button').filter({ hasText: /^Test connection$/ }), { moveMs: 600 });

  // ---- C6: Save -> toast "Saved"
  await until(st[5] + 0.3);
  const saveBtn = page.locator('#pSet button.pri').filter({ hasText: /^Save$/ });
  const saveLoc = (await saveBtn.count()) ? saveBtn : page.locator('#pane button').filter({ hasText: /^Save$/ });
  await hoverEl(page, saveLoc, { moveMs: 650 });
  await until(st[5] + 1.7);
  await clickEl(page, saveLoc, { moveMs: 250, pre: 100 });
  await sleep(900);
  await until(st[5] + 3.4);
  { const b = await boxOf(page.locator('#pane .oName')); await glide(page, b.x, b.y - 6, 550); }
  await until(st[5] + 4.8);
  { const b = await boxOf(page.locator('#pane .oHost')); await glide(page, b.x, b.y, 500); }

  // ---- C7: back to the Backup tab -> Restore here
  await until(st[6] + 0.2);
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
  await sleep(800);
  await until(st[6] + 1.6);
  await hoverEl(page, tabBtn('Backup'), { moveMs: 500 });
  await until(st[6] + 2.3);
  await tabBtn('Backup').click();
  await sleep(900);
  await until(st[6] + 3.6);
  { const b = await boxOf(page.locator('#pane button[data-r]').first()); await glide(page, b.x - 200, b.y - 22, 600); }
  await until(st[6] + 5.0);
  { const b = await boxOf(page.locator('#pane button[data-r]').first()); await glide(page, b.x, b.y, 500); }
  await until(st[6] + 6.9);
  await clickEl(page, page.locator('#pane button[data-r]').first(), { moveMs: 250, pre: 120 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(500);

  // ---- C8: restore dialog -> Confirm
  await until(st[7] + 0.4);
  await hoverEl(page, page.locator('#askForm .note, #askP').first(), { moveMs: 600, dx: 40 });
  await until(st[7] + 3.0);
  const confirm = page.locator('#askForm button.pri').first();
  await hoverEl(page, confirm, { moveMs: 650 });
  await until(st[7] + 4.5);
  await clickEl(page, confirm, { moveMs: 250, pre: 100 });
  // console switches to the Build log tab: move to the Build tab straight away
  await page.waitForFunction(() => [...document.querySelectorAll('button[data-t]')].some(b => b.getAttribute('aria-selected') === 'true' && b.textContent.trim() === 'Build log'), null, { timeout: 8000 }).catch(() => {});
  await sleep(550);
  const buildTab = page.locator('button[data-t]').filter({ hasText: /^Build$/ });
  for (let i = 0; i < 8; i++) {
    const sel = await page.evaluate(() => [...document.querySelectorAll('button[data-t]')].find(b => b.textContent.trim() === 'Build')?.getAttribute('aria-selected'));
    if (sel === 'true') break;
    await buildTab.click({ force: true }).catch(() => {});
    await sleep(300);
  }
  await sleep(350);

  // ---- C9: restore build in the Build tab, then the backup list is still there
  await until(st[8] + 0.4);
  await hoverEl(page, page.locator('button.lnk').first(), { moveMs: 600, dx: -40 });
  await until(st[8] + 2.2);
  { const b = await boxOf(page.locator('button.lnk').first()); await glide(page, b.x - 250, b.y - 16, 600); }
  await until(st[8] + 3.9);
  await hoverEl(page, tabBtn('Backup'), { moveMs: 500 });
  await until(st[8] + 4.6);
  await tabBtn('Backup').click();
  await sleep(800);
  await until(st[8] + 5.3);
  { const b = await boxOf(page.locator('#pane button[data-r]').first()); await glide(page, b.x - 230, b.y - 20, 550); }

  // ---- C10: footnote: import from Odoo.sh
  await until(st[9] + 0.3);
  const impLink = page.locator('#pane a[data-sysimp]').first();
  await hoverEl(page, impLink, { moveMs: 750 });
  await until(st[9] + 3.2);
  { const b = await boxOf(impLink); await glide(page, b.x - 120, b.y + 2, 500); }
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
