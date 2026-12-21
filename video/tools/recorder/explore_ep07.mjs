import { chromium } from 'playwright';
import crypto from 'node:crypto';
import fs from 'node:fs';
const token = fs.readFileSync('C:/odoo/forgia/video/_work/ep07_session_token.txt', 'utf8').trim();
function b32(s){const a='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';let bits='';for(const c of s.replace(/=+$/,'').toUpperCase())bits+=a.indexOf(c).toString(2).padStart(5,'0');const out=[];for(let i=0;i+8<=bits.length;i+=8)out.push(parseInt(bits.slice(i,i+8),2));return Buffer.from(out);}
function totp(secret){const key=b32(secret);const ctr=Buffer.alloc(8);ctr.writeBigUInt64BE(BigInt(Math.floor(Date.now()/30000)));const h=crypto.createHmac('sha1',key).update(ctr).digest();const o=h[h.length-1]&15;const n=((h[o]&127)<<24)|((h[o+1]&255)<<16)|((h[o+2]&255)<<8)|(h[o+3]&255);return String(n%1000000).padStart(6,'0');}
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, locale: 'en-US', colorScheme: 'light' });
await ctx.addInitScript((t) => { try { localStorage.setItem('forgia.lang','en'); localStorage.setItem('forgia.theme','light'); localStorage.setItem('forgia.token',t); } catch(e){} }, token);
const page = await ctx.newPage();
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto('http://127.0.0.1:8000/#/p/1/b/3', { waitUntil: 'domcontentloaded' });
await page.waitForTimeout(2200);
console.log('theme options:', JSON.stringify(await page.evaluate(() => [...document.querySelectorAll('.top .themesel option')].map(o => o.value + ':' + o.textContent))));
// account dialog
await page.locator('#who').click();
await page.waitForSelector('#pwDlg[open]'); await page.waitForTimeout(900);
console.log('=== ACCOUNT ===');
console.log((await page.locator('#pwDlg').innerText()).replace(/\n+/g,' | ').slice(0,1400));
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/ep07_account.png' });
await page.locator('#tfaStart').click();
await page.waitForTimeout(1200);
console.log('=== TFA SETUP ===');
console.log((await page.locator('#tfaBox').innerText()).replace(/\n+/g,' | ').slice(0,700));
const secret = await page.evaluate(() => document.querySelector('#tfaBox .mono')?.textContent.replace(/\s+/g,''));
console.log('secret:', secret, 'code:', secret ? totp(secret) : 'n/a', 'qr?', await page.locator('#tfaBox svg').count());
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/ep07_tfa.png' });
if (secret) { await page.locator('#tfaCode').fill(totp(secret)); await page.locator('#tfaOn button').click(); await page.waitForTimeout(1300); console.log('=== TFA AFTER CONFIRM ==='); console.log((await page.locator('#tfaBox').innerText()).replace(/\n+/g,' | ').slice(0,500)); console.log('toast:', await page.evaluate(() => [...document.querySelectorAll('.toast')].map(e=>e.textContent.trim()).join(' || '))); await page.screenshot({ path: 'C:/odoo/forgia/video/_work/ep07_tfa_on.png' }); }
// close account
await page.locator('#pwDlg button[data-close]').first().click();
await page.waitForTimeout(400);
// Collaborators
await page.locator('button[data-t="team"]').first().click();
await page.waitForTimeout(1400);
console.log('=== TEAM ===');
console.log((await page.locator('#pane').innerText()).replace(/\n+/g,' | ').slice(0,1400));
console.log('team controls:', JSON.stringify(await page.evaluate(() => [...document.querySelectorAll('#pane select, #pane button')].filter(e=>e.offsetParent).map(e => e.tagName + ' ' + (e.dataset.mrole?'mrole='+e.dataset.mrole:'') + ' ' + (e.dataset.mdel?'mdel='+e.dataset.mdel:'') + ' id=' + e.id + ' :: ' + (e.tagName==='SELECT'?e.value+' ['+[...e.options].map(o=>o.value).join(',')+']':e.textContent.trim().slice(0,40))))));
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/ep07_team.png' });
// Open as
await page.locator('button[data-t="build"]').first().click();
await page.waitForTimeout(600);
const openAsBtn = page.locator('button[data-a="openas"], button').filter({ hasText: /Open as/ }).first();
console.log('openAs count:', await openAsBtn.count(), 'text:', await openAsBtn.innerText().catch(()=>''));
await openAsBtn.click();
await page.waitForSelector('#asDlg[open]'); await page.waitForTimeout(1000);
console.log('=== OPEN AS ===');
console.log((await page.locator('#asDlg').innerText()).replace(/\n+/g,' | ').slice(0,1000));
await page.screenshot({ path: 'C:/odoo/forgia/video/_work/ep07_openas.png' });
await browser.close();
