import { chromium } from 'playwright';
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, locale: 'it-IT' });
const page = await ctx.newPage();
page.on('console', m => console.log('CONSOLE', m.type(), m.text().slice(0,200)));
await page.goto('http://127.0.0.1:8099/video.html', { waitUntil: 'load' });
await page.waitForTimeout(2500);
const r0 = await page.evaluate(async () => { const v = document.getElementById('ep07Video'); const s = document.getElementById('ep07Subs'); s.value='es'; s.dispatchEvent(new Event('change',{bubbles:true})); v.muted=true; v.scrollIntoView({block:'center'}); try { await v.play(); return {ok:true, t:v.currentTime, rs:v.readyState, dur:v.duration}; } catch(e) { return {err:String(e)}; } });
console.log('after play', JSON.stringify(r0));
for (let i=0;i<5;i++){ await page.waitForTimeout(2000); console.log('t+', await page.evaluate(() => { const v=document.getElementById('ep07Video'); return {t:v.currentTime, rs:v.readyState, paused:v.paused, buffered: v.buffered.length? v.buffered.end(v.buffered.length-1):0, err: v.error && v.error.code}; })); }
await browser.close();
