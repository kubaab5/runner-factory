// the CrazyGames folder: SINGLE=1 npx vite build && node tools/crazy.mjs  ->  dist-crazy/ (flat: index.html, Bridge, two gzip packs with the data)
import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const D = 'dist-single', O = 'dist-crazy'; fs.rmSync(O, { recursive: true, force: true }); fs.mkdirSync(O);
let h = fs.readFileSync(`${D}/index.html`, 'utf8'); let js = '';
for (const f of fs.readdirSync(`${D}/assets`)) { const b = fs.readFileSync(`${D}/assets/${f}`, 'utf8'); if (f.endsWith('.css')) h = h.replace(/<link rel="stylesheet"[^>]*>/, () => `<style>${b}</style>`); else js = b; }
h = h.replace(/<script type="module" crossorigin[^>]*><\/script>/, ''); const mime = { '.webp': 'image/webp', '.mp3': 'audio/mpeg' }; const packs = [{}, {}];
const add = (p, k, dir) => { const e = path.extname(p); packs[p === 'bodies.json' ? 0 : 1][k] = e === '.json' ? JSON.parse(fs.readFileSync(`${dir}/${p}`, 'utf8')) : `data:${mime[e]};base64,` + fs.readFileSync(`${dir}/${p}`).toString('base64'); };
for (const f of fs.readdirSync(D)) if (/\.(webp|json)$/.test(f) && f !== 'playgama-bridge-config.json') add(f, f, D); for (const f of fs.readdirSync(`${D}/snd`)) add(f, f, `${D}/snd`);
packs.forEach((p, i) => fs.writeFileSync(`${O}/data${i}.bin`, zlib.gzipSync(JSON.stringify(p), { level: 9 })));
fs.writeFileSync(`${O}/game.js`, js);
// a host may unpack the gzip itself, so look at the first bytes
h = h.replace('</body>', () => `<script type="module">window.DRY = Object.assign({}, ...(await Promise.all([0, 1].map(async (i) => { const b = await (await fetch('./data' + i + '.bin')).arrayBuffer(), u = new Uint8Array(b); return JSON.parse(await new Response(u[0] === 31 ? new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')) : b).text()); })))); await import('./game.js');</script></body>`);
fs.writeFileSync(`${O}/index.html`, h); for (const f of fs.readdirSync(D)) if (f.startsWith('playgama-bridge')) fs.copyFileSync(`${D}/${f}`, `${O}/${f}`);
for (const f of fs.readdirSync(O)) console.log(f, fs.statSync(`${O}/${f}`).size);
