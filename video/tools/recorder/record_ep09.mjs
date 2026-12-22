// Episode 9 — real recordings (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: console (Editor button -> local JupyterLab) -> lab (JupyterLab code + notebook) ->
// notebook (query cells + odoo-update terminal) -> restart (Restart Odoo, Branch tab) ->
// assistant (manual assistant dialog, PDF citation, System > Assistant).
import { chromium } from 'playwright';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep09');
const VO = path.join(WORK, 'vo_ep09', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep09_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep09_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const BRANCH_URL = `http://127.0.0.1:8000/#/p/${info.pid}/b/${info.branches['feature/invoicing']}`;
const LAB_URL = 'http://127.0.0.1:8899/__forgia/ide/lab';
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

async function dblEl(page, locator, { moveMs = 420 } = {}) {
  const b = await boxOf(locator);
  await glide(page, b.x, b.y, moveMs);
  await sleep(100);
  await page.mouse.dblclick(b.x, b.y, { delay: 55 });
  return b;
}

// Center of the first on-screen occurrence of a text inside rootSel (for the JupyterLab code editor).
async function textPoint(page, rootSel, sub) {
  const p = await page.evaluate(([rootSel, sub]) => {
    const root = document.querySelector(rootSel);
    if (!root) return null;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = w.nextNode())) {
      const i = n.textContent.indexOf(sub);
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i); r.setEnd(n, i + sub.length);
      const rect = r.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) return { x: rect.left + Math.min(rect.width / 2, 180), y: rect.top + rect.height / 2 };
    }
    return null;
  }, [rootSel, sub]).catch(() => null);
  if (!p) throw new Error('text not found in ' + rootSel + ': ' + sub);
  return p;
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
      localStorage.setItem('forgia.acc', JSON.stringify({ staging: true, dev: true }));
    } catch (e) {}
  }, sessionToken);
  return ctx;
}

