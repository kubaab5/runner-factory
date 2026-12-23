// store covers and the release build check with the real Bridge: node covers.mjs
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.json': 'application/json' };
const serve = (dir) => http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME });
fs.mkdirSync('store', { recursive: true });
{ // covers
  const s = serve('dist-preview');
  for (const [n, w, h] of [['landscape-1920x1080', 1920, 1080], ['portrait-800x1200', 800, 1200], ['square-1080', 1080, 1080]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto(`http://localhost:${s.address().port}/?lang=en`); await p.waitForFunction(() => window.__g);
    await p.evaluate(async ([w, h]) => { requestAnimationFrame = () => 0; await new Promise((r) => setTimeout(r, 200)); for (const e of [...document.body.children]) if (e.id !== 'cv') e.style.display = 'none'; window.__g.cover(w, h); }, [w, h]);
    await p.screenshot({ path: `store/${n}.png` }); await p.close();
  }
  s.close();
}
{ // the release archive itself, with the real Bridge
  const s = serve('dist'), p = await b.newPage({ viewport: { width: 390, height: 844 } }), err = []; p.on('pageerror', (e) => err.push(String(e)));
  await p.goto(`http://localhost:${s.address().port}/?payload=${process.argv[2] ?? ''}`); await p.waitForFunction(() => window.__g, null, { timeout: 20000 });
  await p.waitForTimeout(5000); await p.screenshot({ path: '/tmp/s/bridge.png' });
  console.log('bridge', await p.evaluate(() => [window.bridge?.platform?.id, window.bridge?.isInitialized, document.getElementById('lvl').textContent]), 'errors', err);
  s.close();
}
await b.close();
