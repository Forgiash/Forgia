// Episode 4 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: System > Odoo updates (schedule, last run, What changed) -> project acme-erp,
// development branch feature/report -> Branch tab: Odoo version 19.0 + Save -> Build ->
// Database upgrade: Test the upgrade -> Build -> Branch tab -> Upgrade production to Odoo 19.0 -> Build.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep04');
const VO = path.join(WORK, 'vo_ep04', 'timings.json');
const CONSOLE_URL = 'http://127.0.0.1:8000/#/sys';
const CONSOLE_TOKEN = 'f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3';
const SUB_CODE = 'ACME-2026-0001';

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

async function scrollTop(page) {
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
  await sleep(650);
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

async function selectedTab(page) {
  return page.evaluate(() => [...document.querySelectorAll('button[data-t]')].find(b => b.getAttribute('aria-selected') === 'true')?.dataset.t);
}

async function waitTab(page, name, timeout = 10000) {
  await page.waitForFunction((n) => [...document.querySelectorAll('button[data-t]')].some(b => b.getAttribute('aria-selected') === 'true' && b.dataset.t === n), name, { timeout }).catch(() => {});
}

async function goBuildTab(page) {
  for (let i = 0; i < 12; i++) {
    if ((await selectedTab(page)) === 'build') break;
    await page.locator('button[data-t="build"]').click({ force: true }).catch(() => {});
    await sleep(250);
  }
}

async function waitFirstBuild(page, text, timeout = 20000) {
  await page.waitForFunction((txt) => {
    const li = document.querySelector('#pane ul.hist li');
    return !!li && li.textContent.includes(txt) && !!li.querySelector('.dot.success');
  }, text, { timeout }).catch(async () => {
    console.log('[warn] build not succeeded:', text, '|', (await page.locator('#pane').innerText().catch(() => '')).slice(0, 300));
  });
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
  }, CONSOLE_TOKEN);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });

  const t0 = Date.now();
  await page.goto(CONSOLE_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-st]').length > 5, null, { timeout: 20000 });
  await sleep(800);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  console.log(`[console] lead=${lead.toFixed(2)}s, scene end=${end.toFixed(2)}s`);
  console.log('[starts]', st.map(x => x.toFixed(1)).join(' '));

  await page.mouse.move(1320, 760);

  const tabUpd = page.locator('button[data-st="enterprise"]');
  const chgBtn = page.locator('button[data-updchg]').first();
  const saveSched = page.locator('button[data-updsave]').first();

  // ---- C1: System > Odoo updates, schedule and last run
  await until(st[0] + 0.6);
  await hoverEl(page, tabUpd, { moveMs: 700 });
  await until(st[0] + 1.8);
  await clickEl(page, tabUpd, { moveMs: 200, pre: 100 });
  await page.waitForSelector('#sysPane .updv', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  await until(st[0] + 3.4);
  { const b = await boxOf(page.locator('#sysPane .updv .row2')); await glide(page, b.x - 180, b.y, 650); }
  await until(st[0] + 5.0);
  { const b = await boxOf(page.locator('#sysPane .updv .row2')); await glide(page, b.x + 90, b.y + 2, 500); }
  await until(st[0] + 6.3);
  await scrollToEl(page, chgBtn, 'center');
  await hoverEl(page, chgBtn, { moveMs: 650 });

  // ---- C2: What changed dialog
  await until(st[1] + 0.5);
  await clickEl(page, chgBtn, { moveMs: 260, pre: 100 });
  await page.waitForSelector('#chgDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(500);
  await until(st[1] + 2.4);
  { const b = await boxOf(page.locator('#chgDlg #chgB details').nth(1).locator('summary')); await glide(page, b.x - 60, b.y + 2, 650); }
  await until(st[1] + 4.1);
  { const b = await boxOf(page.locator('#chgDlg #chgB details').nth(1).locator('li').first()); await glide(page, b.x - 120, b.y + 2, 500); }
  await until(st[1] + 5.6);
  { const b = await boxOf(page.locator('#chgDlg #chgB h3').first()); await glide(page, b.x - 120, b.y + 2, 600); }

  // ---- C3: close the dialog, show schedule controls, Save schedule
  await until(st[2] + 0.1);
  await clickEl(page, page.locator('#chgDlg button[data-close]'), { moveMs: 600, pre: 120 });
  await sleep(500);
  const reb = page.locator('#sysPane .updv select.uReb');
  await until(st[2] + 1.2);
  await scrollToEl(page, reb, 'center');
  await hoverEl(page, reb, { moveMs: 600 });
  await until(st[2] + 2.4);
  { const b = await boxOf(page.locator('#sysPane .updv select.uFreq')); await glide(page, b.x, b.y, 650); }
  await until(st[2] + 3.5);
  await hoverEl(page, saveSched, { moveMs: 550 });
  await until(st[2] + 4.2);
  await clickEl(page, saveSched, { moveMs: 220, pre: 100 });
  await sleep(900);
  await until(st[2] + 5.4);
  { const b = await boxOf(reb); await glide(page, b.x, b.y + 2, 500); }

  // ---- C4: back to Projects, open acme-erp, open feature/report
  await until(st[3] + 0.2);
  await scrollTop(page);
  const back = page.locator('a.back').first();
  await hoverEl(page, back, { moveMs: 650 });
  await until(st[3] + 1.6);
  await clickEl(page, back, { moveMs: 200, pre: 100 });
  await page.waitForSelector('button.go', { timeout: 8000 }).catch(() => {});
  await sleep(500);
  await until(st[3] + 3.1);
  await hoverEl(page, page.locator('button.go').first(), { moveMs: 650 });
  await until(st[3] + 3.8);
  await clickEl(page, page.locator('button.go').first(), { moveMs: 200, pre: 100 });
  await page.waitForSelector('#side button.bb', { timeout: 8000 }).catch(() => {});
  await sleep(600);
  const devSummary = page.locator('#side details[data-acc="dev"] summary').first();
  await until(st[3] + 4.4);
  await hoverEl(page, devSummary, { moveMs: 650 });
  await until(st[3] + 4.9);
  await clickEl(page, devSummary, { moveMs: 200, pre: 100 });
  await sleep(450);
  const brBtn = page.locator('#side button.bb').filter({ hasText: 'feature/report' }).first();
  await until(st[3] + 5.7);
  await hoverEl(page, brBtn, { moveMs: 600 });
  await until(st[3] + 6.3);
  await clickEl(page, brBtn, { moveMs: 200, pre: 100 });
  await page.waitForSelector('#pane ul.hist', { timeout: 8000 }).catch(() => {});
  await sleep(600);
  await until(st[3] + 8.2);
  await hoverEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 600 });

  // ---- C5: Branch tab: Odoo version 19.0, Save, confirm, Build tab
  await until(st[4] + 0.5);
  await clickEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 200, pre: 100 });
  await page.waitForSelector('#brSet', { timeout: 8000 }).catch(() => {});
  await sleep(700);
  const verSel = page.locator('#sVer');
  await until(st[4] + 1.2);
  await scrollToEl(page, verSel, 'center');
  await until(st[4] + 2.0);
  await hoverEl(page, verSel, { moveMs: 600 });
  await until(st[4] + 2.5);
  await verSel.selectOption('19.0');
  await sleep(500);
  await until(st[4] + 3.4);
  { const b = await boxOf(verSel); await glide(page, b.x, b.y + 2, 300); }
  const saveBr = page.locator('#brSet button.pri').first();
  await until(st[4] + 3.9);
  await hoverEl(page, saveBr, { moveMs: 550 });
  await until(st[4] + 4.7);
  await clickEl(page, saveBr, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(500);
  const confirmBtn = page.locator('#askForm button.pri').first();
  // wait over the dialog text, then confirm
  await until(st[4] + 6.0);
  await hoverEl(page, confirmBtn, { moveMs: 650 });
  await until(st[4] + 6.9);
  await clickEl(page, confirmBtn, { moveMs: 220, pre: 100 });
  await waitTab(page, 'log', 10000);
  await goBuildTab(page);
  // Build tab: reset build
  await waitFirstBuild(page, 'Odoo 19.0: database recreated from scratch', 15000);
  await until(Math.min(st[4] + 10.8, end));
  await hoverEl(page, page.locator('#pane ul.hist li').first(), { moveMs: 600, dx: -40 });

  // ---- C6: Branch tab again: Database upgrade box
  await until(st[5] + 0.4);
  await hoverEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 500 });
  await until(st[5] + 1.0);
  await clickEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 200, pre: 100 });
  await page.waitForSelector('#upgSet', { timeout: 8000 }).catch(() => {});
  await sleep(800);
  await until(st[5] + 1.8);
  await scrollToEl(page, page.locator('#upgSet'), 'center');
  await until(st[5] + 2.5);
  { const b = await boxOf(page.locator('#upgSet p.note').first()); await glide(page, b.x, b.y + 2, 650); }
  await until(st[5] + 4.2);
  { const b = await boxOf(page.locator('#upgSet .acts').first()); await glide(page, b.x - 90, b.y, 600); }
  await until(st[5] + 6.5);
  { const b = await boxOf(page.locator('#upgSet p.note').first()); await glide(page, b.x - 180, b.y, 700); }

  // ---- C7: subscription code, Test the upgrade, confirm
  const codeInp = page.locator('#upgCode');
  await until(st[6] + 0.3);
  await clickEl(page, codeInp, { moveMs: 450, pre: 90 });
  await codeInp.pressSequentially(SUB_CODE, { delay: 32 });
  await sleep(300);
  const testBtn = page.locator('#upgSet button[data-a="upgrade"]');
  await until(st[6] + 1.6);
  await hoverEl(page, testBtn, { moveMs: 600 });
  await until(st[6] + 2.4);
  await clickEl(page, testBtn, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(450);
  await until(st[6] + 3.6);
  await hoverEl(page, page.locator('#askP'), { moveMs: 600, dx: 40 });
  await until(st[6] + 4.6);
  await hoverEl(page, confirmBtn, { moveMs: 600 });
  await until(st[6] + 5.4);
  await clickEl(page, confirmBtn, { moveMs: 220, pre: 100 });
  await waitTab(page, 'log', 10000);
  await goBuildTab(page);

  // ---- C8: migration build -> succeeded; Branch tab -> Download the report
  await until(st[7] + 0.3);
  { const b = await boxOf(page.locator('#pane ul.hist li').first()); await glide(page, b.x - 160, b.y + 2, 600); }
  await waitFirstBuild(page, 'migration of main to Odoo 19.0', 20000);
  await sleep(300);
  await hoverEl(page, page.locator('#pane ul.hist li').first().locator('small').last(), { moveMs: 550 });
  await until(st[7] + 3.3);
  await hoverEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 500 });
  await until(st[7] + 3.8);
  await clickEl(page, page.locator('button[data-t="branch"]').first(), { moveMs: 200, pre: 100 });
  await page.waitForSelector('#upgSet', { timeout: 8000 }).catch(() => {});
  await sleep(800);
  await until(st[7] + 4.4);
  await scrollToEl(page, page.locator('#upgSet'), 'center');
  await until(st[7] + 5.2);
  await hoverEl(page, page.locator('#upgSet button[data-a="upgrep"]'), { moveMs: 600 });

  // ---- C9: subscription code + project name + Upgrade production
  const nameInp = page.locator('#upgProdN');
  await until(st[8] + 0.2);
  await clickEl(page, page.locator('#upgCode'), { moveMs: 450, pre: 90 });
  await page.locator('#upgCode').pressSequentially(SUB_CODE, { delay: 26 });
  await sleep(250);
  await until(st[8] + 1.3);
  await clickEl(page, nameInp, { moveMs: 450, pre: 90 });
  await nameInp.pressSequentially('acme-erp', { delay: 58 });
  await sleep(300);
  const prodBtn = page.locator('#upgSet button[data-a="upgprod"]');
  await until(st[8] + 2.7);
  await hoverEl(page, prodBtn, { moveMs: 650 });
  await until(st[8] + 4.7);
  await clickEl(page, prodBtn, { moveMs: 220, pre: 100 });
  await page.waitForSelector('#askDlg[open]', { timeout: 5000 }).catch(() => {});
  await sleep(500);
  await until(st[8] + 5.8);
  await hoverEl(page, page.locator('#askP'), { moveMs: 550, dx: 40 });
  await until(st[8] + 6.4);
  await hoverEl(page, confirmBtn, { moveMs: 550 });
  await until(st[8] + 7.1);
  await clickEl(page, confirmBtn, { moveMs: 220, pre: 100 });
  await waitTab(page, 'log', 10000);
  await goBuildTab(page);

  // ---- C10: production upgrade build -> succeeded; header Odoo 19.0
  await until(st[9] + 0.5);
  { const b = await boxOf(page.locator('#pane ul.hist li').first()); await glide(page, b.x - 150, b.y + 2, 600); }
  await waitFirstBuild(page, 'production upgrade to Odoo 19.0', 25000);
  await sleep(250);
  await hoverEl(page, page.locator('#pane ul.hist li').first().locator('small').last(), { moveMs: 550 });
  await until(st[9] + 4.4);
  { const b = await boxOf(page.locator('#det .pm')); await glide(page, b.x + 60, b.y, 700); }
  await until(st[9] + 6.0);
  { const b = await boxOf(page.locator('#det .bhd h1')); await glide(page, b.x + 60, b.y, 600); }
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
