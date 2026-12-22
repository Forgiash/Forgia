// Episode 14 — Forgia on a NAS / Docker Compose (Playwright Chrome, 1600x900, English)
// Scenes: terminal (requirements checks, install-nas.sh output, .env / compose ps / volumes / data folder,
// main compose file and local override) and the real console in NAS configuration (System > Status,
// project page with the sslip.io:8080 address and Rebuild).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VIDEO_ROOT = path.resolve(__dirname, '..', '..');
const WORK = path.join(VIDEO_ROOT, '_work');
const REC = path.join(WORK, 'rec_ep14');
const VO = path.join(WORK, 'vo_14', 'timings.json');
const TOKEN_FILE = path.join(WORK, 'ep14_session_token.txt');
const INFO_FILE = path.join(WORK, 'ep14_demo.json');
const TERMINAL_HTML = path.resolve(__dirname, '..', 'ep14_terminal.html');

const timings = JSON.parse(fs.readFileSync(path.join(WORK, 'vo_ep14', 'timings.json'), 'utf8'));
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
  await page.mouse.down(); await sleep(90); await page.mouse.up();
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
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) console.log('[term] error:', m.text().slice(0, 160)); });
  page.on('pageerror', e => console.log('[term pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now();
  await page.goto(PRIMARY_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.setContent(HTML, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#cur');
  await page.mouse.move(780, 650);
  await sleep(750);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  return { ctx, page, lead, rel, until };
}

async function printLines(page, items, gap = 100) {
  for (const it of items) {
    const text = Array.isArray(it) ? it[0] : it;
    const cls = Array.isArray(it) ? (it[1] || '') : '';
    await page.evaluate(([t, c]) => T.print(t, c || ''), [text, cls || '']);
    await sleep(gap);
  }
}

// ------------------------------------------------------------------ scenes

async function recordRequirements(browser) {
  const scene = 'requirements';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.2);
  await page.evaluate(async () => { await T.type('uname -m', 14); });
  await until(st[0] + 0.7);
  await page.evaluate(() => { T.enter(); T.print('x86_64', 'ok'); });
  await until(st[0] + 1.55);
  await page.evaluate(async () => { await T.type('docker --version && docker compose version', 12); });
  await until(st[0] + 2.35);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['Docker version 27.5.1, build 9e34c9a', ''],
    ['Docker Compose version v2.40.3', ''],
  ], 130);
  await until(st[0] + 4.2);
  await page.evaluate(async () => { await T.type('free -m', 16); });
  await until(st[0] + 4.75);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['              total        used        free      shared  buff/cache   available', 'dim'],
    ['Mem:           3968         812        2104          12        1052        3050', ''],
    ['Swap:          2047           0        2047', 'dim'],
  ], 120);
  mark('ram');
  await until(st[0] + 7.0);
  await page.evaluate(async () => { await T.type("sudo ss -tlnp | grep -E ':(80|443|8000|8080|2222) '", 11); });
  await until(st[0] + 8.05);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['LISTEN 0 511 0.0.0.0:80   0.0.0.0:* users:(("nginx",pid=1234,fd=7))    # DSM', ''],
    ['LISTEN 0 511 0.0.0.0:443  0.0.0.0:* users:(("nginx",pid=1234,fd=8))    # DSM', ''],
  ], 160);
  mark('ports');

  // sentence 2: the ports Forgia uses
  await until(st[1] + 0.3);
  await page.evaluate(async () => { await T.comment('# 80 / 443: DSM  ·  8000: console  ·  8080: Odoo instances  ·  2222: SSH', 16); });
  await until(st[1] + 5.0);
  await page.evaluate(async () => { await T.comment('# 4 GB RAM: keep two or three instances; production workers = 0', 14); });
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordInstall(browser) {
  const scene = 'install';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.2);
  await page.evaluate(async () => { await T.type('ssh admin@192.168.1.10', 13); });
  await until(st[0] + 0.9);
  await page.evaluate(() => { T.enter(); T.print('admin@nas:~$ ', 'dim'); });
  await until(st[0] + 1.7);
  await page.evaluate(async () => { await T.type('cd /volume1/docker && tar xzf forgia.tar.gz && cd forgia-backend && sudo sh install-nas.sh', 10); });
  await until(st[0] + 3.25);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['1/5 System check', 'hd'],
    ['Architecture x86_64: ok', 'ok'],
    ['RAM: 3968 MB', ''],
    ['NAS IP: 192.168.1.10', ''],
  ], 190);
  mark('check');

  // sentence 2: folders, .env, compose up
  await until(st[1] + 0.05);
  await printLines(page, [
    ['2/5 Folders and configuration', 'hd'],
    ['.env created (data in /volume1/docker/forgia-data)', ''],
    ['SSH for collaborators: port 2222', ''],
    ['3/5 Building and starting the containers (the first time takes a few minutes)', 'hd'],
    ['[+] Running 5/5', 'dim'],
    [' ✔ Container forgia-mailpit   Started', 'ok'],
    [' ✔ Container forgia-postgres  Started', 'ok'],
    [' ✔ Container forgia-traefik   Started', 'ok'],
    [' ✔ Container forgia-api       Started', 'ok'],
  ], 230);
  mark('compose started');
  await until(st[1] + 4.8);
  await glide(page, 820, 600, 500);

  // sentence 3: wait, pull, ready, addresses
  await until(st[2] + 0.1);
  await printLines(page, [
    ['4/5 Waiting for the console to answer', 'hd'],
    ['5/5 Downloading the Odoo 18 image (about 650 MB, once)', 'hd'],
    ['ok', 'ok'],
    ['Forgia is ready', 'ok'],
    ['Console:        http://192.168.1.10:8000', ''],
    ['Token:          7c1f4a9e2b8d4c6f0a1e3d5b7c9f2a4e', ''],
    ['Odoo instances: http://<project>.192-168-1-10.sslip.io:8080', ''],
  ], 300);
  mark('ready');
  await until(st[2] + 3.2);
  await printLines(page, [
    ['If instances do not open, the router may block sslip.io (DNS rebinding protection):', 'dim'],
    ["see the NAS section of the README.", 'dim'],
  ], 160);
  await until(st[2] + 4.5);
  await glide(page, 760, 650, 500);
  await until(st[2] + 6.0);
  await glide(page, 860, 720, 460);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordServices(browser) {
  const scene = 'services';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.2);
  await page.evaluate(async () => { await T.type('cat .env', 18); });
  await until(st[0] + 0.75);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['FORGIA_API_TOKEN=7c1f4a9e2b8d4c6f0a1e3d5b7c9f2a4e', ''],
    ['FORGIA_PG_PASSWORD=3f8c1e0a9b7d2c6e4f1a8b3d5c7e9f0a', ''],
    ['FORGIA_BASE_DOMAIN=192-168-1-10.sslip.io', ''],
    ['FORGIA_CERT_RESOLVER=', ''],
    ['FORGIA_PUBLIC_PORT=8080', ''],
    ['FORGIA_API_PORT=8000', ''],
    ['FORGIA_DATA_DIR=/volume1/docker/forgia-data', ''],
    ['FORGIA_DATABASE_URL=sqlite:////volume1/docker/forgia-data/forgia.db', ''],
    ['FORGIA_PROD_WORKERS=0', ''],
    ['FORGIA_SSH_PORT=2222', ''],
  ], 90);
  mark('env');
  await until(st[0] + 5.0);
  await page.evaluate(async () => { await T.comment('# plain HTTP, data on volume1, no production workers', 15); });
  await until(st[0] + 7.2);
  await glide(page, 760, 340, 500);

  // sentence 2: ports and volumes
  await until(st[1] + 0.05);
  await page.evaluate(async () => { await T.type('sudo docker compose -f docker-compose.nas.yml ps', 11); });
  await until(st[1] + 1.0);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['NAME             IMAGE                           STATUS          PORTS', 'dim'],
    ['forgia-traefik   traefik:v3.6                    Up 2 minutes    0.0.0.0:8080->80/tcp', ''],
    ['forgia-postgres  pgvector/pgvector:pg16-trixie   Up 2 minutes    5432/tcp', ''],
    ['forgia-api       forgia-backend-api              Up 2 minutes    0.0.0.0:8000->8000/tcp, 0.0.0.0:2222->2222/tcp', ''],
    ['forgia-mailpit   axllent/mailpit:v1.35.1         Up 2 minutes    1025/tcp, 8025/tcp', ''],
  ], 110);
  mark('ps');
  await until(st[1] + 2.4);
  await page.evaluate(async () => { await T.type('sudo docker volume ls --filter name=forgia', 10); });
  await until(st[1] + 3.2);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['DRIVER    VOLUME NAME', 'dim'],
    ['local     forgia_pgdata', ''],
    ['local     forgia_mailpit', ''],
    ['local     forgia-acme-erp-main-b28b7a-data', ''],
    ['local     forgia-acme-erp-feature-invoicing-5c2226-data', ''],
  ], 100);
  mark('volumes');
  await until(st[1] + 4.7);
  await page.evaluate(async () => { await T.type('ls /volume1/docker/forgia-data', 12); });
  await until(st[1] + 5.4);
  await page.evaluate(() => { T.enter(); T.print('backups  forgia.db  src  tls', ''); });
  await until(st[1] + 6.2);
  await glide(page, 760, 650, 500);
  await until(st[1] + 7.4);
  await glide(page, 860, 740, 450);
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

