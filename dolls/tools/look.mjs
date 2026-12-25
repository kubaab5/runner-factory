// stills of the real game: node tools/look.mjs name:zone:x:y:d:yaw:pitch[:js] ...
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.mp3': 'audio/mpeg' }, dir = 'dist-preview';
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME ?? (await import('child_process')).execSync('find /opt/pw-browsers -name "*headless-shell" -type f | head -1').toString().trim(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +(process.env.W ?? 960), height: +(process.env.H ?? 540) } }); p.on('pageerror', (e) => console.log('ERR', String(e))); p.on('console', (m) => /error|warn/i.test(m.type()) && !/GL Driver|GPU stall|404/.test(m.text()) && console.log(m.text().slice(0, 900)));
await p.addInitScript(() => { window.__raf = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; });
await p.goto(`http://localhost:${srv.address().port}/?lang=${process.env.L ?? "ru"}&seed=${process.env.SEED ?? 5}`); await p.waitForFunction(() => window.__d?.ready, null, { timeout: 90000, polling: 200 }); fs.mkdirSync('/tmp/d', { recursive: true });
const shot = async (n) => { const u = await p.evaluate(() => { window.__d.frame(1 / 60, false); return document.getElementById('cv').toDataURL('image/jpeg', 0.92); }); fs.writeFileSync(`/tmp/d/${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')); };
// name|js  : the script runs in the page with D = window.__d, then one picture is taken
for (const a of process.argv.slice(2)) { const i = a.indexOf('|'), n = a.slice(0, i), js = a.slice(i + 1); try { await p.evaluate((js) => { const D = window.__d; eval(js); }, js); await shot(n); } catch (e) { console.log(n, String(e).slice(0, 600)); } }
await b.close(); srv.close();
