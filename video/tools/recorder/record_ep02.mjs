// Episode 2 — real console recording (Playwright Chromium, 1600x900, English UI, light theme)
// Walkthrough: new project -> first build -> Project tab (webhook) -> new development branch -> Deploy to production.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep02');
const VO = path.join(WORK, 'vo_ep02', 'timings.json');
const CONSOLE_URL = 'http://127.0.0.1:8000/';
const CONSOLE_TOKEN = 'f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3';
const FAKE_GITHUB_TOKEN = 'ghp_9fK2mQ7rT1xV4bN8sL3cD6hJ0wZ5yA2eU';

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

async function clickEl(page, locator, { moveMs = 450, pre = 120 } = {}) {
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x, b.y, moveMs);
  await sleep(pre);
  await clickAt(page, b.x, b.y);
  return b;
}

async function hoverEl(page, locator, { moveMs = 450, dx = 0, dy = 0 } = {}) {
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const b = await boxOf(locator);
  await glide(page, b.x + dx, b.y + dy, moveMs);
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
  await page.waitForFunction(() => document.querySelectorAll('article.pc').length > 0 && !document.querySelector('#loginDlg')?.open, null, { timeout: 20000 });
  await sleep(700);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  const tabBtn = (name) => page.locator('button').filter({ hasText: new RegExp('^' + name + '$') }).first();
  console.log(`[console] lead=${lead.toFixed(2)}s, scene end=${end.toFixed(2)}s`);

  await page.mouse.move(1320, 800);

  // ---- C1: projects list -> New project
  await until(st[0] + 0.7);
  await hoverEl(page, page.locator('article.pc').first(), { moveMs: 600, dx: -60, dy: -80 });
  await until(st[0] + 2.4);
  await clickEl(page, page.locator('button.pc.new'), { moveMs: 650, pre: 150 });
  await page.waitForSelector('#newDlg', { state: 'visible', timeout: 5000 });
  await sleep(500);

  // ---- C2: name, Odoo version, edition
  await until(st[1] + 0.35);
  await clickEl(page, page.locator('#nName'), { moveMs: 500, pre: 100 });
  await page.locator('#nName').pressSequentially('acme-shop', { delay: 55 });
  await until(st[1] + 2.3);
  await clickEl(page, page.locator('#nVer label').filter({ hasText: '18.0' }), { moveMs: 520, pre: 140 });
  await until(st[1] + 4.0);
  await hoverEl(page, page.locator('#nEd'), { moveMs: 450 });
  { const b = await boxOf(page.locator('#nRepo')); await until(st[1] + 5.5); await glide(page, b.x, b.y, 550); }

  // ---- C3: repository, "Create the repository on GitHub" checkbox
  await until(st[2] + 0.3);
  await clickEl(page, page.locator('#nRepo'), { moveMs: 350, pre: 100 });
  await page.locator('#nRepo').pressSequentially('acme/odoo-shop', { delay: 50 });
  await until(st[2] + 3.0);
  await hoverEl(page, page.locator('label.chk').filter({ has: page.locator('#nMake') }), { moveMs: 600, dx: -30 });
  await until(st[2] + 5.6);
  { const b = await boxOf(page.locator('label.chk').filter({ has: page.locator('#nMake') })); await glide(page, b.x + 120, b.y + 2, 450); }
  await until(st[2] + 9.4);
  await hoverEl(page, page.locator('#nTok'), { moveMs: 650 });

  // ---- C4: GitHub token -> Create and start
  await until(st[3] + 0.3);
  await clickEl(page, page.locator('#nTok'), { moveMs: 350, pre: 100 });
  await page.locator('#nTok').pressSequentially(FAKE_GITHUB_TOKEN, { delay: 14 });
  await until(st[3] + 2.2);
  const createBtn = page.locator('#newForm button.pri');
  await hoverEl(page, createBtn, { moveMs: 550 });
  await until(st[3] + 3.6);
  { const b = await boxOf(createBtn); await clickAt(page, b.x, b.y); }
  // project created -> console opens the Build log tab; switch to Build and make sure it sticks
  await page.waitForFunction(() => /#\/p\/\d+/.test(location.hash), null, { timeout: 10000 });
  await sleep(800);
  const buildTab = page.locator('button[data-t]').filter({ hasText: /^Build$/ });
  for (let i = 0; i < 8; i++) {
    const sel = await page.evaluate(() => [...document.querySelectorAll('button[data-t]')].find(b => b.textContent.trim() === 'Build')?.getAttribute('aria-selected'));
    if (sel === 'true') break;
    await buildTab.click({ force: true }).catch(() => {});
    await sleep(350);
  }
  await sleep(350);

  // ---- C5: first build, already succeeded
  await until(st[4] + 0.4);
  await hoverEl(page, page.locator('button.lnk').first(), { moveMs: 600, dx: -40 });
  await until(st[4] + 2.4);
  { const b = await boxOf(page.locator('button.lnk').first()); await glide(page, b.x - 260, b.y - 18, 600); }
  await until(st[4] + 4.6);
  { const b = await boxOf(page.locator('button.lnk').first()); await glide(page, b.x + 40, b.y + 6, 650); }
  await until(st[4] + 6.2);
  await hoverEl(page, page.locator('button').filter({ hasText: /^Copy log$/ }), { moveMs: 650 });

  // ---- C6: hover the branch tools, then open the Project tab
  const tools = ['Build log', 'Server log', 'Slow queries', 'Shell', 'Monitoring', 'Backup'];
  const toolTimes = [0.35, 1.25, 2.15, 3.05, 3.9, 4.7];
  for (let i = 0; i < tools.length; i++) {
    await until(st[5] + toolTimes[i]);
    await hoverEl(page, tabBtn(tools[i]), { moveMs: 380 });
  }
  await until(st[5] + 6.0);
  await hoverEl(page, tabBtn('Project'), { moveMs: 500 });
  await until(st[5] + 6.65);
  await tabBtn('Project').click();
  await sleep(800);

  // ---- C7: Project tab: repository, webhook payload URL / secret / check
  const copyBtns = page.locator('button').filter({ hasText: /^Copy$/ });
  console.log('[console] visible Copy buttons:', await copyBtns.count());
  await until(st[6] + 0.5);
  // first Copy button in the webhook box = payload URL
  await hoverEl(page, copyBtns.nth(0), { moveMs: 650 });
  await until(st[6] + 1.9);
  { const b = await boxOf(copyBtns.nth(0)); await clickAt(page, b.x, b.y); }
  await sleep(500);
  await until(st[6] + 3.4);
  await hoverEl(page, copyBtns.nth(1), { moveMs: 550 });
  await until(st[6] + 4.8);
  await hoverEl(page, page.locator('button').filter({ hasText: /^Check the webhook$/ }), { moveMs: 550 });
  await until(st[6] + 6.3);
  await page.evaluate(() => document.querySelector('#pRepo')?.scrollIntoView({ block: 'center', behavior: 'smooth' }));
  await sleep(600);
  await hoverEl(page, page.locator('#pRepo'), { moveMs: 550 });

  // ---- C8: new development branch
  await until(st[7] + 0.3);
  const devSummary = page.locator('details[data-acc="dev"] summary');
  await clickEl(page, devSummary, { moveMs: 600, pre: 120 });
  await sleep(400);
  await until(st[7] + 1.9);
  const addDev = page.locator('button.addbr[data-stage="dev"]');
  await hoverEl(page, addDev, { moveMs: 450 });
  await until(st[7] + 2.6);
  { const b = await boxOf(addDev); await clickAt(page, b.x, b.y); }
  await page.waitForSelector('#brDlg', { state: 'visible', timeout: 5000 });
  await sleep(500);
  await until(st[7] + 3.5);
  await clickEl(page, page.locator('#bName'), { moveMs: 450, pre: 100 });
  await page.locator('#bName').pressSequentially('feature/margins', { delay: 45 });
  await until(st[7] + 5.6);
  await hoverEl(page, page.locator('#bStage'), { moveMs: 500 });
  await until(st[7] + 6.6);
  { const b = await boxOf(page.locator('#brForm button.pri')); await glide(page, b.x, b.y, 550); }
  await until(st[7] + 7.3);
  { const b = await boxOf(page.locator('#brForm button.pri')); await clickAt(page, b.x, b.y); }
  await page.waitForFunction(() => [...document.querySelectorAll('button.bb')].some(b => /feature\/margins/.test(b.innerText)), null, { timeout: 10000 });
  await sleep(800);
  for (let i = 0; i < 8; i++) {
    const sel = await page.evaluate(() => [...document.querySelectorAll('button[data-t]')].find(b => b.textContent.trim() === 'Build')?.getAttribute('aria-selected'));
    if (sel === 'true') break;
    await buildTab.click({ force: true }).catch(() => {});
    await sleep(350);
  }
  await sleep(350);

  // ---- C9: the new branch: its own build, tools, Deploy to production
  await until(st[8] + 0.5);
  await hoverEl(page, page.locator('button.lnk').first(), { moveMs: 520, dx: -40 });
  await until(st[8] + 2.4);
  await hoverEl(page, page.locator('button').filter({ hasText: /^Deploy to production$/ }), { moveMs: 650 });
  await until(st[8] + 4.9);
  { const b = await boxOf(page.locator('button').filter({ hasText: /^Deploy to production$/ })); await glide(page, b.x - 120, b.y - 2, 500); }
  await until(st[8] + 6.3);
  await hoverEl(page, page.locator('button.bb').filter({ hasText: /feature\/margins/ }), { moveMs: 650 });

  // ---- C10: Branch tab (automatic build on push) -> back to Deploy to production
  await until(st[9] + 0.4);
  await hoverEl(page, tabBtn('Branch'), { moveMs: 450 });
  await until(st[9] + 1.0);
  await tabBtn('Branch').click();
  await sleep(850);
  await until(st[9] + 2.0);
  const chks = page.locator('input[type=checkbox]');
  console.log('[console] checkboxes on Branch tab:', await chks.count());
  await hoverEl(page, chks.first(), { moveMs: 600, dx: 18 });
  await until(st[9] + 4.2);
  await hoverEl(page, page.locator('button').filter({ hasText: /^Deploy to production$/ }), { moveMs: 700 });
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
