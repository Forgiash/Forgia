// Episode 1 — real screen recordings (Playwright Chromium, 1600x900, English UI)
// Records: forgiash.com/en/install.html scenes and the real Forgia console (local fake runtime).
// Reads _work/vo/timings.json to pace the cursor and clicks to the voice-over.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec');
const VO = path.join(WORK, 'vo', 'timings.json');
const CONSOLE_URL = 'http://127.0.0.1:8000/';
const CONSOLE_TOKEN = 'f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3';
const SITE = 'https://forgiash.com/en/install.html';

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const GAP = 0.28; // pause between sentences (seconds), same as in assemble
const LEAD = 0.35; // voice starts 0.35s after the clip start
const TAIL = 0.8; // pause after the last sentence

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

async function glide(page, x, y, ms = 420) {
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

async function clickEl(page, locator, { moveMs = 420, pre = 120 } = {}) {
  const box = await locator.boundingBox();
  if (!box) throw new Error('element without bounding box');
  const x = Math.round(box.x + box.width / 2), y = Math.round(box.y + box.height / 2);
  await glide(page, x, y, moveMs);
  await sleep(pre);
  await clickAt(page, x, y);
  return { x, y };
}

async function boxOf(page, selector, nth = 0) {
  const el = page.locator(selector).nth(nth);
  const box = await el.boundingBox();
  if (!box) throw new Error('no box for ' + selector + ' #' + nth);
  return { x: Math.round(box.x + box.width / 2), y: Math.round(box.y + box.height / 2), box };
}

async function newPage(browser, scene, { consolePreset = false } = {}) {
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US',
    colorScheme: 'light',
  });
  await ctx.addInitScript(CURSOR_JS);
  if (consolePreset) {
    await ctx.addInitScript(() => {
      try {
        if (!localStorage.getItem('forgia.lang')) localStorage.setItem('forgia.lang', 'en');
        if (!localStorage.getItem('forgia.theme')) localStorage.setItem('forgia.theme', 'light');
      } catch (e) {}
    });
  }
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log(`[${scene}] console error:`, m.text().slice(0, 160)); });
  return { ctx, page };
}

async function finish(page, ctx, scene, extra = {}) {
  const video = page.video();
  await page.close();
  const tmp = await video.path();
  await ctx.close();
  const out = path.join(REC, `${scene}.webm`);
  fs.copyFileSync(tmp, out);
  return { video: out, ...extra };
}

async function record(browser, scene, fn, opts = {}) {
  const { ctx, page } = await newPage(browser, scene, opts);
  const t0 = Date.now();
  const marks = await fn(page, t0);
  const wall = (Date.now() - t0) / 1000;
  const info = await finish(page, ctx, scene, marks || {});
  const meta = { ...info, wall };
  console.log(`recorded ${scene}: wall=${wall.toFixed(1)}s lead=${(meta.lead ?? 0).toFixed(2)}s`);
  return meta;
}

// ---------------------------------------------------------------- scenes

async function openSite(page, hash) {
  await page.goto(SITE + hash, { waitUntil: 'load', timeout: 60000 });
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
  await page.evaluate((h) => {
    const el = document.querySelector(h);
    if (el) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 84);
  }, hash);
  await sleep(450);
}

async function sceneSiteNeed(browser) {
  const st = sentenceStarts('site_need');
  const end = sceneEnd('site_need');
  return record(browser, 'site_need', async (page, t0) => {
    await openSite(page, '#requisiti');
    const lead = (Date.now() - t0) / 1000;
    const until = async (t) => sleep((t - ((Date.now() - t0) / 1000 - lead)) * 1000);
    await page.mouse.move(1320, 800);
    await page.mouse.move(1300, 790);

    let c = await boxOf(page, '#requisiti .card', 0);
    await until(st[0] + 0.15);
    await glide(page, c.x, c.y - 20, 650);
    await until(st[1] - 0.25);
    c = await boxOf(page, '#requisiti .card', 1);
    await glide(page, c.x, c.y - 20, 650);
    await until(st[2] - 0.25);
    c = await boxOf(page, '#requisiti .card', 2);
    await glide(page, c.x, c.y - 20, 650);
    await until(end);
    return { lead };
  });
}

async function sceneSiteCommands(browser) {
  const st = sentenceStarts('site_commands');
  const end = sceneEnd('site_commands');
  return record(browser, 'site_commands', async (page, t0) => {
    await openSite(page, '#installa');
    const lead = (Date.now() - t0) / 1000;
    const until = async (t) => sleep((t - ((Date.now() - t0) / 1000 - lead)) * 1000);
    await page.mouse.move(1320, 800);

    await until(st[0] + 0.45);
    await clickEl(page, page.locator('button[data-copy="#codeVps"]'), { moveMs: 750, pre: 160 });

    const code = (await boxOf(page, '#codeVps')).box;
    await until(st[1] + 0.15);
    await glide(page, code.x - 130, code.y - code.height * 0.27, 750);
    await until(st[1] + 1.5);
    await glide(page, code.x - 60, code.y - code.height * 0.02, 750);
    await until(st[1] + 2.9);
    await glide(page, code.x - 70, code.y + code.height * 0.24, 750);
    await until(st[1] + 4.6);
    await glide(page, code.x + 40, code.y + code.height * 0.36, 800);
    await until(end);
    return { lead };
  });
}

