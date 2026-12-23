// still frames of later levels and of a challenge link: node look.mjs <dir> <out>
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const [dir, out] = process.argv.slice(2);
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME });
const go = async (n, w, h, lv, hash = '') => {
  const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => console.log(n, String(e)));
  await p.goto(`http://localhost:${srv.address().port}/?lang=${n.includes('en') ? 'en' : 'ru'}#${hash}`); await p.waitForFunction(() => window.__g);
  await p.evaluate((l) => { requestAnimationFrame = () => 0; window.__g.save.update((d) => { d.level = l; }); }, lv);
  await p.waitForTimeout(300);
  if (hash) await p.screenshot({ path: `${out}-${n}-a.png` });
  await p.evaluate(() => { document.getElementById('dice').click(); window.__g.born(); for (let i = 0; i < 110; i++) window.__g.step(1 / 60); for (let i = 0; i < 150; i++) window.__g.step(1 / 60); });
  for (let k = 0; k < 2; k++) { await p.evaluate(() => { for (let i = 0; i < 420; i++) window.__g.step(1 / 60); }); await p.screenshot({ path: `${out}-${n}-${k}.png` }); }
  const link = await p.evaluate(async () => { let u = ''; navigator.clipboard.writeText = async (s) => { u = s; }; for (let i = 0; i < 9000 && window.__g.mode !== 'end'; i++) window.__g.step(1 / 60); document.getElementById('share').click(); await new Promise((r) => setTimeout(r, 200)); return [window.__g.mode, window.__g.me?.time, u]; });
  await p.screenshot({ path: `${out}-${n}-e.png` }); await p.close(); return link;
};
const l = await go('L4', 390, 844, 4); console.log(l);
await go('L6', 390, 844, 6); await go('L9en', 390, 844, 9); await go('L14', 844, 390, 14);
console.log(await go('duel', 390, 844, 1, l[2].split('#')[1]));
await b.close(); srv.close();
