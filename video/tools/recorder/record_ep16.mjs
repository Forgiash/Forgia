// Episode 16 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: enable (System > Assistant: Off, pick provider, paste the OpenRouter key, pick the model
// from the catalogue, filter free, Save and test -> On, speech bubble appears) -> ask (the assistant
// answers a question citing the manual, click a citation to open the PDF) -> off (System > Assistant:
// tick Remove this provider's saved key, save -> Off, bubble disappears).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep16');
const VO = path.join(WORK, 'vo_ep16', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep16_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep16_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const PRIMARY_URL = 'http://127.0.0.1:8000/';
const GAP = 0.28;
const LEAD = 0.35;
const TAIL = 0.8;
const API_KEY = 'sk-or-v1-7b3e9c2a5d1f4e8a6c0b9d2f5a7e1c3e';
const QUESTION = 'Where do I enter the API key for the assistant?';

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

async function mainScrollTo(page, y, dur = 420) {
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
  await sleep(110);
}

async function scrollToSel(page, selector, offset = 190, dur = 420) {
  const y = await page.evaluate(([selector, offset]) => {
    const el = document.querySelector(selector);
    const main = document.querySelector('#main');
    if (!el || !main) return null;
    const r = el.getBoundingClientRect(), mr = main.getBoundingClientRect();
    return Math.max(0, main.scrollTop + r.top - mr.top - offset);
  }, [selector, offset]);
  if (y != null) await mainScrollTo(page, y, dur);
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

async function openConsole(browser, dir) {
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
  await page.goto(PRIMARY_URL + `#/p/${info.pid}/b/${info.main}`, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await page.waitForTimeout(700);
  await page.mouse.move(1150, 700);
  await sleep(500);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until, t0 };
}

// ------------------------------------------------------------------ scenes

async function recordEnable(browser) {
  const scene = 'enable';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: System -> Assistant tab
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 460 });
  await until(st[0] + 1.3);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 120, pre: 70 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  await sleep(350);
  await until(st[0] + 1.95);
  await hoverEl(page, page.locator('button[data-st="assistente"]'), { moveMs: 420 });
  await until(st[0] + 2.55);
  await clickEl(page, page.locator('button[data-st="assistente"]'), { moveMs: 130, pre: 70 });
  await page.waitForSelector('#asProv', { timeout: 8000 });
  await page.waitForFunction(() => document.querySelectorAll('#asPick option').length > 1, null, { timeout: 8000 });
  await sleep(450);
  mark('assistant tab open');
  await until(st[0] + 3.9);
  await hoverEl(page, page.locator('#sysPane .tag').first(), { moveMs: 460 });
  await until(st[0] + 5.1);
  await glide(page, 700, 520, 460);

  // sentence 2: providers
  await until(st[1] + 0.15);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 460, dx: -170 });
  await until(st[1] + 1.7);
  await page.locator('#asProv').selectOption('anthropic');
  await sleep(450);
  mark('provider anthropic');
  await until(st[1] + 2.7);
  await hoverEl(page, page.locator('#asFields small.note').first(), { moveMs: 460, dx: -60, dy: 6 }).catch(() => {});
  await until(st[1] + 4.1);
  await hoverEl(page, page.locator('#asFields a[target="_blank"]').first(), { moveMs: 460 }).catch(() => {});
  await until(st[1] + 5.3);
  await page.locator('#asProv').selectOption('openai');
  await sleep(400);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 360, dx: -150 });
  await until(st[1] + 6.7);
  await page.locator('#asProv').selectOption('openrouter');
  await page.waitForFunction(() => document.querySelectorAll('#asPick option').length > 1, null, { timeout: 8000 });
  await sleep(450);
  mark('provider openrouter');
  await until(st[1] + 7.8);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 420, dx: -150 });
  await until(st[1] + 9.1);
  await hoverEl(page, page.locator('#asFields small.note').first(), { moveMs: 480, dx: -80, dy: 10 }).catch(() => {});

  // sentence 3: Create the key, paste it into Key
  await until(st[2] + 0.1);
  await hoverEl(page, page.locator('#asFields a[target="_blank"]').first(), { moveMs: 420, dx: -8 });
  await until(st[2] + 1.15);
  await mainScrollTo(page, 0, 380);
  await hoverEl(page, page.locator('#asKey'), { moveMs: 420 });
  await until(st[2] + 1.65);
  await clickEl(page, page.locator('#asKey'), { moveMs: 90, pre: 50 });
  await page.locator('#asKey').pressSequentially(API_KEY, { delay: 40 });
  mark('key typed');
  await until(st[2] + 4.15);
  await hoverEl(page, page.locator('#asModel'), { moveMs: 420, dx: -140 });
  await until(st[2] + 5.25);
  await mainScrollTo(page, 150, 420);

  // sentence 4: model from catalogue, filter free, back to default
  await until(st[3] + 0.05);
  await hoverEl(page, page.locator('#asFind'), { moveMs: 420 });
  await until(st[3] + 0.5);
  await clickEl(page, page.locator('#asFind'), { moveMs: 90, pre: 50 });
  await page.locator('#asFind').pressSequentially('free', { delay: 95 });
  await sleep(350);
  mark('filter free');
  await until(st[3] + 1.35);
  await hoverEl(page, page.locator('#asPick'), { moveMs: 440, dy: 20 });
  await until(st[3] + 2.15);
  await page.locator('#asPick').selectOption('qwen/qwen3-235b-a22b:free');
  await sleep(300);
  await until(st[3] + 2.5);
  await hoverEl(page, page.locator('#asModel'), { moveMs: 420, dx: -120 });
  await until(st[3] + 3.2);
  await hoverEl(page, page.locator('#asFind'), { moveMs: 380, dx: -40 });
  await until(st[3] + 3.55);
  await clickEl(page, page.locator('#asFind'), { moveMs: 90, pre: 50 });
  await page.locator('#asFind').press('Control+A');
  await page.locator('#asFind').press('Backspace');
  await sleep(350);
  await until(st[3] + 4.35);
  await hoverEl(page, page.locator('#asPick'), { moveMs: 400, dy: 10 });
  await until(st[3] + 4.75);
  await page.locator('#asPick').selectOption('~anthropic/claude-sonnet-latest');
  await sleep(300);
  mark('default model picked');
  await until(st[3] + 5.2);
  await hoverEl(page, page.locator('#asModel'), { moveMs: 420, dx: -120 });
  await until(st[3] + 6.15);
  await page.locator('[data-a="astest"]').scrollIntoViewIfNeeded().catch(() => {});
  await mainScrollTo(page, 9999, 420);

  // sentence 5: Save and test -> toast, On tag, bubble in the top bar
  await until(st[4] + 0.1);
  await hoverEl(page, page.locator('[data-a="astest"]'), { moveMs: 460 });
  await until(st[4] + 0.7);
  await clickEl(page, page.locator('[data-a="astest"]'), { moveMs: 120, pre: 70 });
  mark('save and test clicked');
  await page.waitForSelector('#toasts .toast', { timeout: 10000 });
  mark('toast: ' + (await page.locator('#toasts .toast').first().innerText()).replace(/\s+/g, ' '));
  await page.waitForFunction(() => /^On$/.test(document.querySelector('#sysPane .tag')?.textContent?.trim() || ''), null, { timeout: 8000 }).catch(() => {});
  await until(st[4] + 2.45);
  await mainScrollTo(page, 0, 520);
  await until(st[4] + 3.35);
  await hoverEl(page, page.locator('#sysPane .tag').first(), { moveMs: 460, dx: 0 });
  await until(st[4] + 4.3);
  await hoverEl(page, page.locator('#sysPane > p').nth(1), { moveMs: 460, dx: -120 }).catch(() => {});
  await until(st[4] + 5.2);
  await hoverEl(page, page.locator('#asstBtn'), { moveMs: 720 });
  await until(st[4] + 6.6);
  await hoverEl(page, page.locator('#asstBtn'), { moveMs: 380, dx: 4, dy: 3 });
  await until(st[4] + 7.6);
  await hoverEl(page, page.locator('#sysPane .tag').first(), { moveMs: 620, dx: 0 });
  await until(st[4] + 8.6);
  await glide(page, 760, 330, 520);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordAsk(browser) {
  const scene = 'ask';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  await page.waitForSelector('#asstBtn:not([hidden])', { timeout: 8000 });

  // sentence 1: speech bubble, click, type the question, send
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('#asstBtn'), { moveMs: 460 });
  await until(st[0] + 1.05);
  await clickEl(page, page.locator('#asstBtn'), { moveMs: 110, pre: 70 });
  await page.waitForSelector('#asstDlg[open]', { timeout: 6000 });
  await sleep(450);
  await until(st[0] + 1.9);
  await hoverEl(page, page.locator('#asstS'), { moveMs: 440, dx: -120 });
  await until(st[0] + 2.8);
  await hoverEl(page, page.locator('#asstLog .amsg.a').first(), { moveMs: 460, dx: -100 });
  await until(st[0] + 3.45);
  await hoverEl(page, page.locator('#asstQ'), { moveMs: 420, dx: -120 });
  await until(st[0] + 3.8);
  await clickEl(page, page.locator('#asstQ'), { moveMs: 100, pre: 60 });
  await page.locator('#asstQ').pressSequentially(QUESTION, { delay: 25 });
  mark('question typed');
  await until(st[0] + 5.35);
  await hoverEl(page, page.locator('#asstSend'), { moveMs: 420 });
  await until(st[0] + 5.95);
  await clickEl(page, page.locator('#asstSend'), { moveMs: 100, pre: 70 });
  mark('sent');
  await page.waitForSelector('#asstLog .asrc', { timeout: 10000 });
  await page.waitForFunction(() => !document.querySelector('#asstSend')?.disabled, null, { timeout: 8000 }).catch(() => {});
  await sleep(450);
  mark('answer shown');

  // sentence 2: the answer, citations, the section chip
  const ans = page.locator('#asstLog .amsg.a').last();
  await until(st[1] + 0.65);
  await hoverEl(page, ans, { moveMs: 520, dx: -150, dy: -95 });
  await until(st[1] + 1.9);
  await hoverEl(page, ans, { moveMs: 460, dx: -80, dy: 25 });
  await until(st[1] + 3.3);
  await hoverEl(page, page.locator('#asstLog .asrc button').first(), { moveMs: 520 });
  await until(st[1] + 4.7);
  await hoverEl(page, page.locator('#asstLog .cite').nth(1), { moveMs: 480 });
  await until(st[1] + 6.0);
  await hoverEl(page, page.locator('#asstLog .cite').nth(2), { moveMs: 460 });
  await until(st[1] + 7.0);
  await hoverEl(page, page.locator('#asstLog .asrc button').first(), { moveMs: 480 });

  // sentence 3: click a citation -> PDF at page 49 (section 8.12)
  await until(st[2] + 0.15);
  await hoverEl(page, page.locator('#asstLog .cite').first(), { moveMs: 440 });
  await until(st[2] + 0.85);
  await clickEl(page, page.locator('#asstLog .cite').first(), { moveMs: 100, pre: 70 });
  await page.waitForSelector('#helpDlg[open]', { timeout: 6000 });
  mark('pdf open');
  await sleep(1300);
  await until(st[2] + 2.3);
  await glide(page, 1060, 420, 620);
  await until(st[2] + 3.5);
  await glide(page, 1010, 560, 520);
  await until(st[2] + 4.7);
  await glide(page, 960, 620, 480);
  await until(st[2] + 5.7);
  await hoverEl(page, page.locator('#helpS'), { moveMs: 520, dx: -50 });
  await until(st[2] + 6.9);
  await glide(page, 1180, 330, 520);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordOff(browser) {
  const scene = 'off';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openConsole(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  await page.waitForSelector('#asstBtn:not([hidden])', { timeout: 8000 });

  // sentence 1: System -> Assistant, tick Remove this provider's saved key, save
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 460 });
  await until(st[0] + 0.95);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 120, pre: 70 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  await sleep(350);
  await until(st[0] + 1.55);
  await hoverEl(page, page.locator('button[data-st="assistente"]'), { moveMs: 420 });
  await until(st[0] + 2.1);
  await clickEl(page, page.locator('button[data-st="assistente"]'), { moveMs: 130, pre: 70 });
  await page.waitForSelector('#asProv', { timeout: 8000 });
  await page.waitForFunction(() => document.querySelectorAll('#asPick option').length > 1, null, { timeout: 8000 });
  await sleep(500);
  mark('assistant tab open');
  await until(st[0] + 3.05);
  await scrollToSel(page, '#asNoKey', 280, 420);
  await sleep(220);
  await hoverEl(page, page.locator('#asNoKey'), { moveMs: 440, dx: -6 });
  await until(st[0] + 4.15);
  await clickEl(page, page.locator('#asNoKey'), { moveMs: 100, pre: 60 });
  await sleep(250);
  mark('remove key ticked');
  await until(st[0] + 5.0);
  await scrollToSel(page, '[data-a="assave"]', 300, 380);
  await hoverEl(page, page.locator('[data-a="assave"]'), { moveMs: 440 });
  await until(st[0] + 5.55);
  await clickEl(page, page.locator('[data-a="assave"]'), { moveMs: 110, pre: 70 });
  await page.waitForSelector('#toasts .toast', { timeout: 8000 });
  mark('saved: ' + (await page.locator('#toasts .toast').first().innerText()).replace(/\s+/g, ' '));
  await page.waitForFunction(() => /^Off$/.test(document.querySelector('#sysPane .tag')?.textContent?.trim() || ''), null, { timeout: 8000 }).catch(() => {});
  await sleep(300);
  await until(st[0] + 6.45);
  await mainScrollTo(page, 0, 520);

  // sentence 2: Off, the note, providers keep their keys, the bubble is gone
  await until(st[1] + 0.15);
  await hoverEl(page, page.locator('#sysPane .tag').first(), { moveMs: 440 });
  await until(st[1] + 1.05);
  await hoverEl(page, page.locator('#sysPane > p').nth(1), { moveMs: 460, dx: -110 }).catch(() => {});
  await until(st[1] + 1.95);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 460, dx: -160 });
  await until(st[1] + 2.95);
  await hoverEl(page, page.locator('#sysPane p.note').last(), { moveMs: 480, dx: -150, dy: 0 }).catch(() => {});
  await until(st[1] + 4.2);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 480, dx: -160 });
  await until(st[1] + 5.1);
  await glide(page, 1225, 32, 620);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['enable', 'ask', 'off'];
const FUNCS = { enable: recordEnable, ask: recordAsk, off: recordOff };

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
