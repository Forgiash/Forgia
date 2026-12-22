// Episode 15 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: schedule (Project tab: automatic backups 12h/03:00/14 days, add SFTP + S3 destinations,
// test connections, save) -> backup (Backup tab: Back up production now with progress bar, off-site
// result to 2 destinations, retention note) -> restore (staging branch: Restore here, confirm, build log).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep15');
const VO = path.join(WORK, 'vo_ep15', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep15_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep15_demo.json');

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

async function smoothScrollTo(page, locator, offset = 120, dur = 420) {
  const y = await locator.first().evaluate((el, offset) => {
    const main = document.querySelector('#main');
    const r = el.getBoundingClientRect(), mr = main.getBoundingClientRect();
    return Math.max(0, main.scrollTop + r.top - mr.top - offset);
  }, offset).catch(() => null);
  if (y == null) return;
  await page.evaluate(([y, dur]) => new Promise(res => {
    const main = document.querySelector('#main');
    const start = main.scrollTop, t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      main.scrollTop = start + (y - start) * e;
      if (k < 1) requestAnimationFrame(step); else res();
    };
    requestAnimationFrame(step);
  }), [y, dur]);
  await sleep(140);
}

async function hoverEl(page, locator, { moveMs = 460, dx = 0, dy = 0, scroll = true } = {}) {
  if (scroll) await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x + dx, b.y + dy, moveMs);
  return b;
}

async function clickEl(page, locator, { moveMs = 380, pre = 90, scroll = true } = {}) {
  if (scroll) await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x, b.y, moveMs);
  await sleep(pre);
  await clickAt(page);
  return b;
}

