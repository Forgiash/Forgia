// Episode 17 — real console recording (Playwright Chrome, 1600x900, English UI, light theme)
// Scenes: project (New project from the GitHub repository: name, Odoo 19.0 Community, repo, token ->
// production built) -> branch (new staging branch, System > Import from Odoo.sh) -> import (dialog
// with the Odoo.sh zip, target staging, Continue, confirm, upload progress, build log with the
// import steps, neutralization, zip deleted) -> check (Build tab, build log, System import tab and
// Activity, target production selected for the real switch).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep17');
const VO = path.join(WORK, 'vo_ep17', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep17_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep17_demo.json');

const timings = JSON.parse(fs.readFileSync(VO, 'utf8'));
const sessionToken = fs.readFileSync(TOKEN_FILE, 'utf8').trim();
const info = JSON.parse(fs.readFileSync(INFO_FILE, 'utf8'));
const PRIMARY_URL = 'http://127.0.0.1:8000/';
const GAP = 0.28;
const LEAD = 0.35;
const TAIL = 0.8;
const GITHUB_TOKEN = 'ghp_demo1234567890';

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

// ------------------------------------------------------------------ scenes

async function recordProject(browser) {
  const scene = 'project';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/', async p => {
    await p.waitForSelector('[data-a="new"]', { timeout: 15000 });
  });
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: New project dialog, name
  await until(st[0] + 0.15);
  await hoverEl(page, page.locator('[data-a="new"]'), { moveMs: 460, dy: 30 });
  await until(st[0] + 1.15);
  await clickEl(page, page.locator('[data-a="new"]'), { moveMs: 120, pre: 70 });
  await page.waitForSelector('#newDlg[open]', { timeout: 5000 });
  await sleep(380);
  await until(st[0] + 1.95);
  await hoverEl(page, page.locator('#newDlg h2'), { moveMs: 420, dx: -70 });
  await until(st[0] + 2.75);
  await hoverEl(page, page.locator('#nName'), { moveMs: 420, dx: -150 });
  await until(st[0] + 3.3);
  await clickEl(page, page.locator('#nName'), { moveMs: 100, pre: 50 });
  await page.locator('#nName').pressSequentially('acme-erp', { delay: 85 });
  mark('name typed');
  await until(st[0] + 5.05);
  await hoverEl(page, page.locator('#nRepo'), { moveMs: 460, dx: -140 });
  await until(st[0] + 6.45);
  await glide(page, 420, 310, 480);
  await until(st[0] + 7.5);
  await hoverEl(page, page.locator('#nVer label').filter({ hasText: '19.0' }), { moveMs: 420 });

  // sentence 2: version, edition, production branch, repository
  await until(st[1] + 0.2);
  await hoverEl(page, page.locator('#nVer label').filter({ hasText: '19.0' }), { moveMs: 380 });
  await until(st[1] + 0.75);
  await clickEl(page, page.locator('#nVer label').filter({ hasText: '19.0' }), { moveMs: 110, pre: 50 });
  await until(st[1] + 1.4);
  await hoverEl(page, page.locator('#nEd'), { moveMs: 420, dx: -130 });
  await until(st[1] + 1.85);
  await page.locator('#nEd').selectOption('enterprise');
  await sleep(220);
  await page.locator('#nEd').selectOption('community');
  await sleep(220);
  mark('edition back to community');
  await until(st[1] + 2.75);
  await hoverEl(page, page.locator('#nBr'), { moveMs: 420, dx: -150 });
  await until(st[1] + 3.65);
  await hoverEl(page, page.locator('#nRepo'), { moveMs: 420, dx: -130 });
  await until(st[1] + 4.05);
  await clickEl(page, page.locator('#nRepo'), { moveMs: 100, pre: 50 });
  await page.locator('#nRepo').pressSequentially('acme/odoo-addons', { delay: 48 });
  mark('repo typed');

  // sentence 3: token, create, production built
  await until(st[2] + 0.1);
  await hoverEl(page, page.locator('#nTok'), { moveMs: 440, dx: -150 });
  await until(st[2] + 0.7);
  await clickEl(page, page.locator('#nTok'), { moveMs: 100, pre: 50 });
  await page.locator('#nTok').pressSequentially(GITHUB_TOKEN, { delay: 28 });
  mark('token typed');
  await until(st[2] + 2.0);
  await hoverEl(page, page.locator('#newForm .chk'), { moveMs: 420, dx: -40 });
  await until(st[2] + 2.75);
  await hoverEl(page, page.locator('#newForm button.pri'), { moveMs: 440 });
  await until(st[2] + 3.35);
  await clickEl(page, page.locator('#newForm button.pri'), { moveMs: 110, pre: 70 });
  mark('create clicked');
  await page.waitForFunction(() => location.hash.startsWith('#/p/'), null, { timeout: 15000 });
  await page.waitForSelector('#logT', { timeout: 10000 });
  await sleep(350);
  await until(st[2] + 4.55);
  await hoverEl(page, page.locator('#logT'), { moveMs: 480, dx: -140, dy: 40 });
  await until(st[2] + 5.6);
  await hoverEl(page, page.locator('#logT'), { moveMs: 380, dx: -100, dy: 120 });
  await page.waitForFunction(() => /Build finished/i.test(document.querySelector('#logT')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  mark('main build done');
  await page.waitForSelector('#logT', { timeout: 5000 }).catch(() => {});
  await sleep(450);
  await until(Math.max(st[2] + 6.55, rel() + 0.1));
  await hoverEl(page, page.locator('#logT'), { moveMs: 380, dx: -60, dy: 150 }).catch(() => {});
  await until(end + 0.1);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordBranch(browser) {
  const scene = 'branch';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/p/1/b/1', async p => {
    await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  });
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: new staging branch
  await until(st[0] + 0.15);
  const addbr = page.locator('button.addbr[data-stage="staging"]');
  await hoverEl(page, addbr, { moveMs: 460, dx: -40 });
  await until(st[0] + 0.95);
  await clickEl(page, addbr, { moveMs: 100, pre: 60 });
  await page.waitForSelector('#brDlg[open]', { timeout: 5000 });
  await sleep(300);
  await until(st[0] + 1.75);
  await hoverEl(page, page.locator('#brDlg h2'), { moveMs: 420, dx: -50 });
  await until(st[0] + 2.35);
  await hoverEl(page, page.locator('#bName'), { moveMs: 420, dx: -110 });
  await until(st[0] + 2.65);
  await clickEl(page, page.locator('#bName'), { moveMs: 100, pre: 50 });
  await page.locator('#bName').pressSequentially('staging/invoicing', { delay: 50 });
  mark('branch name typed');
  await until(st[0] + 4.2);
  await hoverEl(page, page.locator('#bStage'), { moveMs: 420, dx: -80 });
  await until(st[0] + 5.15);
  await hoverEl(page, page.locator('#brForm button.pri'), { moveMs: 420 });
  await until(st[0] + 5.6);
  await clickEl(page, page.locator('#brForm button.pri'), { moveMs: 110, pre: 60 });
  await page.waitForFunction(() => !document.querySelector('#brDlg')?.open, null, { timeout: 6000 }).catch(() => {});
  mark('staging create clicked');
  await sleep(500);
  await until(st[0] + 6.45);
  await hoverEl(page, page.locator('#logT'), { moveMs: 440, dx: -100, dy: 60 }).catch(() => {});

  // sentence 2: System > Import from Odoo.sh
  await until(st[1] + 0.05);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 440 });
  await until(st[1] + 0.72);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  await sleep(350);
  await until(st[1] + 1.3);
  await hoverEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 440 });
  await until(st[1] + 1.85);
  await clickEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 120, pre: 60 });
  await page.waitForSelector('#siP', { timeout: 8000 });
  await page.waitForTimeout(900);
  mark('import tab open');
  await until(st[1] + 2.85);
  await hoverEl(page, page.locator('#siP'), { moveMs: 420, dx: -60 });
  await until(st[1] + 3.35);
  await hoverEl(page, page.locator('#siB'), { moveMs: 380, dx: -60 });
  await until(end + 0.05);
  await glide(page, 700, 700, 480);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordImport(browser) {
  const scene = 'import';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/p/1/b/1', async p => {
    await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  });
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // reach System > Import from Odoo.sh, choose the staging branch
  await until(st[0] + 0.1);
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 440 });
  await until(st[0] + 0.72);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  await sleep(350);
  await until(st[0] + 1.25);
  await hoverEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 440 });
  await until(st[0] + 1.78);
  await clickEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 120, pre: 60 });
  await page.waitForSelector('#siP', { timeout: 8000 });
  await page.waitForTimeout(900);
  mark('import tab open');
  // sentence 1 (Odoo.sh Backups/Download note) + target branch
  await until(st[0] + 2.6);
  await hoverEl(page, page.locator('#sysPane .set p.note').first(), { moveMs: 460, dx: -110 });
  await until(st[0] + 4.0);
  await hoverEl(page, page.locator('#siP'), { moveMs: 420, dx: -60 });
  await until(st[0] + 4.55);
  await hoverEl(page, page.locator('#siB'), { moveMs: 420, dx: -60 });
  await until(st[0] + 4.85);
  await page.locator('#siB').selectOption({ label: 'staging/invoicing (staging)' });
  await sleep(250);
  mark('target staging chosen');
  await until(st[0] + 5.65);
  await hoverEl(page, page.locator('[data-a="impopen"]'), { moveMs: 440 });
  await until(st[0] + 6.2);
  await clickEl(page, page.locator('[data-a="impopen"]'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#impDlg[open]', { timeout: 5000 });
  await sleep(380);
  await until(st[0] + 7.05);
  await hoverEl(page, page.locator('#impDlg .note').first(), { moveMs: 460, dx: -80 });
  await until(st[0] + 8.1);
  await glide(page, 560, 310, 440);

  // sentence 2: select the file, target branch
  await until(st[1] + 0.2);
  await hoverEl(page, page.locator('#impFile'), { moveMs: 420, dx: -120 });
  await until(st[1] + 0.7);
  await page.locator('#impFile').setInputFiles(info.zip);
  mark('zip selected');
  await sleep(280);
  await until(st[1] + 2.05);
  await hoverEl(page, page.locator('#impP'), { moveMs: 420, dx: -80 });
  await until(st[1] + 2.95);
  await hoverEl(page, page.locator('#impBr'), { moveMs: 420, dx: -80 });
  await until(st[1] + 3.35);
  await page.locator('#impBr').selectOption({ label: 'staging/invoicing (staging)' });
  await sleep(250);
  mark('dialog branch selected');
  await until(st[1] + 4.35);
  await hoverEl(page, page.locator('#impDel'), { moveMs: 420, dx: -8 });
  await until(st[1] + 5.3);
  await hoverEl(page, page.locator('#impGo'), { moveMs: 420 });

  // sentence 3: Continue, summary, confirm
  await until(st[2] + 0.05);
  await hoverEl(page, page.locator('#impDel'), { moveMs: 380, dx: -8 });
  await until(st[2] + 0.55);
  await clickEl(page, page.locator('#impGo'), { moveMs: 130, pre: 60 });
  await page.waitForSelector('#askDlg[open]', { timeout: 8000 });
  await sleep(380);
  mark('confirm dialog');
  await until(st[2] + 1.5);
  await hoverEl(page, page.locator('#askT'), { moveMs: 440, dx: -100 });
  await until(st[2] + 2.3);
  await hoverEl(page, page.locator('#askP'), { moveMs: 460, dx: -140, dy: 16 });
  await until(st[2] + 3.4);
  await hoverEl(page, page.locator('#askP'), { moveMs: 420, dx: -100, dy: 44 });
  await until(st[2] + 4.35);
  await hoverEl(page, page.locator('#askOk'), { moveMs: 440 });
  await until(st[2] + 4.95);
  await clickEl(page, page.locator('#askOk'), { moveMs: 110, pre: 60 });
  mark('upload started');
  await page.waitForSelector('#impProg:not([hidden])', { timeout: 5000 });

  // sentence 4: upload progress, then build log starts
  await until(st[3] + 0.15);
  await hoverEl(page, page.locator('#impBar'), { moveMs: 440, dx: -60 });
  await until(st[3] + 0.95);
  await hoverEl(page, page.locator('#impTxt'), { moveMs: 420, dx: -90 });
  mark('upload text: ' + (await page.locator('#impTxt').innerText().catch(() => '')).replace(/\s+/g, ' '));
  // wait for the dialog to close and the build log to open
  await page.waitForSelector('#logT', { timeout: 15000 });
  await sleep(450);
  mark('build log open');
  await page.waitForFunction(() => /Build finished/i.test(document.querySelector('#logT')?.innerText || ''), null, { timeout: 25000 }).catch(() => {});
  mark('import build finished');
  await until(st[3] + 0.0);  // no-op if already later

  // sentence 5: the log lines, scrolling through the restore, attachments, neutralization, start
  await until(Math.max(st[4] + 0.15, rel() + 0.05));
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -140, dy: 20 });
  await until(st[4] + 1.05);
  await scrollEl(page, '#logT', 'top', 900);
  await until(st[4] + 1.7);
  await glide(page, 620, 420, 520);   // Import from Odoo.sh / contents / free space / loading
  await until(st[4] + 2.9);
  await glide(page, 600, 500, 560);   // database 10%..100%, database loaded
  await until(st[4] + 4.2);
  await scrollEl(page, '#logT', 520, 700); // copying attachments ...
  await until(st[4] + 5.0);
  await glide(page, 640, 520, 480);   // Import completed / neutralization
  await until(st[4] + 6.2);
  await scrollEl(page, '#logT', 'bottom', 800);
  await until(st[4] + 7.0);
  await glide(page, 700, 560, 500);   // started / outgoing emails / file deleted / build finished
  await until(end + 0.05);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordCheck(browser) {
  const scene = 'check';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const { ctx, page, lead, rel, until, t0 } = await openAt(browser, dir, '#/p/1/b/2', async p => {
    await p.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 20000 });
  });
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  // sentence 1: Build tab, succeeded import; Build log with neutralization and mail catcher
  await until(st[0] + 0.15);
  const firstBuild = page.locator('#pane ul.hist li').first();
  await hoverEl(page, firstBuild, { moveMs: 460, dx: 120 });
  await until(st[0] + 1.5);
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /staging\/invoicing/ }).first(), { moveMs: 420, dx: -20 });
  await until(st[0] + 2.4);
  await hoverEl(page, firstBuild, { moveMs: 420, dx: 60 });
  await until(st[0] + 3.3);
  const logTab = page.locator('button[data-t="log"]');
  await hoverEl(page, logTab, { moveMs: 440 });
  await until(st[0] + 3.85);
  await clickEl(page, logTab, { moveMs: 110, pre: 60 });
  await page.waitForSelector('#logT', { timeout: 8000 });
  await sleep(700);
  mark('build log open');
  await until(st[0] + 4.8);
  await hoverEl(page, page.locator('#logT'), { moveMs: 460, dx: -140, dy: 40 });
  await until(st[0] + 5.8);
  await hoverEl(page, page.locator('#logT'), { moveMs: 400, dx: -100, dy: 115 });
  await until(st[0] + 6.9);
  await scrollEl(page, '#logT', 'top', 800);
  await until(st[0] + 7.6);
  await glide(page, 620, 430, 500);
  await until(st[0] + 8.3);
  await scrollEl(page, '#logT', 'bottom', 700);
  await until(st[0] + 9.05);

  // sentence 2: the zip is gone, target production for the real switch
  await hoverEl(page, page.locator('#sysBtn'), { moveMs: 420 });
  await until(st[1] + 0.1);
  await clickEl(page, page.locator('#sysBtn'), { moveMs: 110, pre: 60 });
  await page.waitForSelector('#sysPane', { timeout: 8000 });
  await sleep(350);
  await until(st[1] + 0.6);
  await hoverEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 420 });
  await until(st[1] + 1.1);
  await clickEl(page, page.locator('button[data-st="odoosh"]'), { moveMs: 120, pre: 60 });
  await page.waitForSelector('#siP', { timeout: 8000 });
  await page.waitForTimeout(900);
  mark('import tab after');
  await until(st[1] + 2.1);
  await hoverEl(page, page.locator('#siB'), { moveMs: 440, dx: -60 });
  await until(st[1] + 2.6);
  await page.locator('#siB').selectOption({ label: 'main (production)' });
  await sleep(300);
  mark('main chosen');
  await until(st[1] + 3.5);
  await hoverEl(page, page.locator('#siP'), { moveMs: 420, dx: -60 });
  await until(st[1] + 4.2);
  await hoverEl(page, page.locator('[data-a="impopen"]'), { moveMs: 440 });
  await until(st[1] + 5.1);
  await hoverEl(page, page.locator('#siB'), { moveMs: 440, dx: -60 });
  await until(end + 0.05);
  await glide(page, 760, 680, 480);
  await sleep(120);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['project', 'branch', 'import', 'check'];
const FUNCS = { project: recordProject, branch: recordBranch, import: recordImport, check: recordCheck };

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
