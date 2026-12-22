// Episode 19 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: backup (production Backup tab: Back up production now, progress bar, completed backup in the list) ->
// notes (version number -> What's new in Forgia dialog) -> check (System Status containers, project and backup list, Restore here).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep21');
const VO = path.join(WORK, 'vo_ep21', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep21_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep21_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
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

async function openAt(browser, dir, hashPath, readyFn) {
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

// ------------------------------------------------------------------ helpers

const toastText = async page => (await page.locator('#toasts .toast').last().innerText().catch(() => '')).replace(/\s+/g, ' ').trim();
const curBranch = page => page.evaluate(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() || '');

async function mainScrollTo(page, y, dur = 480) {
  await page.evaluate(([y, dur]) => new Promise(res => {
    const main = document.querySelector('#main');
    if (!main) return res();
    y = Math.max(0, Math.min(y, main.scrollHeight - main.clientHeight));
    const start = main.scrollTop;
    if (Math.abs(y - start) < 2) return res();
    const t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      main.scrollTop = start + (y - start) * e;
      if (k < 1) requestAnimationFrame(step); else { main.scrollTop = y; res(); }
    };
    requestAnimationFrame(step);
  }), [y, dur]);
  await sleep(140);
}

// ------------------------------------------------------------------ scenes

async function recordBackup(browser) {
  const scene = 'backup';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, `#/p/${info.pid}/b/${info.main}`,
    p => p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 }));
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: production, Backup tab, Back up production now
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 440, dx: 50 });
  await until(st[0] + 0.75);
  await hoverEl(page, page.locator('button[data-t="backup"]'), { moveMs: 440 });
  await until(st[0] + 1.2);
  await clickEl(page, page.locator('button[data-t="backup"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('[data-a="bk"]', { timeout: 10000 });
  await sleep(600);
  mark('backup tab open');
  await until(st[0] + 2.15);
  await hoverEl(page, page.locator('#pane > p.note').first(), { moveMs: 440, dx: -140, dy: -6 });
  await until(st[0] + 2.8);
  await glide(page, 620, 365, 440);      // Scheduled · main
  await until(st[0] + 3.45);
  await glide(page, 650, 433, 440);      // Before deploy · main
  await until(st[0] + 4.1);
  await hoverEl(page, page.locator('[data-a="bk"]'), { moveMs: 460, dx: 20 });
  await until(st[0] + 4.85);
  await glide(page, 1500, 430, 480);     // Restore here / Delete on the right
  await until(st[0] + 5.45);
  await hoverEl(page, page.locator('[data-a="bk"]'), { moveMs: 460, dx: 10 });
  mark('before click: ' + await page.locator('[data-a="bk"]').innerText());

  // sentence 2: progress bar: phase, data written, elapsed time
  await clickEl(page, page.locator('[data-a="bk"]'), { moveMs: 100, pre: 40 });
  await page.waitForSelector('#bkProg:not([hidden])', { timeout: 5000 }).catch(() => {});
  mark('progress start: ' + await page.locator('#bkTxt').innerText().catch(() => ''));
  await until(st[1] + 0.35);
  await hoverEl(page, page.locator('#bkProg'), { moveMs: 440, dx: -120, dy: 6 });
  await until(st[1] + 1.2);
  await glide(page, 520, 300, 460);
  mark('progress: ' + await page.locator('#bkTxt').innerText().catch(() => ''));
  await until(st[1] + 2.1);
  await glide(page, 560, 232, 460);      // disabled Back up production now button
  await until(st[1] + 2.85);
  await glide(page, 660, 300, 460);
  mark('progress: ' + await page.locator('#bkTxt').innerText().catch(() => ''));
  await until(st[1] + 3.7);
  await hoverEl(page, page.locator('#bkProg'), { moveMs: 440, dx: -80, dy: 4 });
  await until(st[1] + 4.45);
  await glide(page, 480, 300, 440);
  await page.waitForFunction(() => document.querySelectorAll('#pane ul.hist li').length >= 3 && document.querySelector('#bkProg')?.hidden, null, { timeout: 12000 }).catch(() => {});
  mark('backup done: ' + await toastText(page));
  await until(Math.max(st[1] + 5.8, rel() + 0.15));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 60, dy: -8 });
  await until(Math.max(st[1] + 6.7, rel() + 0.1));
  await hoverEl(page, page.locator('#toasts .toast').last(), { moveMs: 440, dx: -70 }).catch(() => {});

  // sentence 3: the backup in the list, scheduled ones, Restore here
  await until(Math.max(st[2] + 0.15, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 40, dy: -12 });
  await until(Math.max(st[2] + 0.9, rel() + 0.1));
  await glide(page, 700, 400, 460);      // date and size under Manual · main
  await until(Math.max(st[2] + 1.6, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(1), { moveMs: 480, dx: 40, dy: -12 });   // Scheduled
  await until(Math.max(st[2] + 2.35, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(2), { moveMs: 480, dx: 40, dy: -12 });   // Before deploy
  await until(Math.max(st[2] + 3.1, rel() + 0.1));
  await glide(page, 760, 365, 460);      // Scheduled · main
  await until(Math.max(st[2] + 3.75, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li button[data-r]').first(), { moveMs: 460 });
  await until(Math.max(st[2] + 4.55, rel() + 0.1));
  await glide(page, 1420, 376, 460);     // Restore here (first row)
  await until(Math.max(st[2] + 5.3, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li button[data-r]').nth(1), { moveMs: 460 });
  await until(Math.max(st[2] + 6.05, rel() + 0.1));
  await glide(page, 800, 520, 440);      // note at the bottom
  await until(end + 0.05);
  await glide(page, 900, 420, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordNotes(browser) {
  const scene = 'notes';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, `#/p/${info.pid}/b/${info.main}`,
    p => p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 }));
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: click the version number, What's new in Forgia
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 440, dx: 50 });
  await until(st[0] + 0.8);
  await hoverEl(page, page.locator('#verBtn'), { moveMs: 460 });
  await until(st[0] + 1.25);
  await clickEl(page, page.locator('#verBtn'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#verDlg[open]', { timeout: 6000 });
  await sleep(550);
  mark('news dialog open');
  await until(st[0] + 2.3);
  await hoverEl(page, page.locator('#verT'), { moveMs: 460, dx: 40 });
  await until(st[0] + 2.95);
  await hoverEl(page, page.locator('#verBody h3').first(), { moveMs: 460, dx: 20 });
  await until(st[0] + 3.55);
  await hoverEl(page, page.locator('#verBody p.note').first(), { moveMs: 440, dx: -30 });
  await until(st[0] + 4.1);
  await glide(page, 640, 272, 460);      // first bullet
  await until(st[0] + 4.75);
  await glide(page, 700, 320, 460);      // What's new window
  await until(st[0] + 5.35);
  await glide(page, 680, 366, 440);      // Manuals 1.1.2

  // sentence 2: what changed, what is new, what to do before upgrading; GitHub releases
  await until(st[1] + 0.15);
  await hoverEl(page, page.locator('#verBody h4').first(), { moveMs: 440, dx: 30 });
  await until(st[1] + 0.8);
  await glide(page, 700, 470, 460);      // production, staging...
  await until(st[1] + 1.45);
  await glide(page, 720, 515, 440);      // automatic backups...
  await until(st[1] + 2.1);
  await glide(page, 700, 560, 440);      // import from Odoo.sh
  await until(st[1] + 2.75);
  await glide(page, 700, 604, 440);      // roles, two-step, SSH
  await until(st[1] + 3.4);
  await glide(page, 690, 646, 440);      // online editor
  await until(st[1] + 4.0);
  await scrollEl(page, '#verBody', 9999, 520);
  await until(st[1] + 4.7);
  await hoverEl(page, page.locator('#verBody p.note').last(), { moveMs: 440, dx: -60, dy: -6 });
  await until(st[1] + 5.45);
  await scrollEl(page, '#verBody', 0, 520);
  await until(st[1] + 6.15);
  await hoverEl(page, page.locator('#verBody h3').first(), { moveMs: 460, dx: 30 });
  await until(st[1] + 6.85);
  await glide(page, 720, 275, 460);
  await until(st[1] + 7.5);
  await hoverEl(page, page.locator('#verDlg [data-close]'), { moveMs: 460 });
  await until(end + 0.05);
  await glide(page, 780, 470, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordCheck(browser) {
  const scene = 'check';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/sys',
    async p => {
      await p.waitForSelector('button[data-st="stato"]', { timeout: 20000 });
      await p.waitForFunction(() => document.querySelectorAll('#sysPane .row2').length >= 3, null, { timeout: 15000 });
    });
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const tiles = page.locator('#sysStats > div');
  const rows = page.locator('#sysPane .row2');

  // sentence 1: System, Status: containers running, free space, version
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('#main h1').first(), { moveMs: 440, dx: 40 });
  await until(st[0] + 0.8);
  await hoverEl(page, tiles.nth(0), { moveMs: 440, dx: -110, dy: 10 });
  await until(st[0] + 1.4);
  await hoverEl(page, tiles.nth(1), { moveMs: 440, dx: -80, dy: 10 });
  await until(st[0] + 2.0);
  await hoverEl(page, tiles.nth(2), { moveMs: 440, dx: -60, dy: 10 });
  await until(st[0] + 2.6);
  await hoverEl(page, tiles.nth(3), { moveMs: 440, dx: -40, dy: 10 });
  await until(st[0] + 3.2);
  await glide(page, 1450, 290, 460);
  await until(st[0] + 3.85);
  await hoverEl(page, rows.nth(0), { moveMs: 460, dx: -120, dy: -6 });
  await until(st[0] + 4.5);
  await hoverEl(page, rows.nth(1), { moveMs: 440, dx: -120, dy: -6 });
  await until(st[0] + 5.1);
  await hoverEl(page, rows.nth(2), { moveMs: 440, dx: -120, dy: -6 });
  await until(st[0] + 5.7);
  await hoverEl(page, rows.nth(3), { moveMs: 440, dx: -120, dy: -6 });
  await until(st[0] + 6.3);
  await hoverEl(page, rows.nth(4), { moveMs: 440, dx: -120, dy: -6 });
  await until(st[0] + 6.9);
  await glide(page, 360, 187, 460);      // Forgia 1.1.2 · VPS up ... · 16 CPUs

  // sentence 2: open the project: production answers, branches green, last build, backup in the list
  await until(Math.max(st[1] + 0.1, rel() + 0.1));
  await hoverEl(page, page.locator('a.back').first(), { moveMs: 460 });
  await until(Math.max(st[1] + 0.45, rel() + 0.1));
  await clickEl(page, page.locator('a.back').first(), { moveMs: 110, pre: 60 });
  await page.waitForSelector('button.plink', { timeout: 10000 });
  await sleep(650);
  mark('projects list');
  await until(Math.max(st[1] + 1.25, rel() + 0.1));
  await hoverEl(page, page.locator('button.plink').first(), { moveMs: 460, dx: 60 });
  await until(Math.max(st[1] + 1.7, rel() + 0.1));
  await clickEl(page, page.locator('button.plink').first(), { moveMs: 110, pre: 60 });
  await page.waitForFunction(() => document.querySelectorAll('#side button.bb').length > 0 && document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 10000 });
  await sleep(700);
  if ((await curBranch(page)) !== 'main') {
    await page.locator(`#side button.bb[data-b="${info.main}"]`).click();
    await page.waitForFunction(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() === 'main', null, { timeout: 8000 }).catch(() => {});
    await sleep(500);
  }
  mark('project open: ' + await curBranch(page));
  await until(Math.max(st[1] + 2.75, rel() + 0.1));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.main}"]`), { moveMs: 440, dx: 80 });
  await until(Math.max(st[1] + 3.35, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 60, dy: -10 });
  await until(Math.max(st[1] + 4.0, rel() + 0.1));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.invoicing}"]`), { moveMs: 440, dx: 80 });
  await until(Math.max(st[1] + 4.5, rel() + 0.1));
  await hoverEl(page, page.locator('button[data-t="backup"]'), { moveMs: 440 });
  await until(Math.max(st[1] + 4.9, rel() + 0.1));
  await clickEl(page, page.locator('button[data-t="backup"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('[data-a="bk"]', { timeout: 10000 });
  await sleep(650);
  mark('backup tab open');
  await until(Math.max(st[1] + 5.7, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 50, dy: -12 });
  await until(Math.max(st[1] + 6.3, rel() + 0.1));
  await glide(page, 760, 400, 460);

  // sentence 3: Restore here brings production back
  await until(Math.max(st[2] + 0.15, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li button[data-r]').first(), { moveMs: 480 });
  await until(Math.max(st[2] + 0.85, rel() + 0.1));
  await glide(page, 850, 375, 460);
  await until(Math.max(st[2] + 1.6, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(1), { moveMs: 480, dx: 40, dy: -12 });
  await until(Math.max(st[2] + 2.35, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li button[data-r]').first(), { moveMs: 460 });
  await until(Math.max(st[2] + 3.1, rel() + 0.1));
  await glide(page, 900, 520, 440);
  await until(end + 0.05);
  await glide(page, 1040, 430, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['backup', 'notes', 'check'];
const FUNCS = { backup: recordBackup, notes: recordNotes, check: recordCheck };

fs.mkdirSync(REC, { recursive: true });
const metaFile = path.join(REC, 'rec.json');
const meta = fs.existsSync(metaFile) && only.length ? JSON.parse(fs.readFileSync(metaFile, 'utf8')) : {};
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--force-device-scale-factor=1', '--lang=en-US'] });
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
