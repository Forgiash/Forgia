// Episode 13 — real console and HTTPS check recording (Playwright Chrome, 1600x900, English UI)
// Scenes: domains (Branch tab > Custom domains: add three domains, save, Check DNS with ok / other / missing)
// -> fix (remove the wrong ones, save, Check DNS green, Let's Encrypt note) -> certificate (System >
// Certificate with Let's Encrypt) -> verify (terminal: curl HTTP 301 to HTTPS, HTTPS 200, openssl issuer).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep13');
const VO = path.join(WORK, 'vo_ep13', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep13_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep13_demo.json');
const TERMINAL_HTML = path.resolve(__dirname, '..', 'ep13_terminal.html');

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

async function hoverLoc(page, locator, { fx = 0.4, fy = 0.5, moveMs = 480, dx = 0, dy = 0 } = {}) {
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const box = await locator.first().boundingBox().catch(() => null);
  if (!box) return;
  const x = Math.round(box.x + box.width * fx);
  const y = Math.round(box.y + box.height * fy);
  await glide(page, x + dx, y + dy, moveMs);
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

async function openConsole(browser, dir, mode) {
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
  if (mode === 'cert') {
    await page.goto(PRIMARY_URL + '#/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForSelector('#sysBtn:not([hidden])', { timeout: 20000 });
    await page.waitForTimeout(500);
    await page.locator('#sysBtn').click();
    await page.waitForSelector('button[data-st="cert"]', { timeout: 10000 });
    await page.locator('button[data-st="cert"]').click();
    await page.waitForFunction(() => /nothing to install|Let's Encrypt/i.test(document.querySelector('#sysPane')?.innerText || ''), null, { timeout: 10000 });
  } else {
    await page.goto(PRIMARY_URL + `#/p/${info.pid}/b/${info.main}`, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
    await page.waitForTimeout(900);
    await page.locator('button[data-t]').filter({ hasText: /^Branch$/ }).first().click();
    await page.waitForSelector('#domSet', { timeout: 10000 });
    await sleep(500);
    await page.locator('#domSet').scrollIntoViewIfNeeded();
    await page.locator('#dmChk .row2').first().waitFor({ state: 'visible', timeout: 5000 }).catch(() => {});
  }
  await page.mouse.move(1050, 640);
  await sleep(850);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

async function openTerminal(browser, dir) {
  const ctx = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    recordVideo: { dir, size: { width: 1600, height: 900 } },
    locale: 'en-US', colorScheme: 'dark',
  });
  await ctx.addInitScript(CURSOR_JS);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[term] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[term pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(PRIMARY_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.setContent(HTML, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#cur');
  await page.mouse.move(780, 640);
  await sleep(750);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

async function printLines(page, items, gap = 120) {
  for (const [text, cls] of items) {
    await page.evaluate(([t, c]) => T.print(t, c || ''), [text, cls || '']);
    await sleep(gap);
  }
}

// ------------------------------------------------------------------ scenes

async function recordDomains(browser) {
  const scene = 'domains';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir, 'branch');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const domSet = page.locator('#domSet');
  const ta = page.locator('#dmList');
  const saveBtn = domSet.locator('button.pri');
  const chkBtn = domSet.locator('[data-a="dmchk"]');

  await until(st[0] + 0.45);
  await hoverLoc(page, domSet.locator('h4'), { fx: 0.15, moveMs: 520 });
  await until(st[0] + 1.8);
  await hoverLoc(page, ta, { fx: 0.4, moveMs: 500 });
  await until(st[0] + 3.6);
  await clickEl(page, ta, { moveMs: 260, pre: 70 });
  await ta.pressSequentially('www.acme-erp.test', { delay: 26 });
  await page.keyboard.press('Enter');
  await ta.pressSequentially('shop.acme-erp.test', { delay: 26 });
  await page.keyboard.press('Enter');
  await ta.pressSequentially('erp.acme-erp.test', { delay: 26 });
  mark('typed domains');
  await until(st[0] + 6.2);
  await hoverLoc(page, domSet.locator('#dmChk p').first(), { fx: 0.4, moveMs: 520 });
  await until(st[0] + 7.8);
  await hoverLoc(page, domSet.locator('p.note').filter({ hasText: /Saving restarts/i }).first(), { fx: 0.4, moveMs: 460 });

  // sentence 2: CNAME / A record instructions
  await until(st[1] + 0.6);
  await hoverLoc(page, domSet.locator('#dmChk p').first(), { fx: 0.55, moveMs: 500 });
  await until(st[1] + 2.2);
  await hoverLoc(page, domSet.locator('#dmChk code').nth(0), { fx: 0.5, moveMs: 500 });
  await until(st[1] + 4.2);
  await hoverLoc(page, domSet.locator('#dmChk code').nth(1), { fx: 0.5, moveMs: 500 });
  await until(st[1] + 5.8);
  await hoverLoc(page, ta, { fx: 0.35, moveMs: 460 });

  // sentence 3: Save domains -> toast -> Check DNS -> three results
  await until(st[2] + 0.2);
  await hoverLoc(page, saveBtn, { fx: 0.5, moveMs: 480 });
  await until(st[2] + 0.75);
  await clickEl(page, saveBtn, { moveMs: 140, pre: 70 });
  mark('save domains');
  await sleep(900);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 450, dx: -50 }).catch(() => {});
  await until(st[2] + 2.3);
  await hoverLoc(page, chkBtn, { fx: 0.5, moveMs: 460 });
  await until(st[2] + 2.85);
  await clickEl(page, chkBtn, { moveMs: 140, pre: 70 });
  await page.waitForSelector('#dmChk .row2', { timeout: 6000 });
  mark('check dns');
  await until(st[2] + 3.7);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(0), { fx: 0.5, moveMs: 500 });
  await until(st[2] + 4.9);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(1), { fx: 0.5, moveMs: 500 });
  await until(st[2] + 6.1);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(2), { fx: 0.5, moveMs: 500 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordFix(browser) {
  const scene = 'fix';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir, 'branch');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const domSet = page.locator('#domSet');
  const ta = page.locator('#dmList');
  const saveBtn = domSet.locator('button.pri');
  const chkBtn = domSet.locator('[data-a="dmchk"]');

  // sentence 1: fix the DNS records: other server (wrong A/CNAME), missing (wait)
  await until(st[0] + 0.5);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(1), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 2.2);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(1), { fx: 0.78, moveMs: 460 });
  await until(st[0] + 3.8);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(2), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 5.6);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(2), { fx: 0.78, moveMs: 460 });
  await until(st[0] + 7.4);
  await hoverLoc(page, ta, { fx: 0.35, moveMs: 480 });

  // sentence 2: keep only www, Save, Check DNS, green + Let's Encrypt note
  await until(st[1] + 0.1);
  await clickEl(page, ta, { moveMs: 300, pre: 70 });
  await page.keyboard.press('Control+A');
  await ta.pressSequentially('www.acme-erp.test', { delay: 26 });
  await until(st[1] + 1.25);
  await hoverLoc(page, saveBtn, { fx: 0.5, moveMs: 450 });
  await until(st[1] + 1.75);
  await clickEl(page, saveBtn, { moveMs: 140, pre: 70 });
  mark('save domains');
  await sleep(900);
  const toast = page.locator('#toasts > div').first();
  await hoverEl(page, toast, { moveMs: 440, dx: -50 }).catch(() => {});
  await until(st[1] + 3.2);
  await hoverLoc(page, chkBtn, { fx: 0.5, moveMs: 450 });
  await until(st[1] + 3.7);
  await clickEl(page, chkBtn, { moveMs: 140, pre: 70 });
  await page.waitForSelector('#dmChk .row2', { timeout: 6000 });
  mark('check dns fixed');
  await until(st[1] + 4.5);
  await hoverLoc(page, page.locator('#dmChk .row2').nth(0), { fx: 0.5, moveMs: 500 });
  await until(st[1] + 5.6);
  await hoverLoc(page, domSet.locator('#dmChk p').filter({ hasText: /Let's Encrypt/i }).first(), { fx: 0.45, moveMs: 500 });
  await until(st[1] + 6.9);
  await hoverLoc(page, domSet.locator('#dmChk p').filter({ hasText: /Let's Encrypt/i }).first(), { fx: 0.65, moveMs: 440 });

  // sentence 3: Let's Encrypt always calls port 80
  await until(st[2] + 0.45);
  await hoverLoc(page, domSet.locator('#dmChk p').filter({ hasText: /Let's Encrypt/i }).first(), { fx: 0.5, moveMs: 500 });
  await until(st[2] + 2.0);
  await hoverLoc(page, domSet.locator('#dmChk p').filter({ hasText: /Let's Encrypt/i }).first(), { fx: 0.72, moveMs: 440 });
  await until(st[2] + 3.6);
  await hoverLoc(page, chkBtn, { fx: 0.5, moveMs: 480 });
  await until(st[2] + 4.9);
  await hoverLoc(page, saveBtn, { fx: 0.5, moveMs: 480 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordCertificate(browser) {
  const scene = 'certificate';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openConsole(browser, dir, 'cert');
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const pane = page.locator('#sysPane');
  await until(st[0] + 0.45);
  await hoverLoc(page, page.locator('button[data-st="cert"]'), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 1.8);
  await hoverLoc(page, pane.locator('p.note').first(), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 3.6);
  await hoverLoc(page, pane.locator('p.note').first(), { fx: 0.72, moveMs: 460 });
  await until(st[0] + 5.3);
  await glide(page, 900, 470, 520);
  await until(st[0] + 6.8);
  await hoverLoc(page, page.locator('button[data-st="cert"]'), { fx: 0.5, moveMs: 520 });
  await until(st[0] + 8.0);
  await hoverLoc(page, pane.locator('p.note').first(), { fx: 0.4, moveMs: 460 });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordVerify(browser) {
  const scene = 'verify';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: curl -I http -> 301 to https
  await until(st[0] + 0.25);
  await page.evaluate(async () => { await T.type('curl -I http://www.acme-erp.test', 18); });
  await until(st[0] + 1.55);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['HTTP/1.1 301 Moved Permanently', 'ok'],
    ['Location: https://www.acme-erp.test/', ''],
    ['Server: Traefik', 'dim'],
  ], 160);
  mark('http 301');
  await until(st[0] + 4.4);
  await glide(page, 690, 205, 520);
  await until(st[0] + 6.2);
  await glide(page, 790, 238, 460);

  // sentence 2: https 200 + openssl issuer Let's Encrypt
  await until(st[1] + 0.05);
  await page.evaluate(async () => { await T.type('curl -I https://www.acme-erp.test', 18); });
  await until(st[1] + 1.1);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['HTTP/2 200', 'ok'],
    ['content-type: text/html; charset=utf-8', ''],
    ['server: odoo', 'dim'],
  ], 140);
  mark('https 200');
  await until(st[1] + 2.5);
  await glide(page, 700, 430, 480);
  await until(st[1] + 3.3);
  await page.evaluate(async () => { await T.type("openssl s_client -connect www.acme-erp.test:443 -servername www.acme-erp.test </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates", 5); });
  await until(st[1] + 4.75);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['subject=CN = www.acme-erp.test', ''],
    ["issuer=C = US, O = Let's Encrypt, CN = R12", 'ok'],
    ['notBefore=Dec 22 13:20:00 2026 GMT', ''],
    ['notAfter=Mar 22 13:20:00 2027 GMT', ''],
  ], 150);
  mark('openssl');

  // sentence 3: renewal and warning checks
  await until(st[2] + 0.45);
  await glide(page, 720, 560, 500);
  await until(st[2] + 1.7);
  await glide(page, 720, 610, 450);
  await until(st[2] + 3.2);
  await glide(page, 780, 390, 480);
  await until(st[2] + 4.5);
  await glide(page, 800, 240, 460);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['domains', 'fix', 'certificate', 'verify'];
const FUNCS = { domains: recordDomains, fix: recordFix, certificate: recordCertificate, verify: recordVerify };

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