async function recordCompose(browser) {
  const scene = 'compose';
  const st = sentenceStarts(scene);
  const end = sceneEnd(scene);
  const dir = path.join(REC, scene);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  const { ctx, page, lead, until, rel } = await openTerminal(browser, dir);
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);

  await until(st[0] + 0.15);
  await page.evaluate(async () => { await T.type('sudo mkdir -p /srv/forgia/backups', 11); });
  await until(st[0] + 0.75);
  await page.evaluate(() => { T.enter(); });
  await until(st[0] + 1.25);
  await page.evaluate(async () => { await T.type('cp .env.example .env', 14); });
  await until(st[0] + 1.85);
  await page.evaluate(() => { T.enter(); });
  await until(st[0] + 2.45);
  await page.evaluate(async () => { await T.type('cat .env', 16); });
  await until(st[0] + 3.0);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['FORGIA_API_TOKEN=change-this-long-token', ''],
    ['FORGIA_BASE_DOMAIN=odoo.example.com', ''],
    ['FORGIA_CERT_RESOLVER=le', ''],
    ['FORGIA_PG_PASSWORD=change-this-password', ''],
    ['FORGIA_DATABASE_URL=sqlite:////srv/forgia/forgia.db', ''],
    ['ACME_EMAIL=you@example.com', ''],
    ['FORGIA_HTTP_PORT=80', ''],
    ['FORGIA_HTTPS_PORT=443', ''],
  ], 95);
  mark('env');
  await until(st[0] + 5.4);
  await page.evaluate(async () => { await T.type('dig +short test.odoo.example.com', 12); });
  await until(st[0] + 6.4);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [['203.0.113.10', 'ok']], 120);
  await until(st[0] + 7.3);
  await page.evaluate(async () => { await T.comment('# wildcard DNS: *.odoo.example.com -> 203.0.113.10', 15); });
  mark('dig');

  // sentence 2: docker compose up and local override
  await until(st[1] + 0.05);
  await page.evaluate(async () => { await T.type('docker compose up -d --build', 12); });
  await until(st[1] + 1.05);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['[+] Running 5/5', 'dim'],
    [' ✔ Container forgia-traefik   Started', 'ok'],
    [' ✔ Container forgia-postgres  Started', 'ok'],
    [' ✔ Container forgia-api       Started', 'ok'],
    [' ✔ Container forgia-mailpit   Started', 'ok'],
    [' ✔ Container forgia-adminer   Started', 'ok'],
  ], 110);
  mark('up');
  await until(st[1] + 3.0);
  await page.evaluate(async () => { await T.comment('# console: https://console.odoo.example.com  (Let\'s Encrypt)', 14); });
  await until(st[1] + 4.8);
  await page.evaluate(async () => { await T.type('docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build', 6); });
  await until(st[1] + 6.6);
  await page.evaluate(() => { T.enter(); });
  await printLines(page, [
    ['[+] Running 4/4', 'dim'],
    [' ✔ Container forgia-traefik   Started', 'ok'],
    [' ✔ Container forgia-postgres  Started', 'ok'],
    [' ✔ Container forgia-api       Started', 'ok'],
    ['Console:   http://localhost:8000', ''],
    ['Instances: http://project.forgia.localhost', ''],
  ], 130);
  mark('local');
  await until(st[1] + 8.4);
  await glide(page, 760, 720, 500);
  await until(st[1] + 9.8);
  await glide(page, 860, 780, 450);
  await until(end);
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
  await page.goto(PRIMARY_URL + '#/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForSelector('#sysBtn:not([hidden])', { timeout: 20000 });
  await page.waitForTimeout(500);
  await page.locator('#sysBtn').click();
  await page.waitForSelector('button[data-st="cert"]', { timeout: 10000 });
  await page.waitForFunction(() => /forgia-mailpit/.test(document.querySelector('#sysPane')?.innerText || ''), null, { timeout: 10000 });
  await page.mouse.move(1300, 760);
  await sleep(850);
  const lead = (Date.now() - t0) / 1000;
  const rel = () => (Date.now() - t0) / 1000 - lead;
  const until = async (t) => { const d = t - rel(); if (d > 0) await sleep(d * 1000); };
  console.log(`[${scene}] lead=${lead.toFixed(2)}s end=${end.toFixed(2)}s starts=${st.map(x => x.toFixed(2)).join(' ')}`);
  const mark = n => console.log(`[t+${rel().toFixed(2)}] ${n}`);
  const row = (name) => page.locator('#sysPane .row2').filter({ hasText: name }).first();

  await until(st[0] + 0.4);
  await hoverEl(page, page.locator('#sysPane').locator('.tag.ok').first(), { moveMs: 520 });
  await until(st[0] + 1.3);
  await hoverEl(page, row('forgia-traefik'), { moveMs: 480 });
  await until(st[0] + 2.2);
  await hoverEl(page, row('forgia-postgres'), { moveMs: 480 });
  await until(st[0] + 3.1);
  await hoverEl(page, row('forgia-api'), { moveMs: 480 });
  await until(st[0] + 4.0);
  await hoverEl(page, row('forgia-mailpit'), { moveMs: 480 });
  await until(st[0] + 4.9);
  await hoverEl(page, row('acme-erp-main'), { moveMs: 480 });
  await until(st[0] + 5.8);
  await hoverEl(page, row('feature-invoicing'), { moveMs: 480 });

  // sentence 2: back to the project: sslip.io address, Rebuild
  await until(st[1] + 0.05);
  await clickEl(page, page.locator('a.back').first(), { moveMs: 380, pre: 60 });
  await page.waitForSelector('.pc[data-open]', { timeout: 8000 });
  await sleep(700);
  await until(st[1] + 1.0);
  await clickEl(page, page.locator('.pc[data-open]').first(), { moveMs: 420, pre: 60 });
  await page.waitForFunction(() => document.querySelectorAll('button[data-t]').length > 5, null, { timeout: 15000 });
  await page.waitForTimeout(900);
  mark('project');
  await until(st[1] + 2.15);
  await hoverEl(page, page.locator('.bhd .meta'), { moveMs: 520, dx: -120 });
  await until(st[1] + 3.4);
  await hoverEl(page, page.locator('button[data-a="rebuild"]').first(), { moveMs: 520 });
  await until(st[1] + 4.5);
  await hoverEl(page, page.locator('.bhd h1'), { moveMs: 480, dx: 40 });
  await until(st[1] + 5.6);
  await hoverEl(page, page.locator('#side .bi').filter({ hasText: /feature\/invoicing/ }).first(), { moveMs: 500, dx: -30 }).catch(() => {});
  await until(end);
  await sleep(150);
  return finishClip(ctx, page, scene, t0, lead);
}

// ---------------------------------------------------------------- main

const only = process.argv.slice(2);
const RUN = only.length ? only : ['requirements', 'install', 'services', 'compose', 'console'];
const FUNCS = { requirements: recordRequirements, install: recordInstall, services: recordServices, compose: recordCompose, console: recordConsole };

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
