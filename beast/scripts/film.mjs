// films the real game frame by frame: node film.mjs <clip> [stills]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn, execFileSync } from 'child_process'; import { createRequire } from 'module';
const { chromium } = createRequire('/home/claude/runner-factory/snake/')('@playwright/test');
const CAT = [[[0.9, 1.7], [1.9, 1.5], [2.3, 1.5], [2.4, 0.8], [2.7, 1.1], [3, 1.1], [3.3, 0.8], [3.4, 1.7], [2.9, 2.1], [2.7, 2.4], [0.9, 2.4], [0.8, 1.9], [0.9, 1.7]], [[1.1, 2.4], [1, 3.2]], [[1.6, 2.4], [1.6, 3.2]], [[2.2, 2.4], [2.2, 3.2]], [[2.6, 2.3], [2.7, 3.2]], [[0.9, 1.8], [0.4, 1.4], [0.5, 0.7]]];
const oval = (cx, cy, rx, ry, w = 0) => Array.from({ length: 17 }, (_, i) => { const a = i / 16 * 6.283 - 1; return [cx + Math.cos(a) * rx * (1 + w * Math.sin(a * 3)), cy + Math.sin(a) * ry * (1 + w * Math.cos(a * 2))]; });
const CLIPS = {
  cat: { lang: 'en', level: 1, color: 1, eye: 0, s: CAT, cap: ['I drew a cat. 6 lines.', 'It came ALIVE', 'now it has to RACE', 'SCRAWLY. What would YOU draw?'], redraw: [18, [[0, 0], [0.05, 1.0], [0.6, 1.1]]], cut: [[29, 52]] },
  potato: { lang: 'en', level: 6, color: 3, eye: 1, s: [oval(2, 1.5, 0.95, 0.8, 0.07), [[1.6, 2.2], [1.5, 3.7]], [[2.4, 2.2], [2.5, 3.7]]], cap: ['Drew a potato with LONG legs', 'He looks angry', 'Long legs = speed?', 'SCRAWLY. Draw yours, outrun mine'], redraw: null, cut: [[13, 20], [28, 40], [58, 78]] },
  duck: { lang: 'ru', level: 3, color: 2, eye: 3, s: [[[0.8, 1.9], [1.3, 1.6], [2.2, 1.6], [2.4, 0.8], [2.8, 0.55], [3.1, 0.8], [3.7, 0.95], [3.1, 1.15], [2.9, 2], [2.3, 2.5], [1.3, 2.5], [0.8, 1.9]], [[1.6, 2.5], [1.6, 3.2], [2, 3.25]], [[2.2, 2.5], [2.2, 3.2], [2.6, 3.25]], [[1.7, 1.7], [1, 0.8], [1.6, 0.6]]], cap: ['Нарисовал утку. 4 линии.', 'Она ОЖИЛА', 'и сразу на гонку', 'КАРАКУЛИ. А ты кого нарисуешь?'], redraw: ['tunnel', [[0, 0], [0, 0.55]]], cut: [[10, 15], [34, 68]] },
};
const [name, stills] = process.argv.slice(2), C = CLIPS[name], dir = 'dist-preview', F = 60;
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(dir, q.url.split('?')[0] === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME });
const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
p.on('pageerror', (e) => console.log(String(e)));
await p.addInitScript(() => { window.__sfx = []; window.__t = 1000; performance.now = () => window.__t; let s = 7; Math.random = () => ((s = (s * 16807) % 2147483647) / 2147483647); });
await p.goto(`http://localhost:${srv.address().port}/?lang=${C.lang}`); await p.waitForFunction(() => window.__g);
await p.addStyleTag({ content: `*{animation:none!important;transition:none!important}#hud,#side,#acts #undo,#acts #dice,#acts #zoo{display:none!important}#top{display:none}#cap{position:fixed;left:0;right:0;top:46px;text-align:center;font-size:41px;line-height:1.02;z-index:9;padding:0 26px;text-wrap:balance}#cap span{background:#ffd23f;border:4px solid #26283b;border-radius:16px 60px 18px 55px/55px 18px 60px 16px;padding:8px 20px 10px;display:inline-block;color:#26283b;box-shadow:4px 6px 0 rgba(38,40,59,.25)}#logo{display:none}#bar{top:170px!important;left:60px!important;width:420px!important}#msg{top:205px!important}#end{padding-top:140px}#x2,#cardBtn,#other,#info{display:none!important}` });
await p.evaluate((C) => { requestAnimationFrame = () => 0; const e = document.createElement('div'); e.id = 'cap'; document.body.append(e); window.__cap = (s) => { e.innerHTML = s ? `<span>${s}</span>` : ''; }; window.__g.save.update((d) => { d.level = C.level; d.color = C.color; d.eye = C.eye; d.coins = 0; }); window.__g.set([]); document.getElementById('quit').click(); window.__sfx.length = 0; }, C);
const pad = await p.evaluate(() => window.__g.pad()), sfx = []; let n = 0, ff;
const out = `/tmp/film/${name}`; fs.mkdirSync('/tmp/film', { recursive: true });
if (!stills) { ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', F, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out + '_v.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] }); }
const cdp = await p.context().newCDPSession(p);
const shot = async (k = 1) => {
  const s = await p.evaluate((k) => { for (let i = 0; i < k; i++) { window.__t += 1000 / 60; window.__g.step(1 / 60); } const s = window.__sfx.splice(0); const m = window.__g.me; return { s, mode: window.__g.mode, x: m ? m.body.getPosition().x : 0, len: window.__g.race?.track.length, started: window.__g.race?.started, tun: window.__g.race?.track.zones.find((z) => z.kind === 'tunnel')?.x0 }; }, k);
  for (const q of s.s) sfx.push([n / F, ...q]);
  if (ff) { const r = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 540, height: 960, scale: 2 } }); if (!ff.stdin.write(Buffer.from(r.data, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r)); }
  else if (n % 75 === 0) await p.screenshot({ path: `${out}_${String(n).padStart(4, '0')}.png` });
  n++; return s;
};
const cap = (s) => p.evaluate((s) => window.__cap(s), s);
// drawing
await cap(C.cap[0]);
for (let i = 0; i < 12; i++) await shot();
const P = (q, box, k) => [box.x + q[0] * k, box.y + q[1] * k], k = pad.s / 4;
for (const [si, s] of C.s.entries()) {
  await p.mouse.move(...P(s[0], pad, k)); await p.mouse.down();
  let len = 0; for (let i = 1; i < s.length; i++) len += Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]);
  const fr = Math.max(9, Math.round(len * (si ? 13 : 11)));
  for (let f = 1; f <= fr; f++) { let L = len * f / fr, q = s[s.length - 1]; for (let i = 1; i < s.length; i++) { const d = Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]); if (L <= d) { q = [s[i - 1][0] + (s[i][0] - s[i - 1][0]) * L / d, s[i - 1][1] + (s[i][1] - s[i - 1][1]) * L / d]; break; } L -= d; } await p.mouse.move(...P(q, pad, k)); await shot(); }
  await p.mouse.up(); for (let i = 0; i < 5; i++) await shot();
}
for (let i = 0; i < 14; i++) await shot();
await cap(C.cap[1]); await p.evaluate(() => window.__g.born());
let st, did = false, capped = 0;
for (let i = 0; i < 5000; i++) {
  st = await shot(C.lag && 1);
  if (st.started && !capped) { capped = 1; await cap(C.cap[2]); }
  if (capped === 1 && st.x > 14) { capped = 2; await cap(''); }
  const at = C.redraw && (C.redraw[0] === 'tunnel' ? st.tun - 1.2 : C.redraw[0]);
  if (at && !did && st.x > at) {
    did = true; const rp = await p.evaluate(() => window.__g.rp()), K = await p.evaluate(() => window.__g.k()), s = C.redraw[1], o = { x: rp.x + rp.w * 0.42, y: rp.y + rp.h * 0.24 };
    await p.mouse.move(...P(s[0], o, K)); await p.mouse.down(); for (let j = 1; j < s.length; j++) for (let f = 1; f <= 13; f++) { await p.mouse.move(...P([s[j - 1][0] + (s[j][0] - s[j - 1][0]) * f / 13, s[j - 1][1] + (s[j][1] - s[j - 1][1]) * f / 13], o, K)); await shot(); } await p.mouse.up();
  }
  for (const c of C.cut) if (st.x > c[0] && st.x < c[1]) { await p.evaluate((x1) => { for (let j = 0; j < 3000 && window.__g.me.body.getPosition().x < x1; j++) { window.__t += 16.67; window.__g.step(1 / 60); } window.__sfx.length = 0; }, c[1]); }
  if (st.mode === 'end') break;
}
await cap(C.cap[3]); for (let i = 0; i < 130; i++) await shot();
console.log(name, 'seconds', (n / F).toFixed(1), 'end', st.mode, await p.evaluate(() => [window.__g.me.place, window.__g.me.time]));
fs.writeFileSync(out + '_sfx.json', JSON.stringify({ dur: n / F, sfx }));
if (ff) { ff.stdin.end(); await new Promise((r) => ff.on('close', r)); }
await b.close(); srv.close();
