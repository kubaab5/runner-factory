// walks the whole route with the real physics. node tools/bot.mjs [from zone]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp' }, dir = 'dist-preview';
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 64, height: 36 } }); p.on('pageerror', (e) => console.log('ERR', String(e))); await p.addInitScript(() => { window.requestAnimationFrame = () => 0; });
await p.goto(`http://localhost:${srv.address().port}/?lang=ru&nomirror`); await p.waitForFunction(() => window.__d?.ready, null, { timeout: 90000, polling: 200 });
// [x, d, 'j' = jump when the edge comes, 's' = wait for the moving board]
const R = [
  [[0, 9], [0, 14], [0, 20.9, 'j'], [0, 23.4], [1.4, 24.9, 'j'], [1.2, 25.9], [0, 27.6, 'j'], [-0.5, 28.6], [-0.62, 30.2, 'j'], [-0.62, 35.27], [1.92, 35.27], [1.92, 38.2], [1.2, 39.7, 'j'], [0.6, 40.6], [0, 42.4, 'j'], [0, 47]],
  [[0, 51], [0, 58.2], [-3.2, 58.2], [-3.2, 64.2], [-0.6, 64.2], [-0.2, 65.6, 'j'], [0, 66.2], [0, 67.8, 'j'], [0, 72.3], [1.4, 73.4, 'j'], [1.6, 74.2], [1.67, 75.8, 'j'], [1.67, 80.17], [-2, 80.17], [-2, 87], [-2, 92]],
  [[-2, 98.2], [-2, 99.4, 'j'], [-1.4, 101.6, 'j'], [0.2, 103.4, 'j'], [1.8, 105, 'j'], [2, 107.2, 'j'], [2.1, 109.2, 'j'], [1.5, 110], [1.2, 111.7, 'j'], [-0.6, 113, 'j'], [-2.4, 114.3, 'j'], [-2.4, 116.6, 'j'], [-0.8, 118, 'j'], [0.9, 119.4, 'j'], [2, 121.4, 'j'], [2, 124.2, 'j'], [2, 129]],
  [[2, 134], [2, 139.6, 'w'], [2, 141, 'u'], [2, 141.7], [2, 148.3, 'w'], [-1, 148.3], [-1.6, 149.5, 'u'], [-1.65, 150.2], [-1.65, 156.7, 'w'], [-1.7, 158, 'u'], [-0.8, 158.6], [-0.65, 160, 'j'], [-0.65, 166.3, 'w'], [0.05, 166.3], [0.05, 170, 'w'], [0, 175]],
  [[0, 180], [0, 184.2], [2.4, 184.2], [2.4, 188.1], [0, 190.4, 'm0'], [-2.3, 192.9, 'mo'], [-1, 195.6, 'm1'], [0, 198, 'mo'], [0, 198.6], [0, 200.8, 'm2'], [0, 203.6, 'm3'], [0, 205.5, 'mo'], [0, 209.4], [0, 215]],
  null];
const from = +(process.argv[2] ?? 0), to = +(process.argv[3] ?? 6);
for (let z = from; z < to; z++) {
  const res = await p.evaluate(async ([z, wp]) => {
    const D = window.__d, P = D.P, lg = []; D.st = 'menu'; D.begin(z === 0 ? 0 : z); D.setLocked(); const dt = 1 / 60; let n = 0, f0 = D.stat.falls, d0 = D.stat.deaths;
    if (!wp) { const S = D.W.boxes.filter((b) => b.z === 6 && b.b[1] - b.a[1] > 0.27 && b.b[1] - b.a[1] < 0.29 && b.b[0] - b.a[0] < 2.1).sort((a, b) => a.b[1] - b.b[1]); wp = [[0, 221], ...S.map((b) => [(b.a[0] + b.b[0]) / 2, -(b.a[2] + b.b[2]) / 2, 'u']), [0, 233.6, 'u'], [0, 239], [0, 248]]; }
    const free = (x, zz) => !D.W.boxes.some((b) => b.m !== 5 && Math.abs(b.z - P.zone) <= 1 && x + 0.1 > b.a[0] && x - 0.1 < b.b[0] && zz + 0.1 > b.a[2] && zz - 0.1 < b.b[2] && b.b[1] > P.y - 0.5 && b.b[1] < P.y + 0.6);
    const step = () => { D.frame(dt, true); n++; };
    for (const [x, d, m] of wp) { let k = 0; const mv = m && /^m\d/.test(m) ? D.dyn.filter((q) => q.kind === 'm')[+m[1]] : null;
      for (;;) { if (++k > 1500) { lg.push(`stuck before ${x},${d} at ${P.x.toFixed(1)},${(-P.z).toFixed(1)},${P.y.toFixed(1)}`); return { lg, n }; } if (D.st === 'win') return { lg, n, win: 1, falls: D.stat.falls - f0, deaths: D.stat.deaths - d0 }; if (D.st === 'dead') { lg.push(`died before ${x},${d}`); return { lg, n }; } if (P.zone > z + 1) break;
        const tx = mv ? (mv.box.a[0] + mv.box.b[0]) / 2 : x, dx = tx - P.x, dz = -d - P.z, l = Math.hypot(dx, dz); if (l < (m ? 0.35 : 0.22) && P.onG) break; P.yaw = Math.atan2(-dx, -dz); let go = D.M.wh < 0; const ax = P.x + (dx / l) * 0.32, az = P.z + (dz / l) * 0.32, edge = free(ax, az) && P.onG;
        if (mv && P.ground !== mv.box && edge && Math.abs(dx) > 0.45) go = false; if (m === 'mo' && edge && Math.abs(P.x - x) > 1.05) go = false; if (m === 'w') { const w = D.U.uWave.value; let near = 9; for (let i = 0; i < 4; i++) { const c = w.y + i * w.z - P.z; if (c < 0.3 && -c < near && w.y + i * w.z > w.w + 1) near = -c; } if (near < 1.45 && P.onG && P.y < 0.8) D.jump(); }
        if (m && m !== 'w' && go && P.onG && edge && !(D.M.whN < 0.7 && D.M.chair >= 0)) D.jump(); if (edge && m && D.M.whN < 0.7 && D.M.chair >= 0 && D.M.wh < 0) go = false; if (m === 'u' && P.onG && l < 1.3 && k % 20 === 0) D.jump(); D.key.KeyW = go; step(); if (n % 600 === 0) await new Promise((r) => setTimeout(r)); } }
    return { lg, n, falls: D.stat.falls - f0, deaths: D.stat.deaths - d0, zone: P.zone };
  }, [z, R[z] ?? null]); console.log('hall', z + 1, (res.n / 60).toFixed(0) + 's', JSON.stringify(res)); }
await b.close(); srv.close();
