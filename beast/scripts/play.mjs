// plays like a person: draws with the pointer, races, redraws legs. usage: node play.mjs <dir> <out> <w> <h> [touch] [hash]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const [dir, out, w, h, touch, hash = '', lang = 'ru'] = process.argv.slice(2);
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const exe = process.env.CHROME || undefined;
const b = await chromium.launch({ executablePath: exe, args: ['--use-gl=swiftshader'] });
const p = await b.newPage({ viewport: { width: +w, height: +h }, hasTouch: touch === '1', isMobile: touch === '1', deviceScaleFactor: 1 });
const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => m.type() === 'error' && !/404/.test(m.text()) && errs.push(m.text()));
await p.goto(`http://localhost:${srv.address().port}/?lang=${lang}#${hash}`); await p.waitForFunction(() => window.__g);
await p.waitForTimeout(1500); await p.screenshot({ path: `${out}-1.png` });
const pad = await p.evaluate(() => window.__g.pad());
const line = async (pts, box, k) => { const q = pts.map(([x, y]) => [box.x + x * k, box.y + y * k]); await p.mouse.move(...q[0]); await p.mouse.down(); for (let i = 1; i < q.length; i++) await p.mouse.move(...q[i], { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(80); };
const k = pad.s / 4;
const cat = [[[0.9, 1.7], [1.9, 1.5], [2.3, 1.5], [2.4, 0.8], [2.7, 1.1], [3, 1.1], [3.3, 0.8], [3.4, 1.7], [2.9, 2.1], [2.7, 2.4], [0.9, 2.4], [0.8, 1.9]], [[1.1, 2.4], [1, 3.3]], [[1.6, 2.4], [1.6, 3.3]], [[2.2, 2.4], [2.2, 3.3]], [[2.6, 2.3], [2.7, 3.3]], [[0.9, 1.8], [0.4, 1.4], [0.5, 0.7]]];
for (const s of cat) await line(s, pad, k);
await p.waitForTimeout(200); await p.screenshot({ path: `${out}-2.png` });
{ const q = await p.locator('#go').boundingBox(); await p.mouse.click(q.x + q.width / 2, q.y + q.height / 2); } await p.waitForTimeout(900); await p.screenshot({ path: `${out}-3.png` });
await p.waitForFunction(() => window.__g.race?.started, null, { timeout: 15000 });
let n = 4; const t0 = Date.now();
for (;;) {
  await p.waitForTimeout(3500);
  if ((await p.evaluate(() => window.__g.mode)) === 'end') break;
  if (n < 9) await p.screenshot({ path: `${out}-${n++}.png` });
  if (n === 6) { const r = await p.evaluate(() => window.__g.rp()); await line([[0.3, 0.3], [0.32, 0.8], [0.55, 0.82]], r, r.h); await p.screenshot({ path: `${out}-r.png` }); }
  if (Date.now() - t0 > 100000) { errs.push('race did not end'); break; }
}
await p.waitForTimeout(500); await p.screenshot({ path: `${out}-end.png` });
console.log(JSON.stringify(await p.evaluate(() => ({ time: window.__g.me.time, place: window.__g.me.place, redraws: window.__g.me.redraws, coins: window.__g.save.data.coins, level: window.__g.save.data.level, ox: document.documentElement.scrollWidth - innerWidth }))), 'errors', errs);
await b.close(); srv.close();
