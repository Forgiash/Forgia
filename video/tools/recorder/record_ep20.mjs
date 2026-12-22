// Episode 19 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: ssh (account SSH keys: Import from GitHub, Add key, fingerprints; Shell tab SSH access + Copy) ->
// roles (Collaborators: add luca as Tester, change roles; sign in as marco Developer: dev branch full, staging/prod read-only) ->
// alerts (System > Notifications: enable, recipients, language, events, SMTP, Save and send a test email).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep20');
const VO = path.join(WORK, 'vo_ep20', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep20_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep20_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const keys = JSON.parse(fs.readFileSync(path.join(WORK, 'ep20_keys.json'), 'utf8'));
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

// ------------------------------------------------------------------ helpers

const toastText = async page => (await page.locator('#toasts .toast').last().innerText().catch(() => '')).replace(/\s+/g, ' ').trim();
const curBranch = page => page.evaluate(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() || '');

async function mainScrollTo(page, y, dur = 480) {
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
  await sleep(140);
}

async function typeInto(page, selector, text, { delay = 30, clear = true } = {}) {
  const el = page.locator(selector).first();
  if (clear) await el.fill('');
  await el.pressSequentially(text, { delay });
}

async function waitToast(page, re, timeout = 7000) {
  await page.waitForFunction((src) => [...document.querySelectorAll('#toasts .toast')].some(t => new RegExp(src, 'i').test(t.innerText)), re.source, { timeout }).catch(() => {});
}

// ------------------------------------------------------------------ scenes

async function recordSsh(browser) {
  const scene = 'ssh';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, `#/p/${info.pid}/b/${info.invoicing}`,
    p => p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 }));
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: on demo's account, open Your account and find SSH keys
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 460, dx: 50 });
  await until(st[0] + 0.85);
  await hoverEl(page, page.locator('#who'), { moveMs: 460 });
  await until(st[0] + 1.4);
  await clickEl(page, page.locator('#who'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#pwDlg[open]', { timeout: 5000 });
  await sleep(650);
  mark('account dialog open');
  await until(st[0] + 2.5);
  await hoverEl(page, page.locator('#pwDlg h2'), { moveMs: 460, dx: -40 });
  await until(st[0] + 3.2);
  await hoverEl(page, page.locator('#sshBox h4'), { moveMs: 460, dx: -30 });
  await until(st[0] + 3.8);
  await glide(page, 700, 470, 420);
  await until(st[0] + 4.25);
  await glide(page, 780, 500, 420);
  await until(st[0] + 4.75);
  await hoverEl(page, page.locator('#sshBox [data-ssh="gh"]'), { moveMs: 460 });

  // sentence 2: Import from GitHub, paste a key with a name, Add key
  await until(Math.max(st[1] + 0.1, rel() + 0.1));
  await clickEl(page, page.locator('#sshBox [data-ssh="gh"]'), { moveMs: 110, pre: 60 });
  await waitToast(page, /Imported from GitHub/i);
  await sleep(350);
  mark('import: ' + await toastText(page));
  await until(Math.max(st[1] + 1.55, rel() + 0.2));
  await hoverEl(page, page.locator('#sshKey'), { moveMs: 440, dx: -120, dy: -12 });
  await until(Math.max(st[1] + 1.95, rel() + 0.1));
  await clickEl(page, page.locator('#sshKey'), { moveMs: 100, pre: 50 });
  await page.locator('#sshKey').fill(keys.laptop);
  await sleep(250);
  await until(Math.max(st[1] + 2.6, rel() + 0.1));
  await hoverEl(page, page.locator('#sshName'), { moveMs: 440, dx: -120 });
  await until(Math.max(st[1] + 2.85, rel() + 0.1));
  await clickEl(page, page.locator('#sshName'), { moveMs: 100, pre: 50 });
  await page.locator('#sshName').pressSequentially('Work laptop', { delay: 58 });
  mark('laptop key typed');
  await until(Math.max(st[1] + 4.0, rel() + 0.2));
  await hoverEl(page, page.locator('#sshAdd button.pri'), { moveMs: 460 });
  await until(Math.max(st[1] + 4.5, rel() + 0.1));
  await clickEl(page, page.locator('#sshAdd button.pri'), { moveMs: 110, pre: 60 });
  await waitToast(page, /Key added/i);
  await sleep(350);
  mark('added: ' + await toastText(page));

  // sentence 3: fingerprints, added on, never used, Remove
  await until(Math.max(st[2] - 0.35, rel() + 0.2));
  await scrollEl(page, '#pwDlg', 300, 650);
  await until(Math.max(st[2] + 0.55, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox b').first(), { moveMs: 460, dx: 30 });
  await until(Math.max(st[2] + 1.25, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox b').nth(1), { moveMs: 460, dx: 30 });
  await until(Math.max(st[2] + 1.95, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox small.mono').first(), { moveMs: 480, dx: 70 });
  await until(Math.max(st[2] + 2.65, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox small.mono').nth(1), { moveMs: 480, dx: 70 });
  await until(Math.max(st[2] + 3.35, rel() + 0.1));
  await glide(page, 700, 505, 460);      // added on ... never used (second key)
  await until(Math.max(st[2] + 4.05, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox [data-ssh="del"]').first(), { moveMs: 480 });
  await until(Math.max(st[2] + 4.75, rel() + 0.1));
  await hoverEl(page, page.locator('#sshBox [data-ssh="del"]').nth(1), { moveMs: 480 });
  await until(Math.max(st[2] + 5.45, rel() + 0.1));
  await glide(page, 700, 780, 460);      // server fingerprint

  // sentence 4: Shell tab, SSH access, command to copy, ready commands
  await until(Math.max(st[3] + 0.1, rel() + 0.15));
  await page.keyboard.press('Escape');
  await sleep(420);
  mark('dialog closed');
  await until(Math.max(st[3] + 0.75, rel() + 0.1));
  await hoverEl(page, page.locator('button[data-t="shell"]'), { moveMs: 440 });
  await until(Math.max(st[3] + 1.2, rel() + 0.1));
  await clickEl(page, page.locator('button[data-t="shell"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#shSsh', { timeout: 10000 });
  await sleep(950);
  mark('shell tab open');
  await until(Math.max(st[3] + 2.35, rel() + 0.1));
  await mainScrollTo(page, 9999, 480);
  await until(Math.max(st[3] + 2.95, rel() + 0.1));
  await hoverEl(page, page.locator('#shSsh h4'), { moveMs: 460, dx: 24 });
  await until(Math.max(st[3] + 3.65, rel() + 0.1));
  await hoverEl(page, page.locator('#shSshCmd'), { moveMs: 480, dx: -180 });
  await until(Math.max(st[3] + 4.55, rel() + 0.1));
  await hoverEl(page, page.locator('#shSsh [data-ssh="copy"]'), { moveMs: 460 });
  await until(Math.max(st[3] + 5.05, rel() + 0.1));
  await clickEl(page, page.locator('#shSsh [data-ssh="copy"]'), { moveMs: 110, pre: 60 });
  await waitToast(page, /Command copied/i);
  await sleep(300);
  mark('copied: ' + await toastText(page));
  await until(Math.max(st[3] + 5.9, rel() + 0.2));
  await hoverEl(page, page.locator('#toasts .toast').last(), { moveMs: 440, dx: -70 }).catch(() => {});
  await until(Math.max(st[3] + 6.6, rel() + 0.1));
  await glide(page, 700, 785, 480);
  await until(Math.max(st[3] + 7.3, rel() + 0.1));
  await glide(page, 900, 828, 480);      // ready commands line
  await until(Math.max(st[3] + 8.0, rel() + 0.1));
  await hoverEl(page, page.locator('#shSsh h4'), { moveMs: 460, dx: 30 });
  await until(end + 0.05);
  await glide(page, 1100, 560, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordRoles(browser) {
  const scene = 'roles';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, `#/p/${info.pid}/b/${info.invoicing}`,
    p => p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 }));
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const marcoSel = () => page.locator(`select[data-mrole="${info.users.marco}"]`);

  // sentence 1: Collaborators tab, choose person/role, add to the project
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 420, dx: 50 });
  await until(st[0] + 0.7);
  await hoverEl(page, page.locator('button[data-t="team"]'), { moveMs: 420 });
  await until(st[0] + 1.15);
  await clickEl(page, page.locator('button[data-t="team"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#mAdd', { timeout: 10000 });
  await sleep(550);
  mark('team tab open');
  await until(st[0] + 2.0);
  await hoverEl(page, page.locator('#pane > p.note'), { moveMs: 440, dx: -180, dy: -6 });
  await until(st[0] + 2.8);
  await glide(page, 690, 285, 440);
  await until(st[0] + 3.5);
  await glide(page, 1180, 305, 440);
  await until(st[0] + 4.15);
  await hoverEl(page, page.locator(`select[data-mrole="${info.users.anna}"]`), { moveMs: 440 });
  await until(st[0] + 4.7);
  await hoverEl(page, marcoSel(), { moveMs: 440 });

  // sentence 2: Admin does everything; choose luca's role and add him
  await until(Math.max(st[1] + 0.05, rel() + 0.1));
  await hoverEl(page, page.locator('#mRole'), { moveMs: 420, dx: -10 });
  await until(Math.max(st[1] + 0.45, rel() + 0.05));
  await page.locator('#mRole').selectOption('tester');
  await sleep(260);
  mark('luca role tester');
  await until(Math.max(st[1] + 0.8, rel() + 0.05));
  await hoverEl(page, page.locator('#mAdd button.pri'), { moveMs: 420 });
  await until(Math.max(st[1] + 1.25, rel() + 0.05));
  await clickEl(page, page.locator('#mAdd button.pri'), { moveMs: 100, pre: 50 });
  await waitToast(page, /Collaborator added/i);
  await page.waitForFunction(() => !document.querySelector('#mAdd'), null, { timeout: 6000 }).catch(() => {});
  await sleep(280);
  mark('added luca: ' + await toastText(page));
  await until(Math.max(st[1] + 2.55, rel() + 0.05));
  await hoverEl(page, page.locator(`select[data-mrole="${info.users.luca}"]`), { moveMs: 440 });
  await until(Math.max(st[1] + 2.95, rel() + 0.05));
  await hoverEl(page, marcoSel(), { moveMs: 440 });
  await until(Math.max(st[1] + 3.2, rel() + 0.05));
  await marcoSel().selectOption('tester');
  await sleep(720);
  mark('marco -> tester: ' + await toastText(page));
  await until(Math.max(st[1] + 4.25, rel() + 0.05));
  await marcoSel().selectOption('developer');
  await sleep(720);
  mark('marco -> developer: ' + await toastText(page));

  // sentence 3: Admin / Tester / Developer; production off limits; other projects do not exist
  await until(Math.max(st[2] + 0.1, rel() + 0.05));
  await glide(page, 700, 280, 440);
  await until(Math.max(st[2] + 0.75, rel() + 0.05));
  await glide(page, 1000, 280, 440);
  await until(Math.max(st[2] + 1.4, rel() + 0.05));
  await hoverEl(page, page.locator(`select[data-mrole="${info.users.anna}"]`), { moveMs: 440 });
  await until(Math.max(st[2] + 2.0, rel() + 0.05));
  await hoverEl(page, marcoSel(), { moveMs: 440 });
  await until(Math.max(st[2] + 2.6, rel() + 0.05));
  await hoverEl(page, page.locator(`select[data-mrole="${info.users.luca}"]`), { moveMs: 440 });
  await until(Math.max(st[2] + 3.2, rel() + 0.05));
  await glide(page, 900, 350, 400);
  await until(Math.max(st[2] + 3.65, rel() + 0.05));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.staging}"]`), { moveMs: 420 });
  await until(Math.max(st[2] + 4.2, rel() + 0.05));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.main}"]`), { moveMs: 420 });
  await until(Math.max(st[2] + 4.75, rel() + 0.05));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.report}"]`), { moveMs: 420 });
  await until(Math.max(st[2] + 5.5, rel() + 0.05));
  await glide(page, 1460, 96, 520);      // towards Log out

  // sentence 4: sign out, sign in as marco (Developer), dev branch
  await until(Math.max(st[3] + 0.02, rel() + 0.05));
  await hoverEl(page, page.locator('#logout'), { moveMs: 300 });
  await clickEl(page, page.locator('#logout'), { moveMs: 80, pre: 40 });
  await page.waitForSelector('#loginDlg[open]', { timeout: 6000 });
  await sleep(320);
  mark('login dialog');
  await hoverEl(page, page.locator('#lgName'), { moveMs: 380, dx: -120 });
  await clickEl(page, page.locator('#lgName'), { moveMs: 80, pre: 40 });
  await page.locator('#lgName').pressSequentially('marco', { delay: 62 });
  await hoverEl(page, page.locator('#lgPass'), { moveMs: 380, dx: -120 });
  await clickEl(page, page.locator('#lgPass'), { moveMs: 80, pre: 40 });
  await page.locator('#lgPass').pressSequentially(info.passwords.marco, { delay: 30 });
  await until(Math.max(st[3] + 1.75, rel() + 0.05));
  await hoverEl(page, page.locator('#loginForm button.pri'), { moveMs: 400 });
  await until(Math.max(st[3] + 2.1, rel() + 0.05));
  await clickEl(page, page.locator('#loginForm button.pri'), { moveMs: 90, pre: 50 });
  await page.waitForFunction(() => /marco/.test(document.querySelector('#who')?.textContent || '') && document.querySelectorAll('#side button.bb').length > 0, null, { timeout: 15000 });
  await sleep(450);
  mark('signed in as marco');
  await until(Math.max(rel() + 0.15, 0));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.report}"]`), { moveMs: 420 });
  await clickEl(page, page.locator(`#side button.bb[data-b="${info.report}"]`), { moveMs: 90, pre: 50 });
  await page.waitForFunction(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() === 'feature/report' && document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 8000 }).catch(() => {});
  await sleep(480);
  mark('marco on feature/report (dev)');
  await until(Math.max(st[3] + 6.25, rel() + 0.05));
  await hoverEl(page, page.locator('button[data-t="branch"]'), { moveMs: 440 });
  await until(Math.max(st[3] + 6.75, rel() + 0.05));
  await hoverEl(page, page.locator('[data-a="rebuild"]'), { moveMs: 420 });
  await until(Math.max(st[3] + 7.25, rel() + 0.05));
  await hoverEl(page, page.locator('button[data-t="shell"]'), { moveMs: 420 });
  await until(Math.max(st[3] + 7.6, rel() + 0.05));
  await clickEl(page, page.locator('button[data-t="shell"]'), { moveMs: 90, pre: 50 });
  await page.waitForSelector('#shSsh', { timeout: 8000 });
  await sleep(750);
  mark('marco shell open');

  // sentence 5: staging and production read-only
  await until(Math.max(st[4] + 0.15, rel() + 0.05));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.staging}"]`), { moveMs: 420 });
  await until(Math.max(st[4] + 0.45, rel() + 0.05));
  await clickEl(page, page.locator(`#side button.bb[data-b="${info.staging}"]`), { moveMs: 90, pre: 50 });
  await page.waitForFunction(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() === 'staging', null, { timeout: 8000 }).catch(() => {});
  await sleep(500);
  mark('marco on staging: tabs=' + (await page.locator('button[data-t]').allInnerTexts()).join(','));
  await until(Math.max(rel() + 0.4, st[4] + 1.35));
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 420, dx: 40 });
  await until(Math.max(st[4] + 1.95, rel() + 0.05));
  await hoverEl(page, page.locator('button[data-t="log"]'), { moveMs: 420 });
  await until(Math.max(st[4] + 2.45, rel() + 0.05));
  await glide(page, 1250, 162, 440);     // where Rebuild would be: only Open
  await until(Math.max(st[4] + 3.0, rel() + 0.05));
  await glide(page, 1490, 162, 420);
  await until(Math.max(st[4] + 3.45, rel() + 0.05));
  await hoverEl(page, page.locator(`#side button.bb[data-b="${info.main}"]`), { moveMs: 420 });
  await until(Math.max(st[4] + 3.8, rel() + 0.05));
  await clickEl(page, page.locator(`#side button.bb[data-b="${info.main}"]`), { moveMs: 90, pre: 50 });
  await page.waitForFunction(() => document.querySelector('#side .bi[aria-current="true"] .bn')?.textContent?.trim() === 'main', null, { timeout: 8000 }).catch(() => {});
  await sleep(500);
  mark('marco on main: tabs=' + (await page.locator('button[data-t]').allInnerTexts()).join(','));
  await until(Math.max(rel() + 0.35, st[4] + 4.85));
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 420, dx: 30 });
  await until(Math.max(st[4] + 5.45, rel() + 0.05));
  await hoverEl(page, page.locator('button[data-t="log"]'), { moveMs: 420 });
  await until(Math.max(st[4] + 5.95, rel() + 0.05));
  await glide(page, 1250, 162, 440);
  await until(Math.max(st[4] + 6.45, rel() + 0.05));
  await glide(page, 1480, 162, 420);     // Open only
  await until(end + 0.05);
  await glide(page, 1040, 580, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordAlerts(browser) {
  const scene = 'alerts';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/sys',
    p => p.waitForSelector('button[data-st="notifiche"]', { timeout: 20000 }));
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: System, Notifications: failed builds, backups, off-site copies, Odoo updates
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('#main h1').first(), { moveMs: 440, dx: 40 });
  await until(st[0] + 0.75);
  await hoverEl(page, page.locator('button[data-st="notifiche"]'), { moveMs: 460 });
  await until(st[0] + 1.15);
  await clickEl(page, page.locator('button[data-st="notifiche"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#nfOn', { timeout: 10000 });
  await sleep(700);
  mark('notifications tab open');
  await until(st[0] + 1.95);
  await hoverEl(page, page.locator('#sysPane > p.note'), { moveMs: 460, dx: -220, dy: -8 });
  await until(st[0] + 2.65);
  await glide(page, 560, 434, 480);
  await until(st[0] + 3.3);
  await glide(page, 1010, 434, 480);
  await until(st[0] + 3.95);
  await glide(page, 1330, 434, 440);
  await until(st[0] + 4.55);
  await hoverEl(page, page.locator('#nfOn'), { moveMs: 460, dx: -120, dy: 0 });
  await until(st[0] + 5.15);
  await hoverEl(page, page.locator('#nfTo'), { moveMs: 460, dx: -140, dy: -16 });
  await until(st[0] + 5.75);
  await hoverEl(page, page.locator('#nfLang'), { moveMs: 460, dx: -80 });
  await until(st[0] + 6.35);
  await hoverEl(page, page.locator('h4').filter({ hasText: /When to write/i }).first(), { moveMs: 460, dx: 20 });
  await until(st[0] + 6.95);
  await hoverEl(page, page.locator('#nfBuild'), { moveMs: 460, dx: -70 });
  await until(st[0] + 7.55);
  await glide(page, 140, 835, 440);      // Failed backups checkbox
  await until(st[0] + 8.15);
  await glide(page, 140, 881, 440);      // Failed off-site copies
  await until(st[0] + 8.75);
  await glide(page, 140, 927, 440);      // Failed Odoo updates (just below fold)
  await until(st[0] + 9.35);
  await glide(page, 600, 540, 440);
  await until(st[0] + 9.75);
  await hoverEl(page, page.locator('#nfOn'), { moveMs: 420, dx: -100, dy: 0 });

  // sentence 2: enable, recipients, language, when to write
  await until(Math.max(st[1] + 0.08, rel() + 0.05));
  await clickEl(page, page.locator('#nfOn'), { moveMs: 100, pre: 50 });
  await sleep(350);
  mark('notifications enabled');
  await until(Math.max(st[1] + 0.6, rel() + 0.05));
  await hoverEl(page, page.locator('#nfTo'), { moveMs: 420, dx: -140, dy: -14 });
  await clickEl(page, page.locator('#nfTo'), { moveMs: 90, pre: 40 });
  await page.locator('#nfTo').pressSequentially('ops@acme.example, anna@acme.example', { delay: 24 });
  mark('recipients typed');
  await until(Math.max(st[1] + 2.55, rel() + 0.1));
  await hoverEl(page, page.locator('#nfLang'), { moveMs: 400, dx: -80 });
  await until(Math.max(st[1] + 3.0, rel() + 0.05));
  await hoverEl(page, page.locator('h4').filter({ hasText: /When to write/i }).first(), { moveMs: 400, dx: 20 });
  await until(Math.max(st[1] + 3.4, rel() + 0.05));
  await hoverEl(page, page.locator('#nfBuild'), { moveMs: 420, dx: -80 });
  await page.locator('#nfBuild').selectOption('all');
  await sleep(250);
  mark('failed builds: all branches');
  await until(Math.max(st[1] + 4.5, rel() + 0.05));
  await hoverEl(page, page.locator('#nfLang'), { moveMs: 420, dx: -70 });
  await until(Math.max(st[1] + 5.0, rel() + 0.05));
  await hoverEl(page, page.locator('#nfTo'), { moveMs: 400, dx: -160, dy: -10 });
  await until(Math.max(st[1] + 5.75, rel() + 0.05));
  await mainScrollTo(page, 392, 440);

  // sentence 3: SMTP server and sender, Save and send a test email
  await until(Math.max(st[2] - 0.35, rel() + 0.1));
  await hoverEl(page, page.locator('#nfHost'), { moveMs: 380, dx: -140, dy: -14 });
  await clickEl(page, page.locator('#nfHost'), { moveMs: 80, pre: 40 });
  await page.locator('#nfHost').pressSequentially('smtp.acme.example', { delay: 8 });
  mark('smtp host typed');
  await until(Math.max(st[2] + 0.55, rel() + 0.05));
  await hoverEl(page, page.locator('#nfSec'), { moveMs: 380, dx: -20 });
  await until(Math.max(st[2] + 0.95, rel() + 0.05));
  await hoverEl(page, page.locator('#nfUser'), { moveMs: 380, dx: -140, dy: -14 });
  await clickEl(page, page.locator('#nfUser'), { moveMs: 80, pre: 40 });
  await page.locator('#nfUser').pressSequentially('forgia@acme.example', { delay: 6 });
  mark('smtp user typed');
  await until(Math.max(st[2] + 2.25, rel() + 0.05));
  await mainScrollTo(page, 632, 380);
  await until(Math.max(st[2] + 2.95, rel() + 0.05));
  await hoverEl(page, page.locator('#nfPw'), { moveMs: 380, dx: -140, dy: -14 });
  await clickEl(page, page.locator('#nfPw'), { moveMs: 80, pre: 40 });
  await page.locator('#nfPw').fill('demo-smtp-pass');
  await sleep(200);
  await hoverEl(page, page.locator('#nfFrom'), { moveMs: 360, dx: -140, dy: -14 });
  await clickEl(page, page.locator('#nfFrom'), { moveMs: 80, pre: 40 });
  await page.locator('#nfFrom').fill('Forgia <forgia@acme.example>');
  mark('sender filled');
  await until(Math.max(st[2] + 4.05, rel() + 0.05));
  await hoverEl(page, page.locator('[data-a="nftest"]'), { moveMs: 420 });
  await until(Math.max(st[2] + 4.5, rel() + 0.05));
  await clickEl(page, page.locator('[data-a="nftest"]'), { moveMs: 90, pre: 50 });
  await waitToast(page, /test email sent/i);
  await sleep(250);
  mark('test: ' + await toastText(page));

  // sentence 4: test email sent; same alert once every 6 hours, failed builds always
  await until(Math.max(st[3] + 0.1, rel() + 0.05));
  await hoverEl(page, page.locator('#toasts .toast').last(), { moveMs: 420, dx: -70 }).catch(() => {});
  await until(Math.max(st[3] + 0.65, rel() + 0.05));
  await mainScrollTo(page, 0, 620);
  await until(Math.max(st[3] + 1.45, rel() + 0.05));
  await hoverEl(page, page.locator('#sysPane > p.note'), { moveMs: 440, dx: -240, dy: -6 });
  await until(Math.max(st[3] + 2.15, rel() + 0.05));
  await glide(page, 520, 458, 460);      // ...at most once every 6 hours; failed builds always arrive
  await until(Math.max(st[3] + 2.85, rel() + 0.05));
  await glide(page, 1000, 458, 460);
  await until(Math.max(st[3] + 3.5, rel() + 0.05));
  await glide(page, 1330, 458, 420);
  await until(Math.max(st[3] + 4.1, rel() + 0.05));
  await hoverEl(page, page.locator('#nfOn'), { moveMs: 420, dx: -120, dy: 0 });
  await until(Math.max(st[3] + 4.65, rel() + 0.05));
  await hoverEl(page, page.locator('#nfTo'), { moveMs: 420, dx: -150, dy: -14 });
  await until(Math.max(st[3] + 5.2, rel() + 0.05));
  await hoverEl(page, page.locator('#nfBuild'), { moveMs: 420, dx: -70 });

  // sentence 5: final look at the settings
  await until(Math.max(st[4] + 0.1, rel() + 0.05));
  await glide(page, 150, 835, 440);
  await until(Math.max(st[4] + 0.6, rel() + 0.05));
  await glide(page, 150, 881, 420);
  await until(Math.max(st[4] + 1.05, rel() + 0.05));
  await glide(page, 150, 927, 420);
  await until(Math.max(st[4] + 1.45, rel() + 0.05));
  await mainScrollTo(page, 632, 580);
  await until(Math.max(st[4] + 2.3, rel() + 0.05));
  await hoverEl(page, page.locator('h4').filter({ hasText: /SMTP server/i }).first(), { moveMs: 420, dx: 30 });
  await until(Math.max(st[4] + 2.75, rel() + 0.05));
  await hoverEl(page, page.locator('#nfHost'), { moveMs: 400, dx: -150, dy: -12 });
  await until(Math.max(st[4] + 3.2, rel() + 0.05));
  await glide(page, 420, 500, 440);      // Port / Security
  await until(Math.max(st[4] + 3.7, rel() + 0.05));
  await hoverEl(page, page.locator('#nfUser'), { moveMs: 400, dx: -150, dy: -12 });
  await until(Math.max(st[4] + 4.15, rel() + 0.05));
  await hoverEl(page, page.locator('#nfPw'), { moveMs: 400, dx: -150, dy: -12 });
  await until(Math.max(st[4] + 4.6, rel() + 0.05));
  await hoverEl(page, page.locator('#nfFrom'), { moveMs: 400, dx: -150, dy: -12 });
  await until(Math.max(st[4] + 5.05, rel() + 0.05));
  await hoverEl(page, page.locator('[data-a="nfsave"]'), { moveMs: 400 });
  await until(Math.max(st[4] + 5.5, rel() + 0.05));
  await hoverEl(page, page.locator('[data-a="nftest"]'), { moveMs: 400 });
  await until(end + 0.05);
  await glide(page, 980, 520, 420);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['ssh', 'roles', 'alerts'];
const FUNCS = { ssh: recordSsh, roles: recordRoles, alerts: recordAlerts };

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
