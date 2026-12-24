// stills of the real game: node tools/look.mjs name:zone:x:y:d:yaw:pitch[:js] ...
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp' }, dir = 'dist-preview';
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +(process.env.W ?? 960), height: +(process.env.H ?? 540) } }); p.on('pageerror', (e) => console.log('ERR', String(e))); p.on('console', (m) => /error|warn/i.test(m.type()) && !/GL Driver|GPU stall|404/.test(m.text()) && console.log(m.text().slice(0, 900)));
await p.addInitScript(() => { window.__raf = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; });
await p.goto(`http://localhost:${srv.address().port}/?lang=${process.env.L ?? 'ru'}`); await p.waitForFunction(() => window.__d?.ready, null, { timeout: 90000, polling: 200 }); fs.mkdirSync('/tmp/d', { recursive: true });
const shot = async (n) => { const u = await p.evaluate(() => { window.__d.frame(1 / 60, false); return document.getElementById('cv').toDataURL('image/jpeg', 0.92); }); fs.writeFileSync(`/tmp/d/${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')); };
for (const a of process.argv.slice(2)) { const [n, z, x, y, d, yaw, pitch, js] = a.split(':'); if (z === 'menu') { await p.evaluate(() => window.__d.frame(0.016, false)); await p.screenshot({ path: `/tmp/d/${n}.jpg`, type: 'jpeg', quality: 90 }); continue; }
  await p.evaluate(([z, x, y, d, yaw, pitch, js]) => { const D = window.__d; if (D.st !== 'play') { D.begin(0); D.setLocked(); document.getElementById('menu').classList.add('hide'); } D.st = 'play'; Object.assign(D.P, { x: +x, y: +y, z: -d, yaw: +yaw, pitch: +pitch, vx: 0, vz: 0, vy: 0, swim: false, mant: 0 }); D.frame(0.001, true); for (let i = 0; i < 6; i++) { D.P.exp = D.U.uExp.value; D.frame(0.6, false); } if (js) eval(js); }, [z, x, y, d, yaw, pitch, js]); await shot(n); }
await b.close(); srv.close();