async function openConsole(browser, dir) {
  const ctx = await newConsoleContext(browser, dir);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[console] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(BRANCH_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  await sleep(850);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

function freshLabWorkspace() {
  fs.rmSync(path.join(os.homedir(), '.jupyter', 'lab', 'workspaces'), { recursive: true, force: true });
}

async function openLab(browser, dir) {
  freshLabWorkspace();
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'light',
  });
  await ctx.addInitScript(CURSOR_JS);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[jlab] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[jlab pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(LAB_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForSelector('.jp-SideBar', { timeout: 30000 });
  await page.waitForFunction(() => document.querySelectorAll('.jp-DirListing-item').length > 0, null, { timeout: 15000 });
  await sleep(900);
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

async function recordConsole(browser) {
  const scene = 'console';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(1320, 760);
  const editor = page.locator('button[data-a="ide"]');
  const restart = page.locator('button[data-a="restart"]');
  const rebuild = page.locator('button[data-a="rebuild"]');

  await until(st[0] + 0.35);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 520, dx: 60 });
  await until(st[0] + 1.3);
  await hoverEl(page, editor, { moveMs: 520 });
  await until(st[0] + 2.35);
  await hoverEl(page, restart, { moveMs: 520 });
  await until(st[0] + 3.5);
  await hoverEl(page, rebuild, { moveMs: 480 });
  await until(st[1] - 0.55);
  await hoverEl(page, editor, { moveMs: 520 });
  const popupP = ctx.waitForEvent('page', { timeout: 6000 }).catch(() => null);
  await until(st[1] - 0.05);
  await clickEl(page, editor, { moveMs: 150, pre: 90 });
  mark('editor clicked');
  const popup = await popupP;
  if (popup) { popup.on('console', () => {}); popup.waitForLoadState('domcontentloaded', { timeout: 15000 }).catch(() => {}); }
  await sleep(600);
  const toast = page.locator('#toasts .toast, #toasts > div').first();
  await hoverEl(page, toast, { moveMs: 550, dx: -60 }).catch(() => {});
  await until(st[1] + 2.8);
  if (popup) {
    await popup.waitForURL(/8899|jupyter|__forgia\/ide\/lab/, { timeout: 12000 }).catch(() => {});
    mark('popup at ' + popup.url().slice(0, 60));
  }
  await until(st[1] + 4.0);
  await hoverEl(page, toast, { moveMs: 500, dx: -40 }).catch(() => {});
  await until(st[1] + 5.6);
  await hoverEl(page, editor, { moveMs: 520 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordLab(browser) {
  const scene = 'lab';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openLab(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(700, 520);

  await until(st[0] + 0.55);
  await dblEl(page, page.locator('.jp-DirListing-item', { hasText: 'acme_invoicing' }));
  await page.waitForFunction(() => [...document.querySelectorAll('.jp-DirListing-item')].some(x => x.innerText.includes('models')), null, { timeout: 5000 }).catch(() => {});
  await until(st[0] + 1.45);
  await dblEl(page, page.locator('.jp-DirListing-item', { hasText: 'models' }));
  await page.waitForFunction(() => [...document.querySelectorAll('.jp-DirListing-item')].some(x => x.innerText.includes('account_move.py')), null, { timeout: 5000 }).catch(() => {});
  await until(st[0] + 2.35);
  await dblEl(page, page.locator('.jp-DirListing-item', { hasText: 'account_move.py' }));
  await page.waitForSelector('.jp-FileEditor .cm-content', { timeout: 10000 }).catch(() => {});
  await sleep(700);
  mark('code open');
  await until(st[0] + 3.6);
  try {
    const p = await textPoint(page, '.jp-FileEditor', 'acme_priority');
    await glide(page, p.x, p.y, 520);
  } catch (e) { await glide(page, 800, 420, 450); }
  await until(st[0] + 4.8);
  await glide(page, 760, 330, 500);
  await until(st[1] - 0.75);
  await hoverEl(page, page.locator('.jp-BreadCrumbs-home'), { moveMs: 520 });
  await until(st[1] - 0.35);
  await clickEl(page, page.locator('.jp-BreadCrumbs-home'), { moveMs: 150, pre: 80 });
  await page.waitForFunction(() => [...document.querySelectorAll('.jp-DirListing-item')].some(x => x.innerText.includes('explore.ipynb')), null, { timeout: 6000 }).catch(() => {});
  await until(st[1] + 0.15);
  await dblEl(page, page.locator('.jp-DirListing-item', { hasText: 'explore.ipynb' }));
  await page.waitForSelector('.jp-Notebook .jp-Cell', { timeout: 15000 }).catch(() => {});
  mark('notebook open');
  await page.waitForFunction(() => /Odoo shell/.test(document.querySelector('#jp-main-statusbar')?.innerText || ''), null, { timeout: 20000 }).catch(() => {});
  await sleep(600);
  const sb = page.locator('#jp-main-statusbar');
  const ktext = sb.locator('text=Odoo shell').first();
  await until(st[1] + 3.9);
  await hoverEl(page, ktext, { moveMs: 550 }).catch(() => {});
  await until(st[1] + 4.9);
  await hoverEl(page, page.locator('.jp-NotebookPanel-notebook .jp-Toolbar-kernelName, .jp-NotebookPanel-toolbar').first(), { moveMs: 550 }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordNotebook(browser) {
  const scene = 'notebook';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openLab(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(700, 520);

  await dblEl(page, page.locator('.jp-DirListing-item', { hasText: 'explore.ipynb' }), { moveMs: 300 });
  await page.waitForSelector('.jp-Notebook .jp-Cell', { timeout: 15000 });
  mark('notebook open');
  await page.waitForFunction(() => /Odoo shell/.test(document.querySelector('#jp-main-statusbar')?.innerText || '')
    && /Idle/.test(document.querySelector('#jp-main-statusbar')?.innerText || ''), null, { timeout: 25000 }).catch(() => {});
  mark('kernel idle');
  const cells = page.locator('.jp-Notebook .jp-Cell');
  const outSel = '.jp-OutputArea-output';
  // cell 1: search_count
  await until(st[0] + 0.7);
  await hoverEl(page, cells.nth(0), { moveMs: 320, dx: -180 });
  await clickEl(page, cells.nth(0), { moveMs: 120, pre: 60 });
  await page.keyboard.press('Shift+Enter');
  await page.waitForFunction((sel) => document.querySelectorAll(sel).length >= 1, outSel, { timeout: 8000 }).catch(() => {});
  await sleep(700);
  mark('cell1');
  // cell 2: partners names
  await until(st[0] + 3.15);
  await hoverEl(page, cells.nth(1), { moveMs: 320, dx: -180 });
  await clickEl(page, cells.nth(1), { moveMs: 120, pre: 60 });
  await page.keyboard.press('Shift+Enter');
  await page.waitForFunction((sel) => document.querySelectorAll(sel).length >= 2, outSel, { timeout: 8000 }).catch(() => {});
  await sleep(900);
  mark('cell2');
  // cell 3: create + commit
  await until(st[0] + 5.45);
  await hoverEl(page, cells.nth(2), { moveMs: 320, dx: -180 });
  await clickEl(page, cells.nth(2), { moveMs: 120, pre: 60 });
  await page.keyboard.press('Shift+Enter');
  await page.waitForFunction((sel) => document.querySelectorAll(sel).length >= 3, outSel, { timeout: 8000 }).catch(() => {});
  await sleep(500);
  mark('cell3');
  const outs = page.locator(outSel);
  await hoverEl(page, outs.nth(1), { moveMs: 420, dx: -160 });
  await until(st[1] - 0.55);
  await page.locator('.lm-MenuBar-item', { hasText: /^File$/ }).hover();
  await page.locator('.lm-MenuBar-item', { hasText: /^File$/ }).click();
  await page.waitForSelector('.lm-Menu .lm-Menu-item', { timeout: 5000 });
  await page.locator('.lm-Menu .lm-Menu-itemLabel', { hasText: /^New$/ }).first().hover();
  await sleep(550);
  await page.locator('.lm-Menu .lm-Menu-item', { hasText: /Terminal/i }).last().click();
  await page.waitForSelector('.xterm', { timeout: 12000 });
  mark('terminal open');
  await sleep(500);
  await clickEl(page, page.locator('.xterm').first(), { moveMs: 200, pre: 80 });
  await page.keyboard.type('odoo-update acme_invoicing', { delay: 26 });
  await page.keyboard.press('Enter');
  mark('typed');
  await sleep(1800);
  await glide(page, 760, 300, 550);
  await until(st[1] + 4.6);
  await glide(page, 720, 420, 450);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordRestart(browser) {
  const scene = 'restart';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(1200, 700);
  const restart = page.locator('button[data-a="restart"]');
  const rebuild = page.locator('button[data-a="rebuild"]');
  const tabBtn = (name) => page.locator('button[data-t]').filter({ hasText: new RegExp('^' + name + '$') }).first();

  await until(st[0] + 0.35);
  await hoverEl(page, restart, { moveMs: 560 });
  await until(st[0] + 1.9);
  await clickEl(page, restart, { moveMs: 150, pre: 90 });
  mark('restart clicked');
  await sleep(650);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 500, dx: -50 }).catch(() => {});
  await until(st[1] + 0.1);
  await hoverEl(page, rebuild, { moveMs: 560 });
  await until(st[1] + 1.25);
  await hoverEl(page, tabBtn('Branch'), { moveMs: 500 });
  await until(st[1] + 1.75);
  await clickEl(page, tabBtn('Branch'), { moveMs: 170, pre: 80 });
  await page.waitForSelector('#sAuto', { timeout: 8000 }).catch(() => {});
  await sleep(650);
  await until(st[1] + 2.9);
  await hoverEl(page, page.locator('#sAuto'), { moveMs: 520, dx: -40 });
  await until(st[1] + 3.8);
  await hoverEl(page, page.locator('#pane p.note').filter({ hasText: /Every push to this branch/i }).first(), { moveMs: 520, dx: -90 }).catch(() => {});
  await until(st[1] + 4.8);
  await hoverEl(page, restart, { moveMs: 560 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordAssistant(browser) {
  const scene = 'assistant';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir);
  const mark = (name) => console.log(`[t+${rel().toFixed(2)}] ${name}`);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s, end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  await page.mouse.move(1240, 620);

  await until(st[0] + 0.3);
  await hoverEl(page, page.locator('#asstBtn'), { moveMs: 560 });
  await until(st[0] + 1.25);
  await clickEl(page, page.locator('#asstBtn'), { moveMs: 160, pre: 90 });
  await page.waitForSelector('#asstDlg[open]', { timeout: 6000 });
  await sleep(450);
  await hoverEl(page, page.locator('#asstQ'), { moveMs: 420, dx: -120 });
  await until(st[0] + 2.15);
  await clickEl(page, page.locator('#asstQ'), { moveMs: 160, pre: 60 });
  await page.locator('#asstQ').pressSequentially('How do I restart Odoo after editing the code?', { delay: 24 });
  await until(st[0] + 4.15);
  await hoverEl(page, page.locator('#asstSend'), { moveMs: 420 });
  await until(st[0] + 4.85);
  await clickEl(page, page.locator('#asstSend'), { moveMs: 140, pre: 70 });
  await page.waitForSelector('#asstLog .asrc', { timeout: 8000 });
  await page.waitForFunction(() => !document.querySelector('#asstSend')?.disabled, null, { timeout: 8000 }).catch(() => {});
  mark('answer shown');
  await sleep(500);
  const ans = page.locator('#asstLog .amsg.a').last();
  await until(st[1] + 0.35);
  await hoverEl(page, ans, { moveMs: 500, dx: -160, dy: 30 });
  await until(st[1] + 1.4);
  await hoverEl(page, page.locator('#asstLog .asrc button').first(), { moveMs: 520 });
  await until(st[1] + 2.45);
  await hoverEl(page, page.locator('#asstLog .cite').first(), { moveMs: 520 });
  await until(st[1] + 2.95);
  await clickEl(page, page.locator('#asstLog .cite').first(), { moveMs: 140, pre: 70 });
  await page.waitForSelector('#helpDlg[open]', { timeout: 6000 });
  mark('pdf dialog open');
  await sleep(900);
  await until(st[1] + 4.6);
  await hoverEl(page, page.locator('#helpS'), { moveMs: 520, dx: -60 }).catch(() => {});
  await until(st[1] + 5.4);
  await glide(page, 760, 420, 550);
  await until(st[2] - 0.95);
  await hoverEl(page, page.locator('#helpDlg [data-close]'), { moveMs: 450 });
  await until(st[2] - 0.6);
  await clickEl(page, page.locator('#helpDlg [data-close]'), { moveMs: 140, pre: 60 });
  await sleep(350);
  await clickEl(page, page.locator('#asstDlg [data-close]').first(), { moveMs: 220, pre: 60 });
  await sleep(350);
  await until(st[2] + 0.05);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 520 });
  await until(st[2] + 0.45);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 140, pre: 70 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  const atab = page.locator('button[data-st="assistente"]');
  await page.waitForSelector('button[data-st="assistente"]', { timeout: 8000 });
  await hoverEl(page, atab, { moveMs: 520 });
  await until(st[2] + 1.15);
  await clickEl(page, atab, { moveMs: 160, pre: 80 });
  await page.waitForSelector('#asProv', { timeout: 8000 });
  await sleep(700);
  mark('system assistant');
  await until(st[2] + 2.5);
  await hoverEl(page, page.locator('#asProv'), { moveMs: 520, dx: -20 });
  await until(st[2] + 3.6);
  await hoverEl(page, page.locator('#asKey'), { moveMs: 520, dx: -30 });
  await until(st[2] + 4.7);
  await hoverEl(page, page.locator('#asModel'), { moveMs: 520, dx: -30 });
  await until(st[2] + 5.8);
  await hoverEl(page, page.locator('#sysPane p.note').first(), { moveMs: 520, dx: -120 });
  await until(st[2] + 6.8);
  await hoverEl(page, page.locator('#sysPane .tag.ok').first(), { moveMs: 520 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['console', 'lab', 'notebook', 'restart', 'assistant'];
const FUNCS = { console: recordConsole, lab: recordLab, notebook: recordNotebook, restart: recordRestart, assistant: recordAssistant };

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