async function sceneSiteDomain(browser) {
  const st = sentenceStarts('site_domain');
  const end = sceneEnd('site_domain');
  return record(browser, 'site_domain', async (page, t0) => {
    await openSite(page, '#installa');
    const lead = (Date.now() - t0) / 1000;
    const until = async (t) => sleep((t - ((Date.now() - t0) / 1000 - lead)) * 1000);
    await page.mouse.move(1320, 790);

    await until(st[0] + 0.45);
    await clickEl(page, page.locator('[data-tabs] [data-tab="manuale"]'), { moveMs: 750, pre: 150 });
    await sleep(650);
    const mcode = (await boxOf(page, '#codeManual')).box;
    await glide(page, mcode.x - 80, mcode.y - mcode.height * 0.2, 650);

    await until(st[1] - 0.15);
    await clickEl(page, page.locator('[data-tabs] [data-tab="vps"]'), { moveMs: 700, pre: 150 });
    await sleep(650);
    const nb = await page.locator('.tab-panel[data-panel="vps"] .note').boundingBox();
    if (nb) await glide(page, Math.round(nb.x + 140), Math.round(nb.y + nb.height / 2), 700);
    await until(end);
    return { lead };
  });
}

async function sceneConsole(browser) {
  const stLogin = sentenceStarts('console_login');
  return record(browser, 'console', async (page, t0) => {
    await page.goto(CONSOLE_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForSelector('#loginForm', { state: 'visible', timeout: 15000 });
    await sleep(600);
    const lead = (Date.now() - t0) / 1000;
    const rel = () => (Date.now() - t0) / 1000 - lead;
    const until = async (t) => sleep((t - rel()) * 1000);
    await page.mouse.move(1320, 800);

    // console_login sentence 1: rest on the sign-in dialog
    await until(stLogin[1] - 0.2);

    // console_login sentence 2: emergency token -> type -> sign in
    await clickEl(page, page.locator('#lgSwitch'), { moveMs: 550, pre: 90 });
    await sleep(220);
    const tok = await boxOf(page, '#tok');
    await glide(page, tok.x - 80, tok.y, 420);
    await sleep(120);
    await page.mouse.click(tok.x - 80, tok.y);
    await page.locator('#tok').pressSequentially(CONSOLE_TOKEN, { delay: 16 });
    await sleep(180);
    await clickEl(page, page.locator('#loginForm button.pri'), { moveMs: 500, pre: 100 });
    await page.waitForFunction(() => document.querySelectorAll('article.pc').length > 0, null, { timeout: 15000 });
    await sleep(260);
    const projStart = rel();
    const cut = projStart + 0.30;

    // console_project sentence 1: hover over the project card fields (card is 355x311)
    const cb = await page.locator('article.pc').first().boundingBox();
    const hover = (dx, dy, ms = 500) => glide(page, Math.round(cb.x + dx), Math.round(cb.y + dy), ms);
    await hover(180, 34, 520);   // project name
    await sleep(650);
    await hover(165, 84, 480);   // production status
    await sleep(900);
    await hover(220, 124, 420);  // version
    await sleep(750);
    await hover(220, 164, 400);  // repository
    await sleep(750);
    await hover(220, 204, 400);  // branches
    await sleep(450);
    await hover(220, 244, 400);  // last backup
    await sleep(450);

    // console_project sentence 2: open the project
    const cp = sentenceStarts('console_project');
    await until(cut + cp[1] + 0.05);
    await clickEl(page, page.locator('article.pc .go').first(), { moveMs: 600, pre: 120 });
    await page.waitForFunction(() => /#\/p\//.test(location.hash), null, { timeout: 15000 });
    await sleep(1000);
    const opened = rel();
    // left sidebar: production, staging, development
    await glide(page, 150, 262, 520); await sleep(700);
    await glide(page, 150, 320, 380); await sleep(520);
    await glide(page, 150, 365, 380); await sleep(520);
    // tabs: Build, Build log, Server log, Slow queries, Shell, Monitoring, Backup, Branch, Project, Collaborators
    await glide(page, 360, 222, 480); await sleep(520);
    await glide(page, 540, 222, 520); await sleep(520);
    await glide(page, 900, 222, 650); await sleep(520);
    await glide(page, 932, 190, 450); await sleep(400);
    const end = rel();
    await until(cut + sceneEnd('console_project'));
    return { lead, projStart, cut, opened, end };
  }, { consolePreset: true });
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const browser = await chromium.launch({
  headless: true,
  args: [
    '--host-resolver-rules=MAP forgiash.com 185.199.108.153, MAP www.forgiash.com 185.199.108.153',
    '--force-device-scale-factor=1',
  ],
});
const runners = {
  site_need: sceneSiteNeed,
  site_commands: sceneSiteCommands,
  site_domain: sceneSiteDomain,
  console: sceneConsole,
};
const metaFile = path.join(REC, 'rec.json');
let meta = fs.existsSync(metaFile) ? JSON.parse(fs.readFileSync(metaFile, 'utf8')) : {};
fs.mkdirSync(REC, { recursive: true });
for (const [name, fn] of Object.entries(runners)) {
  if (only.length && !only.includes(name)) continue;
  try {
    meta[name] = await fn(browser);
  } catch (e) {
    console.log(`ERROR in ${name}:`, e.message);
    meta[name] = { error: String(e.message) };
  }
  fs.writeFileSync(metaFile, JSON.stringify(meta, null, 1));
}
await browser.close();
console.log('meta written to', metaFile);