async function fillField(page, locator, text, { delay = 14, fieldMove = 70 } = {}) {
  await smoothScrollTo(page, locator, 190, 150);
  await clickEl(page, locator, { moveMs: fieldMove, pre: 20, scroll: false });
  await locator.pressSequentially(text, { delay });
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

async function openConsole(browser, dir, branchId, tabLabel, readySel) {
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
  page.on('pageerror', e => console.log('[console pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(PRIMARY_URL + `#/p/${info.pid}/b/${branchId}`, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await page.waitForTimeout(700);
  await page.locator('button[data-t]').filter({ hasText: new RegExp('^' + tabLabel + '$') }).first().click();
  await page.waitForSelector(readySel, { timeout: 10000 });
  await page.mouse.move(1150, 700);
  await sleep(600);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until, t0 };
}

// ------------------------------------------------------------------ scenes

async function recordSchedule(browser) {
  const scene = 'schedule';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir, info.main, 'Project', '#bFreq');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Automatic backups
  await smoothScrollTo(page, page.locator('h4').filter({ hasText: /Automatic backups/i }).first(), 180, 420);
  await until(st[0] + 0.4);
  await hoverEl(page, page.locator('h4').filter({ hasText: /Automatic backups/i }).first(), { moveMs: 480, scroll: false });
  await until(st[0] + 1.8);
  const freq = page.locator('#bFreq');
  await hoverEl(page, freq, { moveMs: 420, scroll: false });
  await until(st[0] + 3.4);
  await freq.selectOption('12h');
  await until(st[0] + 4.5);
  await hoverEl(page, page.locator('#bHour'), { moveMs: 420, scroll: false });
  await until(st[0] + 6.0);
  await hoverEl(page, page.locator('#bKeep'), { moveMs: 420, scroll: false });
  await until(st[0] + 7.7);
  await hoverEl(page, page.locator('#bStaging'), { moveMs: 420, scroll: false });
  // sentence 2: manual backups note
  await until(st[1] + 0.3);
  await hoverEl(page, page.locator('#pane p.note').filter({ hasText: /Manual backups are never deleted/i }).first(), { moveMs: 500, dx: -100, scroll: false });
  await until(st[1] + 2.4);
  await glide(page, 760, 450, 460);

  // sentence 3: add SFTP + S3 destinations
  await until(st[2] + 0.05);
  const addBtn = page.locator('[data-a="oadd"]');
  await smoothScrollTo(page, addBtn, 300, 360);
  await until(st[2] + 0.35);
  await clickEl(page, addBtn, { moveMs: 260, pre: 60, scroll: false });
  await page.waitForFunction(() => document.querySelectorAll('#oList .dest').length >= 1, null, { timeout: 5000 });
  const d1 = page.locator('#oList .dest').nth(0);
  await smoothScrollTo(page, d1, 100, 180);
  await until(st[2] + 0.85);
  await fillField(page, d1.locator('.oName'), 'Office NAS', { delay: 22 });
  await fillField(page, d1.locator('.oHost'), '192.168.1.50', { delay: 16 });
  await fillField(page, d1.locator('.oUser'), 'forgia', { delay: 22 });
  await fillField(page, d1.locator('.oPass'), 'ForgiaNas2026!', { delay: 16 });
  mark('sftp filled');
  await until(st[2] + 4.7);
  const test1 = d1.locator('[data-a="otest"]');
  await smoothScrollTo(page, test1, 360, 170);
  await hoverEl(page, test1, { moveMs: 220, scroll: false });
  await until(st[2] + 5.15);
  await clickEl(page, test1, { moveMs: 90, pre: 40, scroll: false });
  await page.waitForFunction(() => /Connection successful/i.test(document.querySelector('#oList .dest .oRes')?.textContent || ''), null, { timeout: 5000 }).catch(() => {});
  mark('sftp tested');
  await until(st[2] + 6.2);
  await hoverEl(page, d1.locator('.oRes'), { moveMs: 260, scroll: false }).catch(() => {});
  await until(st[2] + 7.1);
  await smoothScrollTo(page, addBtn, 300, 180);
  await clickEl(page, addBtn, { moveMs: 140, pre: 40, scroll: false });
  await page.waitForFunction(() => document.querySelectorAll('#oList .dest').length >= 2, null, { timeout: 5000 });
  const d2 = page.locator('#oList .dest').nth(1);
  await smoothScrollTo(page, d2, 100, 180);
  await until(st[2] + 7.75);
  await d2.locator('.oType').selectOption('s3');
  await sleep(180);
  await fillField(page, d2.locator('.oName'), 'Backblaze B2', { delay: 18 });
  await fillField(page, d2.locator('.oEnd'), 'https://s3.eu-central-003.backblazeb2.com', { delay: 5 });
  await fillField(page, d2.locator('.oBucket'), 'acme-backup', { delay: 14 });
  await fillField(page, d2.locator('.oKey'), '003a1b2c3d4e', { delay: 12 });
  await fillField(page, d2.locator('.oSecret'), 'K004demoSecretKey9f2c', { delay: 11 });
  mark('s3 filled');

  // sentence 4: test all, save
  await until(st[3] + 0.15);
  const testAll = page.locator('#oAll');
  await smoothScrollTo(page, testAll, 360, 280);
  await hoverEl(page, testAll, { moveMs: 360, scroll: false });
  await until(st[3] + 0.85);
  await clickEl(page, testAll, { moveMs: 140, pre: 60, scroll: false });
  await sleep(850);
  mark('test all');
  const test2 = d2.locator('[data-a="otest"]');
  await smoothScrollTo(page, test2, 360, 260);
  await hoverEl(page, test2, { moveMs: 300, scroll: false });
  await until(st[3] + 2.25);
  await hoverEl(page, d1.locator('.oRes'), { moveMs: 420, scroll: false }).catch(() => {});
  await until(st[3] + 3.2);
  await hoverEl(page, d2.locator('.oRes'), { moveMs: 420, scroll: false }).catch(() => {});
  await until(st[3] + 4.1);
  const saveBtn = page.locator('#pSet button.pri').first();
  await smoothScrollTo(page, saveBtn, 360, 320);
  await hoverEl(page, saveBtn, { moveMs: 360, scroll: false });
  await until(st[3] + 4.75);
  await clickEl(page, saveBtn, { moveMs: 130, pre: 70, scroll: false });
  mark('saved');
  await sleep(900);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 420, dx: -60 }).catch(() => {});
  await until(st[3] + 6.2);
  await glide(page, 760, 520, 500);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordBackup(browser) {
  const scene = 'backup';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir, info.main, 'Backup', '[data-a="bk"]');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const bkBtn = page.locator('[data-a="bk"]');
  const list = page.locator('#pane ul.hist');

  // sentence 1: Back up production now + progress bar
  await until(st[0] + 0.4);
  await hoverEl(page, bkBtn, { moveMs: 460, scroll: false });
  await until(st[0] + 1.05);
  await clickEl(page, bkBtn, { moveMs: 130, pre: 70, scroll: false });
  mark('backup clicked');
  await page.waitForSelector('#bkProg:not([hidden])', { timeout: 5000 });
  await until(st[0] + 2.2);
  await hoverEl(page, page.locator('#bkProg'), { moveMs: 420, dx: -80, scroll: false }).catch(() => {});
  await until(st[0] + 3.8);
  await hoverEl(page, page.locator('#bkTxt'), { moveMs: 380, dx: -60, scroll: false }).catch(() => {});
  await until(st[0] + 5.3);
  await hoverEl(page, page.locator('#bkTxt'), { moveMs: 360, dx: -100, scroll: false }).catch(() => {});
  // wait for the backup to finish and the list to refresh
  await page.waitForFunction(() => document.querySelectorAll('#pane ul.hist li').length >= 4, null, { timeout: 15000 }).catch(() => {});
  await page.waitForFunction(() => !document.querySelector('#bkProg') || document.querySelector('#bkProg').hidden, null, { timeout: 8000 }).catch(() => {});
  await sleep(450);
  mark('backup done');

  // sentence 2: new manual backup, both destinations; older partial
  await until(st[1] + 0.35);
  const first = list.locator('li').first();
  await hoverEl(page, first, { moveMs: 480, dx: 160, scroll: false });
  await until(st[1] + 1.8);
  await hoverEl(page, first.locator('small'), { moveMs: 420, dx: 40, scroll: false });
  await until(st[1] + 3.4);
  const partial = list.locator('li').filter({ hasText: /copied to some destinations only/i }).first();
  await hoverEl(page, partial, { moveMs: 500, dx: 80, scroll: false });
  await until(st[1] + 5.2);
  await hoverEl(page, partial.locator('small'), { moveMs: 420, dx: 20, scroll: false });
  await until(st[1] + 6.4);
  await hoverEl(page, list.locator('li').filter({ hasText: /^Manual/i }).first(), { moveMs: 480, dx: 100, scroll: false }).catch(() => {});

  // sentence 3: retention (Project tab)
  await until(st[2] - 0.35);
  await page.locator('button[data-t]').filter({ hasText: /^Project$/ }).first().click();
  await page.waitForSelector('#bKeep', { timeout: 8000 });
  await sleep(450);
  await smoothScrollTo(page, page.locator('#bKeep'), 220, 480);
  await until(st[2] + 0.45);
  await hoverEl(page, page.locator('#bKeep'), { moveMs: 460, scroll: false });
  await until(st[2] + 1.9);
  await hoverEl(page, page.locator('#pane p.note').filter({ hasText: /Manual backups are never deleted/i }).first(), { moveMs: 480, dx: -100, scroll: false });
  await until(st[2] + 3.6);
  const offNote = page.locator('#pane p.note').filter({ hasText: /Every backup is copied to all active/i }).first();
  await smoothScrollTo(page, offNote, 280, 420);
  await until(st[2] + 4.3);
  await hoverEl(page, offNote, { moveMs: 480, dx: -120, scroll: false });
  await until(st[2] + 5.5);
  const destRow = page.locator('#oList .dest').first();
  await smoothScrollTo(page, destRow, 150, 380);
  await until(st[2] + 6.1);
  await hoverEl(page, destRow.locator('.oName'), { moveMs: 420, scroll: false }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordRestore(browser) {
  const scene = 'restore';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const stagingId = info.branches['staging/invoicing'];
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir, stagingId, 'Backup', '#pane ul.hist');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const list = page.locator('#pane ul.hist');

  // sentence 1: staging branch selected, note
  await until(st[0] + 0.4);
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /staging\/invoicing/ }).first(), { moveMs: 460, dx: -20 });
  await until(st[0] + 1.5);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 420, dx: 40 });
  await until(st[0] + 2.5);
  await hoverEl(page, page.locator('#pane p.note').filter({ hasText: /Restores go to the selected branch/i }).first(), { moveMs: 480, dx: -120 });
  await until(st[0] + 4.1);
  await hoverEl(page, list.locator('li').first(), { moveMs: 460, dx: 140 });

  // sentence 2: Restore here + confirm + build starts
  await until(st[1] + 0.05);
  const restoreBtn = list.locator('li').first().locator('[data-r]');
  await hoverEl(page, restoreBtn, { moveMs: 440, dx: 0 });
  await until(st[1] + 0.6);
  await clickEl(page, restoreBtn, { moveMs: 140, pre: 70 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 });
  mark('confirm dialog');
  await sleep(300);
  await until(st[1] + 1.45);
  await hoverEl(page, page.locator('#askP'), { moveMs: 460, dx: -100 });
  await until(st[1] + 2.3);
  await hoverEl(page, page.locator('#askOk'), { moveMs: 420 });
  await until(st[1] + 2.8);
  await clickEl(page, page.locator('#askOk'), { moveMs: 140, pre: 70 });
  mark('restore confirmed');
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(600);
  await page.waitForFunction(() => /Build finished/i.test(document.querySelector('#logT')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  mark('restore build done');

  // sentence 3: build log
  await until(st[2] + 0.2);
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -100, dy: 60 });
  await until(st[2] + 1.9);
  await hoverEl(page, page.locator('#logT'), { moveMs: 400, dx: -140, dy: 100 });
  await until(st[2] + 3.6);
  await hoverEl(page, page.locator('#logT'), { moveMs: 400, dx: -80, dy: 140 });
  await until(st[2] + 5.4);
  await hoverEl(page, page.locator('#logH'), { moveMs: 420, dx: -70 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['schedule', 'backup', 'restore'];
const FUNCS = { schedule: recordSchedule, backup: recordBackup, restore: recordRestore };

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
