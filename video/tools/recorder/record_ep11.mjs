// Episode 11 — real recordings (Playwright Chrome, 1600x900, English)
// Scenes: API terminal (real HTTP and WebSocket calls to the local Forgia backend) -> docs (Swagger UI)
// -> the Forgia console showing the new branch, its build log and the Activity page.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep11');
const VO = path.join(WORK, 'vo_ep11', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep11_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep11_demo.json');
const TERMINAL_HTML = path.resolve(__dirname, '..', 'ep11_terminal.html');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const HTML = fs.readFileSync(TERMINAL_HTML, 'utf8');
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

async function openTerminal(browser, dir) {
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'dark',
  });
  await ctx.addInitScript(CURSOR_JS);
  await ctx.addInitScript((cfg) => { window.__CFG = cfg; }, { token: info.api_token, api: 'http://127.0.0.1:8000' });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[term] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[term pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(PRIMARY_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.setContent(HTML, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#cur');
  await page.mouse.move(760, 640);
  await sleep(750);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

// ------------------------------------------------------------------ scenes

async function recordIntro(browser) {
  const scene = 'intro';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);

  await until(st[0] + 0.35);
  await page.evaluate(async () => { await T.type('export API=http://127.0.0.1:8000/api', 16); T.enter(); });
  await until(st[0] + 2.4);
  await page.evaluate(async () => { await T.type('export TOKEN=$(cat ~/.forgia_token)', 18); T.enter(); });
  await until(st[0] + 4.8);
  await page.evaluate(async () => { await T.comment('# every request: Authorization: Bearer $TOKEN', 22); });
  await until(st[1] + 0.1);
  await page.evaluate(async () => { await T.type('curl -s $API/projects -H "Authorization: Bearer $TOKEN"', 24); });
  await until(st[1] + 1.95);
  await page.evaluate(async () => { T.enter(); await T.projects(); });
  mark('projects');
  await until(st[1] + 3.6);
  await glide(page, 760, 520, 550);
  await until(st[1] + 4.8);
  await glide(page, 900, 680, 500);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordBranch(browser) {
  const scene = 'branch';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);

  await until(st[0] + 0.25);
  await page.evaluate(async () => {
    await T.type('curl -s -X POST $API/projects/1/branches -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d \'{"name":"feature/api","stage":"dev"}\'', 11);
  });
  await until(st[0] + 2.65);
  const br = await page.evaluate(async () => { T.enter(); const b = await T.createBranch('feature/api', 'dev'); window.__br = b; return b; });
  mark('branch ' + JSON.stringify(br));
  await until(st[1] + 0.2);
  await page.evaluate(async () => { await T.comment('# rebuild  POST /branches/4/builds', 14); });
  await until(st[1] + 1.15);
  await page.evaluate(async () => { await T.comment('# backup   POST /projects/1/backups', 14); });
  await until(st[1] + 2.15);
  await page.evaluate(async () => { await T.comment('# promote  POST /branches/4/merge', 14); });
  await until(st[1] + 3.4);
  await glide(page, 700, 360, 520);
  await until(st[1] + 4.6);
  await glide(page, 860, 560, 480);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordDocs(browser) {
  const scene = 'docs';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US',
  });
  await ctx.addInitScript(CURSOR_JS);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[docs] error:', m.text().slice(0, 160)); });
  const t0 = Date.now();
  await page.goto(PRIMARY_URL + 'docs', { waitUntil: 'load', timeout: 30000 });
  await page.waitForSelector('.opblock', { timeout: 15000 });
  await page.mouse.move(1100, 640);
  await sleep(800);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);

  const auth = page.locator('.btn.authorize').first();
  await until(st[0] + 0.25);
  await glide(page, 900, 500, 500);
  await until(st[0] + 1.05);
  await hoverEl(page, auth, { moveMs: 520 });
  await until(st[0] + 1.55);
  const proj = page.locator('.opblock').filter({ hasText: '/api/projects' }).first();
  await proj.scrollIntoViewIfNeeded().catch(() => {});
  await page.waitForTimeout(250);
  const boxP = await boxOf(proj);
  await until(st[0] + 1.85);
  await glide(page, boxP.x - 160, boxP.y, 480);
  await until(st[0] + 2.7);
  const branch = page.locator('.opblock').filter({ hasText: '/branches/{bid}/builds' }).first();
  await branch.scrollIntoViewIfNeeded().catch(() => {});
  await page.waitForTimeout(250);
  const boxB = await branch.first().boundingBox().catch(() => null);
  if (boxB) await glide(page, Math.round(boxB.x + 260), Math.round(boxB.y + Math.min(22, boxB.height / 2)), 520);
  await until(st[0] + 3.7);
  const build = page.locator('.opblock').filter({ hasText: '/api/ws' }).first();
  if (await build.count().catch(() => 0)) {
    await build.scrollIntoViewIfNeeded().catch(() => {});
    const bb = await build.first().boundingBox().catch(() => null);
    if (bb) await glide(page, Math.round(bb.x + 200), Math.round(bb.y + 20), 450);
  } else {
    await glide(page, 820, 480, 450);
  }
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordBuild(browser) {
  const scene = 'build';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);

  await until(st[0] + 0.25);
  await page.evaluate(async () => {
    await T.type('curl -s -X POST $API/branches/4/builds -H "Authorization: Bearer $TOKEN"', 20);
  });
  await until(st[1] - 0.75);
  const rb = await page.evaluate(async () => { T.enter(); const b = await T.rebuild(4); window.__rb = b; return b; });
  mark('rebuild ' + JSON.stringify(rb));
  await until(st[1] + 0.15);
  await page.evaluate(async () => {
    await T.type('websocat "ws://127.0.0.1:8000/api/ws/builds/5?token=$TOKEN"', 19);
  });
  await until(st[1] + 1.6);
  await page.evaluate(() => { T.enter(); window.__stream = T.streamBuild(5); });
  mark('websocket open');
  await until(st[1] + 2.6);
  await glide(page, 760, 560, 520);
  await until(st[1] + 4.4);
  await glide(page, 900, 720, 520);
  await page.evaluate(() => window.__stream).catch(() => {});
  mark('websocket closed');
  await until(st[2] + 0.35);
  await glide(page, 720, 620, 520);
  await until(st[2] + 1.7);
  await glide(page, 860, 800, 500);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordShell(browser) {
  const scene = 'shell';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);

  await until(st[0] + 0.3);
  await page.evaluate(async () => {
    await T.type('websocat "ws://127.0.0.1:8000/api/ws/branches/3/shell?token=$TOKEN"', 15);
  });
  await until(st[0] + 1.85);
  await page.evaluate(async () => { T.enter(); await T.shellOpen(3); });
  mark('shell connected');
  await until(st[1] + 0.05);
  await page.evaluate(async () => { await T.type('odoo --version', 24); });
  await until(st[1] + 0.55);
  await page.evaluate(async () => { T.enter(); await T.shellSend('odoo --version'); });
  await until(st[1] + 1.35);
  await page.evaluate(async () => { await T.type('psql -c "select count(*) from res_users"', 18); });
  await until(st[1] + 2.7);
  await page.evaluate(async () => { T.enter(); await T.shellSend('psql -c "select count(*) from res_users"'); });
  mark('shell replies');
  await until(st[1] + 3.5);
  await glide(page, 760, 620, 500);
  await until(st[1] + 4.4);
  await glide(page, 840, 720, 450);
  await until(end);
  await page.evaluate(() => T.shellClose()).catch(() => {});
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordConsole(browser) {
  const scene = 'console';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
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
  await page.goto(PRIMARY_URL + `#/p/${info.pid}/b/4/build/5`, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await page.waitForSelector('#logT', { timeout: 10000 });
  await page.waitForFunction(() => (document.querySelector('#logT')?.innerText || '').includes('Build finished'), null, { timeout: 10000 }).catch(() => {});
  await page.mouse.move(1300, 760);
  await sleep(850);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.35);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 520, dx: 40 });
  await until(st[0] + 1.3);
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /feature\/api/ }).first(), { moveMs: 520, dx: -20 }).catch(() => {});
  await until(st[0] + 2.2);
  await hoverEl(page, page.locator('#logT'), { moveMs: 520, dx: -120, dy: 80 });
  await until(st[0] + 3.3);
  await hoverEl(page, page.locator('#logH'), { moveMs: 500, dx: -80 }).catch(() => {});
  await until(st[1] + 0.1);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 520 });
  await until(st[1] + 0.55);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 140, pre: 70 });
  await page.waitForSelector('button[data-st="registro"]', { timeout: 8000 });
  const tab = page.locator('button[data-st="registro"]');
  await hoverEl(page, tab, { moveMs: 520 });
  await until(st[1] + 1.25);
  await clickEl(page, tab, { moveMs: 160, pre: 70 });
  await page.waitForFunction(() => /emergency token/i.test(document.querySelector('#sysPane')?.innerText || ''), null, { timeout: 10000 }).catch(() => {});
  await sleep(600);
  mark('activity');
  const rowRebuild = page.locator('#sysPane tr, #sysPane .row2, #sysPane li').filter({ hasText: /Rebuild|Branch created/i }).first();
  await until(st[1] + 2.2);
  await hoverEl(page, rowRebuild, { moveMs: 520, dx: 80 }).catch(() => {});
  await until(st[1] + 3.1);
  await hoverEl(page, page.locator('#sysPane').locator('text=Branch created').first(), { moveMs: 520, dx: 40 }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['intro', 'branch', 'docs', 'build', 'shell', 'console'];
const FUNCS = { intro: recordIntro, branch: recordBranch, docs: recordDocs, build: recordBuild, shell: recordShell, console: recordConsole };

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
