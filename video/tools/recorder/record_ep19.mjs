// Episode 19 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: keep (feature/invoicing: Database between builds -> Keep the database and update the modules,
// Save, Rebuild) -> modules (feature/report: Only a list of modules, Tests Always, Test tags, Save, Rebuild) ->
// version (feature/report: Odoo version 20.0, confirm, recreated database, Build tab).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep19');
const VO = path.join(WORK, 'vo_ep19', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep19_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep19_demo.json');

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

// ------------------------------------------------------------------ scenes

async function openBranch(browser, dir, branchId) {
  return openAt(browser, dir, `#/p/${info.pid}/b/${branchId}`, async p => {
    await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  });
}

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
  await sleep(120);
}

async function waitLogEnd(page, timeout = 18000) {
  await page.waitForFunction(() => /Failed|Succeeded|Warnings/i.test(document.querySelector('#logH')?.textContent || ''), null, { timeout }).catch(() => {});
}

async function recordKeep(browser) {
  const scene = 'keep';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir, info.invoicing, 'branch');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: on feature/invoicing, open the Branch tab
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 460, dx: 50 });
  await until(st[0] + 0.85);
  await hoverEl(page, page.locator('button[data-t="branch"]'), { moveMs: 420 });
  await until(st[0] + 1.35);
  await clickEl(page, page.locator('button[data-t="branch"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sDb', { timeout: 8000 });
  await page.waitForTimeout(650);
  mark('branch tab open');
  await until(Math.max(st[0] + 2.2, rel() + 0.1));
  await hoverEl(page, page.locator('#sDb'), { moveMs: 480, dx: -80 });
  await until(Math.max(st[0] + 3.2, rel() + 0.1));
  await glide(page, 780, 455, 480);
  await until(Math.max(st[0] + 4.2, rel() + 0.1));
  await hoverEl(page, page.locator('fieldset.devopt legend'), { moveMs: 460, dx: 20 });
  await until(Math.max(st[0] + 4.9, rel() + 0.1));
  await glide(page, 760, 610, 460);

  // sentence 2: choose Keep the database and update the modules, Save
  await until(Math.max(st[1] + 0.15, rel() + 0.1));
  await hoverEl(page, page.locator('#sDb'), { moveMs: 460, dx: -110 });
  await until(Math.max(st[1] + 0.6, rel() + 0.1));
  await page.locator('#sDb').selectOption('keep');
  await sleep(350);
  mark('keep selected');
  await until(Math.max(st[1] + 1.35, rel() + 0.25));
  await glide(page, 620, 512, 420);
  await until(Math.max(st[1] + 1.9, rel() + 0.1));
  await mainScrollTo(page, 728, 560);
  await sleep(250);
  await until(Math.max(st[1] + 2.55, rel() + 0.1));
  await hoverEl(page, page.locator('#brSet button.pri'), { moveMs: 480 });
  await until(Math.max(st[1] + 3.1, rel() + 0.1));
  await clickEl(page, page.locator('#brSet button.pri'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#toasts .toast', { timeout: 6000 });
  mark('saved: ' + (await page.locator('#toasts .toast').first().innerText()).replace(/\s+/g, ' '));
  await until(Math.max(st[1] + 3.85, rel() + 0.25));
  await hoverEl(page, page.locator('#toasts .toast').first(), { moveMs: 460, dx: -70 }).catch(() => {});
  await until(Math.max(st[1] + 4.7, rel() + 0.1));
  await glide(page, 820, 560, 420);

  // sentence 3: Rebuild, the database stays and the modules are updated
  await until(Math.max(st[2] - 0.05, rel() + 0.05));
  await mainScrollTo(page, 0, 560);
  await sleep(250);
  await until(Math.max(st[2] + 0.55, rel() + 0.1));
  const rebuild = page.locator('[data-a="rebuild"]');
  await hoverEl(page, rebuild, { moveMs: 460 });
  await until(Math.max(st[2] + 1.05, rel() + 0.1));
  await clickEl(page, rebuild, { moveMs: 110, pre: 60 });
  mark('rebuild clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(400);
  await until(Math.max(st[2] + 1.95, rel() + 0.1));
  await hoverEl(page, page.locator('#logT'), { moveMs: 480, dx: -140, dy: 55 });
  await until(Math.max(st[2] + 2.85, rel() + 0.1));
  await glide(page, 640, 412, 480);      // Development: database kept between builds
  await until(Math.max(st[2] + 3.65, rel() + 0.1));
  await glide(page, 700, 432, 440);      // the $ odoo -u command
  await waitLogEnd(page);
  mark('build succeeded');
  await until(Math.max(st[2] + 4.45, rel() + 0.15));
  await glide(page, 600, 564, 460);      // Service started
  await until(Math.max(st[2] + 5.2, rel() + 0.1));
  await glide(page, 560, 608, 420);      // Build finished
  await until(end + 0.05);
  await glide(page, 980, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordModules(browser) {
  const scene = 'modules';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir, info.report, 'branch');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: on feature/report, Modules to install -> Only a list of modules
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 440, dx: 50 });
  await until(st[0] + 0.85);
  await hoverEl(page, page.locator('button[data-t="branch"]'), { moveMs: 420 });
  await until(st[0] + 1.3);
  await clickEl(page, page.locator('button[data-t="branch"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sInstMode', { timeout: 8000 });
  await page.waitForTimeout(650);
  mark('branch tab open');
  await until(Math.max(st[0] + 2.15, rel() + 0.1));
  await hoverEl(page, page.locator('#sInstMode'), { moveMs: 480, dx: -80 });
  await until(Math.max(st[0] + 2.9, rel() + 0.1));
  await page.locator('#sInstMode').selectOption('list');
  await sleep(420);
  mark('list mode');
  await until(Math.max(st[0] + 3.6, rel() + 0.3));
  await hoverEl(page, page.locator('#sModsL'), { moveMs: 440, dx: -70, dy: -12 });
  await until(Math.max(st[0] + 4.4, rel() + 0.1));
  await glide(page, 640, 746, 460);
  await until(Math.max(st[0] + 5.3, rel() + 0.1));
  await hoverEl(page, page.locator('#sInstMode'), { moveMs: 460, dx: -70 });
  await until(Math.max(st[0] + 6.1, rel() + 0.1));
  await glide(page, 760, 660, 440);

  // sentence 2: type sale_management,acme_reports
  await until(Math.max(st[1] + 0.15, rel() + 0.1));
  await hoverEl(page, page.locator('#sMods'), { moveMs: 440, dx: -120 });
  await until(Math.max(st[1] + 0.55, rel() + 0.1));
  await clickEl(page, page.locator('#sMods'), { moveMs: 100, pre: 50 });
  await page.locator('#sMods').pressSequentially('sale_management,acme_reports', { delay: 46 });
  mark('modules typed');
  await until(Math.max(st[1] + 3.05, rel() + 0.3));
  await hoverEl(page, page.locator('#sModsL + p.note'), { moveMs: 460, dx: -110, dy: 8 });
  await until(Math.max(st[1] + 4.3, rel() + 0.2));
  await glide(page, 700, 792, 480);
  await until(Math.max(st[1] + 5.4, rel() + 0.2));
  await glide(page, 780, 812, 460);
  await until(Math.max(st[1] + 6.4, rel() + 0.2));
  await hoverEl(page, page.locator('#sMods'), { moveMs: 440, dx: -130 });
  await until(Math.max(st[1] + 7.3, rel() + 0.2));
  await hoverEl(page, page.locator('#sInstMode'), { moveMs: 440, dx: -90 });
  await until(Math.max(st[1] + 8.3, rel() + 0.2));
  await hoverEl(page, page.locator('#sModsL + p.note'), { moveMs: 460, dx: -60 });
  await until(Math.max(st[1] + 9.2, rel() + 0.2));
  await hoverEl(page, page.locator('#sModsL + p.note'), { moveMs: 460, dx: -120, dy: 20 });

  // sentence 3: Tests -> Always, Test tags -> /acme_reports
  await until(Math.max(st[2] + 0.05, rel() + 0.05));
  await mainScrollTo(page, 260, 500);
  await sleep(250);
  await until(Math.max(st[2] + 0.65, rel() + 0.1));
  await hoverEl(page, page.locator('#sTestMode'), { moveMs: 460, dx: -90 });
  await until(Math.max(st[2] + 1.15, rel() + 0.1));
  await page.locator('#sTestMode').selectOption('on');
  await sleep(350);
  mark('tests always');
  await until(Math.max(st[2] + 1.85, rel() + 0.3));
  await glide(page, 620, 620, 420);
  await until(Math.max(st[2] + 2.5, rel() + 0.1));
  await hoverEl(page, page.locator('#sTags'), { moveMs: 460, dx: -140 });
  await until(Math.max(st[2] + 2.9, rel() + 0.1));
  await clickEl(page, page.locator('#sTags'), { moveMs: 100, pre: 50 });
  await page.locator('#sTags').pressSequentially('/acme_reports', { delay: 55 });
  mark('tags typed');
  await until(Math.max(st[2] + 4.45, rel() + 0.35));
  await glide(page, 640, 680, 460);
  await until(Math.max(st[2] + 5.25, rel() + 0.1));
  await hoverEl(page, page.locator('#sTags'), { moveMs: 440, dx: -60, dy: -6 });
  await until(Math.max(st[2] + 5.95, rel() + 0.1));
  await mainScrollTo(page, 900, 540);
  await sleep(250);
  await until(Math.max(st[2] + 6.55, rel() + 0.1));
  await mainScrollTo(page, 815, 420);
  await sleep(220);

  // sentence 4: Save and Rebuild
  await until(Math.max(st[3] + 0.1, rel() + 0.05));
  const save = page.locator('#brSet button.pri');
  await hoverEl(page, save, { moveMs: 460 });
  await until(Math.max(st[3] + 0.55, rel() + 0.1));
  await clickEl(page, save, { moveMs: 110, pre: 60 });
  await page.waitForSelector('#toasts .toast', { timeout: 6000 });
  mark('saved: ' + (await page.locator('#toasts .toast').first().innerText()).replace(/\s+/g, ' '));
  await until(Math.max(st[3] + 1.25, rel() + 0.25));
  await mainScrollTo(page, 0, 540);
  await sleep(200);
  await until(Math.max(st[3] + 1.8, rel() + 0.15));
  const rebuild = page.locator('[data-a="rebuild"]');
  await hoverEl(page, rebuild, { moveMs: 460 });
  await until(Math.max(st[3] + 2.2, rel() + 0.15));
  await clickEl(page, rebuild, { moveMs: 110, pre: 60 });
  mark('rebuild clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(350);
  await until(Math.max(st[3] + 2.95, rel() + 0.2));
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -140, dy: 40 });
  await waitLogEnd(page);
  mark('build succeeded');
  await until(Math.max(st[3] + 3.75, rel() + 0.15));
  await scrollEl(page, '#logT', 'top', 650);
  await until(Math.max(st[3] + 4.2, rel() + 0.15));
  await glide(page, 560, 430, 440);   // Development: new database / Modules chosen
  await until(Math.max(st[3] + 4.9, rel() + 0.1));
  await glide(page, 640, 480, 420);   // Installing ... modules
  await until(end + 0.05);
  await glide(page, 980, 700, 380);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordVersion(browser) {
  const scene = 'version';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir, info.report, 'branch');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Odoo version -> 20.0
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 440, dx: 50 });
  await until(st[0] + 0.85);
  await hoverEl(page, page.locator('button[data-t="branch"]'), { moveMs: 420 });
  await until(st[0] + 1.3);
  await clickEl(page, page.locator('button[data-t="branch"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sVer', { timeout: 8000 });
  await page.waitForTimeout(650);
  mark('branch tab open');
  await until(Math.max(st[0] + 2.05, rel() + 0.15));
  await mainScrollTo(page, 562, 540);
  await sleep(250);
  await until(Math.max(st[0] + 2.75, rel() + 0.1));
  await hoverEl(page, page.locator('#sVer'), { moveMs: 480, dx: -90 });
  await until(Math.max(st[0] + 3.35, rel() + 0.1));
  await page.locator('#sVer').selectOption('20.0');
  await sleep(420);
  mark('20.0 selected');
  await until(Math.max(st[0] + 4.0, rel() + 0.35));
  await glide(page, 620, 480, 420);
  await until(Math.max(st[0] + 4.7, rel() + 0.1));
  await glide(page, 660, 545, 440);

  // sentence 2: Save -> confirmation -> recreated database
  await until(Math.max(st[1] + 0.1, rel() + 0.1));
  await hoverEl(page, page.locator('#brSet button.pri'), { moveMs: 460 });
  await until(Math.max(st[1] + 0.55, rel() + 0.1));
  await clickEl(page, page.locator('#brSet button.pri'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#askDlg[open]', { timeout: 6000 });
  await sleep(420);
  mark('confirm dialog');
  await until(Math.max(st[1] + 1.5, rel() + 0.3));
  await hoverEl(page, page.locator('#askT'), { moveMs: 460, dx: -100 });
  await until(Math.max(st[1] + 2.35, rel() + 0.1));
  await hoverEl(page, page.locator('#askP'), { moveMs: 460, dx: -120, dy: 8 });
  await until(Math.max(st[1] + 3.55, rel() + 0.1));
  await hoverEl(page, page.locator('#askP'), { moveMs: 420, dx: -80, dy: 30 });
  await until(Math.max(st[1] + 4.35, rel() + 0.1));
  await hoverEl(page, page.locator('#askOk'), { moveMs: 440 });
  await until(Math.max(st[1] + 4.95, rel() + 0.1));
  await clickEl(page, page.locator('#askOk'), { moveMs: 110, pre: 60 });
  mark('confirm clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(400);
  await until(Math.max(st[1] + 5.9, rel() + 0.2));
  await hoverEl(page, page.locator('#logT'), { moveMs: 480, dx: -140, dy: 50 });
  await until(Math.max(st[1] + 7.0, rel() + 0.1));
  await glide(page, 660, 430, 460);
  await waitLogEnd(page);
  mark('build succeeded');

  // sentence 3: the log says Odoo 20.0; production stays on 19.0; Build tab
  await until(Math.max(st[2] + 0.15, rel() + 0.15));
  await scrollEl(page, '#logT', 'top', 700);
  await until(Math.max(st[2] + 0.75, rel() + 0.15));
  await glide(page, 640, 410, 440);    // Project ... Odoo 20.0 Community
  await until(Math.max(st[2] + 1.55, rel() + 0.1));
  await glide(page, 540, 432, 420);    // checkout / modules in the repository
  await until(Math.max(st[2] + 2.35, rel() + 0.1));
  await glide(page, 650, 475, 440);    // Development: new database / Modules chosen
  await until(Math.max(st[2] + 3.15, rel() + 0.1));
  await glide(page, 700, 520, 420);    // Test with the branch test tags
  await until(Math.max(st[2] + 3.95, rel() + 0.1));
  await scrollEl(page, '#logT', 'bottom', 700);
  await until(Math.max(st[2] + 4.55, rel() + 0.1));
  await glide(page, 620, 520, 440);    // tests result / Service started / Build finished
  await until(Math.max(st[2] + 5.3, rel() + 0.1));
  const buildTab = page.locator('button[data-t="build"]');
  await hoverEl(page, buildTab, { moveMs: 440 });
  await until(Math.max(st[2] + 5.8, rel() + 0.1));
  await clickEl(page, buildTab, { moveMs: 110, pre: 60 });
  await page.waitForSelector('#pane ul.hist li', { timeout: 8000 });
  await sleep(650);
  mark('build tab open');
  await until(Math.max(st[2] + 6.5, rel() + 0.15));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 480, dx: 130 });
  await until(Math.max(st[2] + 7.35, rel() + 0.1));
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /^\s*main/ }).first(), { moveMs: 480, dx: -20 }).catch(() => {});
  await until(Math.max(st[2] + 8.25, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 100, dy: 8 });
  await until(end + 0.05);
  await glide(page, 960, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['keep', 'modules', 'version'];
const FUNCS = { keep: recordKeep, modules: recordModules, version: recordVersion };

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
