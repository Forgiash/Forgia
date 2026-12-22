// Episode 18 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: read (failed build log, red lines, Copy the whole log) -> fail2 (Rebuild fails on a view
// field) -> fail3 (Rebuild fails on a missing dependency) -> green (Rebuild succeeds; Build tab).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep18');
const VO = path.join(WORK, 'vo_ep18', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep18_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep18_demo.json');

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

const FEATURE = info.feature;

async function openBranch(browser, dir) {
  return openAt(browser, dir, `#/p/${info.pid}/b/${FEATURE}`, async p => {
    await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  });
}

async function waitBuildEnd(page, timeout = 15000) {
  await page.waitForFunction(() => /Failed|Succeeded|Warnings/i.test(document.querySelector('#logH')?.textContent || ''), null, { timeout }).catch(() => {});
}

async function recordRead(browser) {
  const scene = 'read';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: open the failed build's log
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 460, dx: 120 });
  await until(st[0] + 1.2);
  const logTab = page.locator('button[data-t="log"]');
  await hoverEl(page, logTab, { moveMs: 420 });
  await until(st[0] + 1.75);
  await clickEl(page, logTab, { moveMs: 110, pre: 60 });
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(750);
  mark('log open');
  await until(st[0] + 2.8);
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -150, dy: 20 });
  await until(st[0] + 3.9);
  await glide(page, 760, 470, 520);

  // sentence 2: read from the bottom
  await until(st[1] + 0.2);
  await glide(page, 680, 600, 520);
  await until(st[1] + 1.5);
  await glide(page, 600, 562, 460);
  await until(st[1] + 2.7);
  await glide(page, 700, 590, 480);
  await until(st[1] + 3.8);
  await glide(page, 700, 612, 420);
  await until(st[1] + 4.8);
  await glide(page, 500, 636, 420);

  // sentence 3: Copy the whole log
  await until(st[2] + 0.1);
  await hoverEl(page, page.locator('[data-cplog]').first(), { moveMs: 520 });
  await until(st[2] + 0.85);
  await clickEl(page, page.locator('[data-cplog]').first(), { moveMs: 120, pre: 60 });
  mark('copy clicked');
  await until(st[2] + 1.55);
  await hoverEl(page, page.locator('#toasts .toast').first(), { moveMs: 480, dx: -80 }).catch(() => {});
  await sleep(300);
  mark('toast: ' + (await page.locator('#toasts .toast').first().innerText().catch(() => '')).replace(/\s+/g, ' '));
  await until(st[2] + 2.8);
  await hoverEl(page, page.locator('#logH'), { moveMs: 440, dx: -80 });
  await until(st[2] + 3.7);
  await glide(page, 640, 600, 520);
  await until(end + 0.05);
  await glide(page, 980, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordFail2(browser) {
  const scene = 'fail2';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Rebuild -> fails on the view field
  await until(st[0] + 0.1);
  const rebuild = page.locator('[data-a="rebuild"]');
  await hoverEl(page, rebuild, { moveMs: 460 });
  await until(st[0] + 0.8);
  await clickEl(page, rebuild, { moveMs: 110, pre: 60 });
  mark('rebuild clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(400);
  await until(st[0] + 2.1);
  await hoverEl(page, page.locator('#logT'), { moveMs: 480, dx: -140, dy: 50 });
  await until(st[0] + 3.3);
  await glide(page, 700, 410, 520);
  await until(st[0] + 4.4);
  await glide(page, 660, 520, 520);
  await waitBuildEnd(page);
  mark('build failed');

  // sentence 2: the ParseError and the field name
  await until(Math.max(st[1] + 0.2, rel() + 0.2));
  await glide(page, 680, 505, 480);
  await until(st[1] + 1.4);
  await glide(page, 600, 540, 460);
  await until(st[1] + 2.4);
  await glide(page, 560, 562, 440);
  await until(st[1] + 3.5);
  await glide(page, 700, 600, 460);
  await until(st[1] + 4.5);
  await glide(page, 540, 630, 440);
  await until(st[1] + 5.1);
  await glide(page, 500, 650, 380);
  await until(end + 0.05);
  await glide(page, 980, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordFail3(browser) {
  const scene = 'fail3';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Rebuild -> fails on the missing dependency
  await until(st[0] + 0.1);
  const rebuild = page.locator('[data-a="rebuild"]');
  await hoverEl(page, rebuild, { moveMs: 460 });
  await until(st[0] + 0.75);
  await clickEl(page, rebuild, { moveMs: 110, pre: 60 });
  mark('rebuild clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(350);
  await until(st[0] + 1.95);
  await hoverEl(page, page.locator('#logT'), { moveMs: 480, dx: -140, dy: 60 });
  await until(st[0] + 3.1);
  await glide(page, 700, 505, 520);
  await waitBuildEnd(page);
  mark('build failed');

  // sentence 2: the manifest depends on acme_core
  await until(Math.max(st[1] + 0.2, rel() + 0.2));
  await glide(page, 660, 498, 460);
  await until(st[1] + 1.3);
  await glide(page, 560, 520, 460);
  await until(st[1] + 2.4);
  await glide(page, 700, 522, 460);
  await until(st[1] + 3.4);
  await glide(page, 600, 543, 440);
  await until(st[1] + 4.4);
  await glide(page, 700, 563, 440);
  await until(st[1] + 5.3);
  await glide(page, 640, 565, 380);
  await until(end + 0.05);
  await glide(page, 980, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordGreen(browser) {
  const scene = 'green';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openBranch(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Rebuild -> success
  await until(st[0] + 0.1);
  const rebuild = page.locator('[data-a="rebuild"]');
  await hoverEl(page, rebuild, { moveMs: 440 });
  await until(st[0] + 0.68);
  await clickEl(page, rebuild, { moveMs: 100, pre: 60 });
  mark('rebuild clicked');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(350);
  await until(st[0] + 1.7);
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -140, dy: 60 });
  await waitBuildEnd(page);
  mark('build succeeded');
  await sleep(500);
  await until(Math.max(st[0] + 3.1, rel() + 0.15));
  await glide(page, 640, 575, 480);
  await until(st[0] + 3.95);
  await glide(page, 560, 606, 420);

  // sentence 2: Build tab keeps the failed attempts with Copy log
  await until(Math.max(st[1] + 0.15, rel() + 0.1));
  const buildTab = page.locator('button[data-t="build"]');
  await hoverEl(page, buildTab, { moveMs: 420 });
  await until(st[1] + 0.75);
  await clickEl(page, buildTab, { moveMs: 110, pre: 60 });
  await page.waitForSelector('#pane ul.hist li', { timeout: 8000 });
  await sleep(650);
  mark('build tab open');
  await until(Math.max(st[1] + 1.55, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(1), { moveMs: 480, dx: 110 });
  await until(Math.max(st[1] + 2.5, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(2), { moveMs: 460, dx: 100 });
  await until(Math.max(st[1] + 3.5, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(3), { moveMs: 480, dx: 60 });

  // sentence 3: production not touched; the failed push build and its Copy log
  await until(Math.max(st[2] + 0.2, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(3).locator('button[data-cplog]'), { moveMs: 500 });
  await until(Math.max(st[2] + 1.25, rel() + 0.1));
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /^\s*main/ }).first(), { moveMs: 480, dx: -20 }).catch(() => {});
  await until(Math.max(st[2] + 2.35, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').nth(3), { moveMs: 480, dx: 100, dy: 8 });
  await until(Math.max(st[2] + 3.4, rel() + 0.1));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 480, dx: 140 });
  await until(end + 0.05);
  await glide(page, 960, 700, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['read', 'fail2', 'fail3', 'green'];
const FUNCS = { read: recordRead, fail2: recordFail2, fail3: recordFail3, green: recordGreen };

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
