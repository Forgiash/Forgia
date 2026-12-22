// Episode 10 — real recordings (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: install (primary console: System > Standby server, Install the standby, simulated install log,
// paired status with replication streaming and file copy done) -> paired (interval, Update, Open console,
// Disconnect) -> standby (standby console: status, Promote, PROMOTE confirmation, promotion log).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep10');
const VO = path.join(WORK, 'vo_ep10', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep10_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep10_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const PRIMARY_URL = 'http://127.0.0.1:8000/';
const STANDBY_URL = 'http://127.0.0.1:8001/';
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

async function smoothScroll(page, top, ms = 420) {
  await page.evaluate(([top]) => {
    const el = document.querySelector('#main') || document.scrollingElement;
    el.scrollTo({ top, behavior: 'smooth' });
  }, [top]).catch(() => {});
  await sleep(ms);
}

async function newConsoleContext(browser, dir) {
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
    } catch (e) {}
  }, sessionToken);
  return ctx;
}

// Opens the primary console directly on System > Standby server (before the timing starts).
async function openStandbyTab(browser, dir, readySel) {
  const ctx = await newConsoleContext(browser, dir);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(PRIMARY_URL + '#/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForSelector('#sysBtn:not([hidden])', { timeout: 20000 });
  await page.waitForTimeout(500);
  await page.locator('#sysBtn').click();
  await page.waitForSelector('button[data-st="riserva"]', { timeout: 10000 });
  await page.locator('button[data-st="riserva"]').click();
  await page.waitForSelector(readySel, { timeout: 10000 });
  await page.waitForTimeout(900);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

async function openStandbyConsole(browser, dir) {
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
    } catch (e) {}
  }, info.api_token);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[standby] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[standby pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(STANDBY_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForSelector('#sbConfirm', { timeout: 15000 });
  await page.waitForTimeout(1200);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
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

// ------------------------------------------------------------------ scenes

async function recordInstall(browser) {
  const scene = 'install';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openStandbyTab(browser, dir, '#sbIp');
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(900, 650);

  await until(st[0] + 0.4);
  await hoverEl(page, page.locator('#sysPane > p.note').first(), { moveMs: 550, dx: -240 });
  await until(st[0] + 2.3);
  await hoverEl(page, page.locator('#sysPane h4').filter({ hasText: /Install the standby/i }).first(), { moveMs: 500 });
  await until(st[0] + 3.8);
  await smoothScroll(page, 300, 450);
  await until(st[0] + 4.3);
  await hoverEl(page, page.locator('#sbIp'), { moveMs: 500 });
  await until(st[0] + 5.6);
  await hoverEl(page, page.locator('#sbPort'), { moveMs: 450 });
  await until(st[0] + 6.7);
  await hoverEl(page, page.locator('#sbAuth'), { moveMs: 450 });
  await until(st[0] + 7.9);
  await hoverEl(page, page.locator('#sbPw'), { moveMs: 480 });

  // sentence 2: IP + root password -> Install the standby
  await until(st[1] + 0.15);
  await clickEl(page, page.locator('#sbIp'), { moveMs: 320, pre: 60 });
  await page.locator('#sbIp').pressSequentially('80.211.10.20', { delay: 28 });
  await until(st[1] + 0.95);
  await clickEl(page, page.locator('#sbPw'), { moveMs: 300, pre: 60 });
  await page.locator('#sbPw').pressSequentially('StandbyRoot2026!', { delay: 26 });
  await until(st[1] + 2.0);
  await page.locator('#sbAuth').selectOption('pw');
  const instBtn = page.locator('#sysPane button[data-a="sbinst"]');
  await hoverEl(page, instBtn, { moveMs: 500 });
  await until(st[1] + 2.75);
  await clickEl(page, instBtn, { moveMs: 140, pre: 70 });
  mark('install clicked');
  await sleep(700);
  // watch the installation log: scroll it into view and let it scroll
  const logBox = page.locator('#sbIlog');
  if (await logBox.count()) {
    await logBox.first().scrollIntoViewIfNeeded().catch(() => {});
    await hoverEl(page, logBox.first(), { moveMs: 450, dx: -120, dy: 60 });
  }
  await until(st[1] + 5.5);
  const logBox2 = page.locator('#sbIlog');
  if (await logBox2.count()) await hoverEl(page, logBox2.first(), { moveMs: 380, dx: -240, dy: 90 });
  await until(st[1] + 8.2);
  const logBox3 = page.locator('#sbIlog');
  if (await logBox3.count()) await hoverEl(page, logBox3.first(), { moveMs: 380, dx: -360, dy: 120 });

  // sentence 3: installation completes -> paired view
  await page.waitForSelector('#sbInt', { timeout: 20000 });
  mark('paired view');
  await sleep(300);
  await smoothScroll(page, 0, 420);
  const rep = page.locator('#sysPane .row2').filter({ hasText: /Database replication/i }).first();
  const files = page.locator('#sysPane .row2').filter({ hasText: /File copy/i }).first();
  const doneBox = page.locator('#sbInst');
  await until(st[2] + 0.6);
  await hoverEl(page, rep, { moveMs: 560, dx: 120 });
  await until(st[2] + 2.2);
  await hoverEl(page, files, { moveMs: 560, dx: 120 });
  await until(st[2] + 3.7);
  await hoverEl(page, page.locator('#sysPane .tag.ok').first(), { moveMs: 520 });
  await until(st[2] + 4.7);
  await hoverEl(page, doneBox, { moveMs: 520, dx: -200 });
  await until(st[2] + 5.7);
  await hoverEl(page, page.locator('#sbInst summary').first(), { moveMs: 520 }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordPaired(browser) {
  const scene = 'paired';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openStandbyTab(browser, dir, '#sbInt');
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(900, 650);
  const rep = page.locator('#sysPane .row2').filter({ hasText: /Database replication/i }).first();
  const files = page.locator('#sysPane .row2').filter({ hasText: /File copy/i }).first();
  const sel = page.locator('#sbInt');
  const save = page.locator('#sysPane button[data-a="sbsave"]');
  const openBtn = page.locator('#sysPane a.btn').filter({ hasText: /Open the standby/i }).first();
  const updBtn = page.locator('#sysPane button[data-a="sbupd"]');
  const delBtn = page.locator('#sysPane button[data-a="sbdel"]');

  await until(st[0] + 0.4);
  await hoverEl(page, rep, { moveMs: 560, dx: 140 });
  await until(st[0] + 1.7);
  await hoverEl(page, files, { moveMs: 560, dx: 140 });
  await until(st[0] + 3.0);
  await hoverEl(page, sel, { moveMs: 500 });
  await until(st[0] + 3.5);
  await sel.selectOption('10');
  await until(st[0] + 4.1);
  await hoverEl(page, save, { moveMs: 450 });
  await until(st[0] + 4.6);
  await clickEl(page, save, { moveMs: 140, pre: 70 });
  mark('interval saved');
  await sleep(700);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 480, dx: -50 }).catch(() => {});

  // sentence 2: if this server stops -> Promote -> DNS; update/disconnect buttons
  await until(st[1] + 0.2);
  await hoverEl(page, page.locator('#sysPane h4').filter({ hasText: /If this server stops/i }).first(), { moveMs: 560 });
  await until(st[1] + 1.2);
  await hoverEl(page, page.locator('#sysPane h4').filter({ hasText: /If this server stops/i }).first().locator('xpath=following-sibling::p[1]'), { moveMs: 560, dx: -180 });
  await until(st[1] + 2.3);
  await hoverEl(page, openBtn, { moveMs: 560 });
  await until(st[1] + 3.2);
  await hoverEl(page, updBtn, { moveMs: 560 });
  await until(st[1] + 4.1);
  await hoverEl(page, delBtn, { moveMs: 560 });
  await until(st[1] + 4.9);
  await hoverEl(page, openBtn, { moveMs: 560 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordStandby(browser) {
  const scene = 'standby';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openStandbyConsole(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(760, 620);

  const stat = (label) => page.locator('#sbStats > div').filter({ hasText: new RegExp(label, 'i') }).first();
  const confirm = page.locator('#sbConfirm');
  const promBtn = page.locator('button[data-a="sbpromote"]');

  // sentence 1: standby console status, no instances started
  await until(st[0] + 0.45);
  await hoverEl(page, page.locator('#sbMeta'), { moveMs: 520, dx: 40 });
  await until(st[0] + 1.6);
  await hoverEl(page, stat('Database replication'), { moveMs: 540 });
  await until(st[0] + 2.8);
  await hoverEl(page, stat('File copy'), { moveMs: 540 });
  await until(st[0] + 4.0);
  await hoverEl(page, stat('Domain'), { moveMs: 540 });
  await until(st[0] + 5.2);
  await hoverEl(page, page.locator('#sbPane p.note').first(), { moveMs: 560, dx: -160, dy: 20 });

  // sentence 2: type PROMOTE, press Promote
  await until(st[1] - 0.15);
  await hoverEl(page, confirm, { moveMs: 420 });
  await until(st[1] + 0.2);
  await clickEl(page, confirm, { moveMs: 180, pre: 70 });
  await confirm.pressSequentially('PROMOTE', { delay: 65 });
  await until(st[1] + 1.35);
  await hoverEl(page, promBtn, { moveMs: 480 });
  await until(st[1] + 1.85);
  await clickEl(page, promBtn, { moveMs: 150, pre: 80 });
  mark('promote clicked');
  await sleep(700);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 460, dx: -50 }).catch(() => {});

  // sentences 3..5: progression and final message
  const logBox = page.locator('#sbLog');
  await until(st[2] + 0.5);
  if (await logBox.count()) await hoverEl(page, logBox.first(), { moveMs: 500, dx: -120, dy: 90 });
  await until(st[2] + 3.0);
  if (await logBox.count()) await hoverEl(page, logBox.first(), { moveMs: 420, dx: -260, dy: 120 });
  await until(st[2] + 5.4);
  if (await logBox.count()) await hoverEl(page, logBox.first(), { moveMs: 420, dx: -180, dy: 140 });
  await until(st[3] + 0.4);
  if (await logBox.count()) await hoverEl(page, logBox.first(), { moveMs: 420, dx: -300, dy: 100 });
  // wait for the completed message
  await page.waitForFunction(() => /Promotion completed/i.test(document.querySelector('#sbPane')?.innerText || ''), null, { timeout: 25000 }).catch(() => {});
  mark('promotion completed');
  await sleep(500);
  await until(st[4] + 0.4);
  await hoverEl(page, page.locator('#sbPane p').first(), { moveMs: 500, dx: -100 });
  await until(st[4] + 1.8);
  await hoverEl(page, logBox.first(), { moveMs: 500, dx: -160, dy: 160 });
  await until(st[4] + 3.6);
  await hoverEl(page, logBox.first(), { moveMs: 420, dx: -280, dy: 200 });
  await until(st[4] + 5.6);
  await hoverEl(page, page.locator('#sbPane p').first(), { moveMs: 500, dx: -80 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['install', 'paired', 'standby'];
const FUNCS = { install: recordInstall, paired: recordPaired, standby: recordStandby };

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
