import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join('dist-card', q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'image/png' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME }), U = `http://localhost:${srv.address().port}/`, err = [];
const page = async (w, h, u) => { const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => err.push(String(e))); await p.goto(u); await p.waitForFunction(() => window.__c); await p.waitForTimeout(700); return p; };
const O = '/tmp/s/c'; for (const f of fs.readdirSync('/tmp/s')) if (/^c\d/.test(f)) fs.unlinkSync('/tmp/s/' + f);
const cat = [[[0.9, 1.9], [1.9, 1.7], [2.3, 1.7], [2.4, 1], [2.7, 1.3], [3, 1.3], [3.3, 1], [3.4, 1.9], [2.9, 2.3], [2.7, 2.6], [0.9, 2.6], [0.8, 2.1]], [[1.1, 2.6], [1, 3.5]], [[1.6, 2.6], [1.6, 3.5]], [[2.2, 2.6], [2.2, 3.5]], [[2.6, 2.5], [2.7, 3.5]], [[0.9, 2], [0.4, 1.6], [0.5, 0.9]]];
const make = async (w, h, lang, to, from, n) => {
  const p = await page(w, h, U + '?lang=' + lang); await p.evaluate(() => { window.__u = ''; navigator.clipboard.writeText = async (s) => { window.__u = s; }; });
  await p.screenshot({ path: `${O}${n}1.png` }); const q = await p.evaluate(() => window.__c.pad()), k = q.s / 4;
  for (const s of cat) { await p.mouse.move(q.x + s[0][0] * k, q.y + s[0][1] * k); await p.mouse.down(); for (const [x, y] of s.slice(1)) await p.mouse.move(q.x + x * k, q.y + y * k, { steps: 4 }); await p.mouse.up(); }
  await p.waitForTimeout(200); await p.screenshot({ path: `${O}${n}2.png` });
  await p.click('#go'); await p.fill('#to', to); await p.fill('#from', from); await p.screenshot({ path: `${O}${n}3.png` }); await p.click('#see');
  for (let i = 0; i < 3; i++) { await p.waitForTimeout(250); await p.mouse.click(w / 2, h * 0.65); }
  await p.waitForTimeout(6500); await p.click('#send'); await p.waitForTimeout(200); const u = await p.evaluate(() => window.__u); await p.close(); return u;
};
const open = async (w, h, u, n) => { const p = await page(w, h, u); await p.screenshot({ path: `${O}${n}4.png` }); await p.mouse.click(w / 2, h * 0.65); await p.waitForTimeout(200); await p.screenshot({ path: `${O}${n}5.png` }); await p.mouse.click(w / 2, h * 0.65); await p.waitForTimeout(150); await p.mouse.click(w / 2, h * 0.65); await p.waitForTimeout(7000); await p.screenshot({ path: `${O}${n}6.png` }); await p.click('#mine'); await p.waitForTimeout(200); const m = await p.evaluate(() => [window.__c.mode, location.hash]); await p.close(); return m; };
const u = await make(390, 844, 'ru', 'Айбек', 'Куба', 1), link = u.slice(u.indexOf('http')); console.log(u.length, u.slice(0, 90)); console.log(await open(390, 844, link, 1));
const v = await make(360, 640, 'ky', 'Өмүрбек', 'Күмүшай', 2); await open(1280, 720, v.slice(v.indexOf('http')), 2);
for (const bad of ['#zzzzzzzz', '#1.2.3', '#' + 'A'.repeat(3000), '#%E0%A4%A']) { const p = await page(390, 844, U + bad); console.log(bad.slice(0, 9), await p.evaluate(() => window.__c.mode)); await p.close(); }
{ const p = await page(1200, 630, link); await p.addStyleTag({ content: '#langs{display:none!important}' }); await p.mouse.click(600, 420); await p.mouse.click(600, 420); await p.waitForTimeout(900); await p.screenshot({ path: 'card-public/og.png' }); await p.close(); }
console.log('errors', err); await b.close(); srv.close();
