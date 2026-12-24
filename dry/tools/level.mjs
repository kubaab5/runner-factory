// One big flooded hall, 140 x 140 m. Writes data/level.txt (for the light baker), public/level.json (for the game) and data/route.json (for the bot).
import fs from 'fs';
let seed = 20261224; const rnd = () => ((seed = (seed * 48271) % 2147483647) / 2147483647), rr = (a, b) => a + rnd() * (b - a);
const B = [], E = { sink: [], raft: [], valves: [], lamps: [], balls: [], holes: [] }, HALF = 70, FLOOR = -9, TOP = 22;
// materials: 0 wet concrete, 1 old dark tile, 3 ceiling, 4 rusty steel, 5 light
const box = (x0, x1, y0, y1, z0, z1, m = 0, o = {}) => (B.push({ a: [Math.min(x0, x1), y0, Math.min(z0, z1)], b: [Math.max(x0, x1), y1, Math.max(z0, z1)], m, d: o.d ?? 5, e: o.e }), B.length - 1);
const light = (x0, x1, y0, y1, z0, z1, e) => box(x0, x1, y0, y1, z0, z1, 5, { e, d: 0 });
/* shell */
const T = 1.2; box(-HALF - T, -HALF, FLOOR, TOP, -HALF - T, HALF + T, 0, { d: 1.6 }); box(HALF, HALF + T, FLOOR, TOP, -HALF - T, HALF + T, 0, { d: 1.6 }); box(-HALF, HALF, FLOOR, TOP, HALF, HALF + T, 0, { d: 1.6 });
/* the north wall has the gate */
const GX = 0, GW = 5, GH = 7; box(-HALF, GX - GW / 2, FLOOR, TOP, -HALF - T, -HALF, 0, { d: 1.6 }); box(GX + GW / 2, HALF, FLOOR, TOP, -HALF - T, -HALF, 0, { d: 1.6 }); box(GX - GW / 2, GX + GW / 2, GH, TOP, -HALF - T, -HALF, 0, { d: 1.6 }); box(GX - GW / 2, GX + GW / 2, FLOOR, 0.5, -HALF - T, -HALF, 0);
for (const s of [-1, 1]) box(GX + s * (GW / 2), GX + s * (GW / 2 + 0.9), FLOOR, GH + 1.2, -HALF, -HALF + 0.7, 4, { d: 3 }); box(GX - GW / 2 - 0.9, GX + GW / 2 + 0.9, GH, GH + 1.2, -HALF, -HALF + 0.7, 4, { d: 3 });
box(GX - GW / 2, GX + GW / 2, 0.1, 0.5, -HALF - 14, -HALF - T, 1); for (const s of [-1, 1]) box(GX + s * GW / 2, GX + s * (GW / 2 + 1), 0, GH + 1, -HALF - 14, -HALF - T, 0, { d: 3 }); box(GX - GW / 2 - 1, GX + GW / 2 + 1, GH, GH + 1, -HALF - 14, -HALF - T, 0, { d: 3 }); light(GX - GW / 2, GX + GW / 2, 0.5, GH, -HALF - 14.1, -HALF - 14, [7, 8, 8.4]);
/* ceiling: slabs with holes that let the moon in */
const C = 20, HOLES = new Set(['1,1', '5,2', '3,3', '0,4', '4,5', '2,5', '6,0', '6,6']);
for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) { const x = -HALF + i * C, z = -HALF + j * C; if (!HOLES.has(`${i},${j}`)) { box(x, x + C, TOP, TOP + 1, z, z + C, 3, { d: 1.2 }); continue; } const h = 4.2, cx = x + C / 2, cz = z + C / 2; box(x, cx - h, TOP, TOP + 1, z, z + C, 3, { d: 1.2 }); box(cx + h, x + C, TOP, TOP + 1, z, z + C, 3, { d: 1.2 }); box(cx - h, cx + h, TOP, TOP + 1, z, cz - h, 3, { d: 1.2 }); box(cx - h, cx + h, TOP, TOP + 1, cz + h, z + C, 3, { d: 1.2 }); for (const s of [-1, 1]) { box(cx + s * h, cx + s * (h + 0.6), TOP + 1, TOP + 5, cz - h, cz + h, 0, { d: 1.5 }); box(cx - h, cx + h, TOP + 1, TOP + 5, cz + s * h, cz + s * (h + 0.6), 0, { d: 1.5 }); } light(cx - h, cx + h, TOP + 5, TOP + 5.1, cz - h, cz + h, [3.6, 5.4, 6.6]); E.holes.push([cx, cz, h]); }
for (let i = 1; i < 7; i++) { const x = -HALF + i * C; box(x - 0.7, x + 0.7, TOP - 1.8, TOP, -HALF, HALF, 0, { d: 1.6 }); box(-HALF, HALF, TOP - 1.3, TOP, x - 0.6, x + 0.6, 0, { d: 1.6 }); }
/* columns where the beams cross */
const COL = []; for (let i = 1; i < 7; i++) for (let j = 1; j < 7; j++) { if (rnd() < 0.12) continue; const x = -HALF + i * C, z = -HALF + j * C, w = rr(1.15, 1.6); COL.push([x, z, w]); box(x - w, x + w, FLOOR, TOP - 1.8, z - w, z + w, 0, { d: 2.4 }); box(x - w - 0.7, x + w + 0.7, TOP - 4.2, TOP - 1.8, z - w - 0.7, z + w + 0.7, 0, { d: 1.8 }); box(x - w - 0.35, x + w + 0.35, FLOOR, 1.15, z - w - 0.35, z + w + 0.35, 1, { d: 3 }); }
/* islands in the middle of the cells, one in every cell */
const L = 0.5, HI = 1.75, node = {}, key = (i, j) => `${i},${j}`; const VALVE = { '0,5': 1, '6,4': 1, '1,1': 1, '5,0': 1, '3,3': 1 }, SKIP = new Set(['2,2', '4,4', '6,6', '0,0']);
for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) { if (SKIP.has(key(i, j))) continue; const v = !!VALVE[key(i, j)], st = i === 3 && j === 6, end = i === 3 && j === 0, hi = !st && !end && (v || (i + j) % 2 === 0), s = v ? 2.6 : st || end ? 2.8 : rr(1.6, 2.2); const x = end || st ? 0 : -60 + i * C + rr(-2.6, 2.6), z = end ? -HALF + 6 : -60 + j * C + rr(-2.6, 2.6); node[key(i, j)] = { i, j, x, z, s, hi, v, st, end, n: [] }; }
for (const n of Object.values(node)) { box(n.x - n.s, n.x + n.s, FLOOR, n.hi ? HI : L, n.z - n.s, n.z + n.s, 1); if (n.end) box(-1.6, 1.6, 0.1, L, -HALF, n.z - n.s, 1); }
/* links */
const link = [], par = {}; const root = (k) => (par[k] === undefined || par[k] === k ? k : (par[k] = root(par[k]))); const all = []; for (const n of Object.values(node)) for (const [di, dj] of [[1, 0], [0, 1]]) { const m = node[key(n.i + di, n.j + dj)]; if (m) all.push([n, m, di, rnd()]); }
all.sort((a, b) => a[3] - b[3]); const extra = []; for (const l of all) { const a = root(key(l[0].i, l[0].j)), b = root(key(l[1].i, l[1].j)); if (a !== b) { par[a] = b; link.push(l); } else extra.push(l); } for (const l of extra) if (rnd() < 0.62) link.push(l);
const ST = ['solid', 'narrow', 'gaps', 'pads', 'sink', 'gaps', 'narrow', 'raft', 'pads', 'solid']; let q = 0; const route = [];
const pier = (x, z, w = 0.28) => box(x - w, x + w, FLOOR, 0.16, z - w, z + w, 0, { d: 2 });
for (const [a, b, h] of link) { // h = 1: along x, else along z. Path: out of a, across, into b
  const first = a.st || b.st, sty = first ? 'solid' : ST[q++ % ST.length], w = sty === 'narrow' ? 0.27 : 0.45, wp = [];
  const P = h ? (u, v) => [u, v] : (u, v) => [v, u]; const au = h ? a.x : a.z, av = h ? a.z : a.x, bu = h ? b.x : b.z, bv = h ? b.z : b.x; let u0 = au + a.s, u1 = bu - b.s;
  const seg = (ua, ub, va, vb, y = L, m = 1) => { const [x0, z0] = P(ua, va), [x1, z1] = P(ub, vb); return box(x0, x1, y - 0.36, y, z0, z1, m); };
  // steps up to a high island
  const step = (u, v) => { const [x, z] = P(u, v); box(x - 0.75, x + 0.75, FLOOR, 1.13, z - 0.75, z + 0.75, 1); return [x, z, 1.13]; };
  let sa = null, sb = null; if (a.hi) { sa = step(u0 + 0.75, av); u0 += 1.5; } if (b.hi) { sb = step(u1 - 0.75, bv); u1 -= 1.5; }
  const mid = (u0 + u1) / 2; if (sa) wp.push(sa);
  const run = (ua, ub, v, along) => { // a straight stretch from ua to ub (along = the main direction) at the cross position v
    const Q = along ? (u, c) => P(u, c) : (u, c) => P(c, u), dir = Math.sign(ub - ua) || 1, len = Math.abs(ub - ua); const bx = (p, r, ww, y = L) => { const [x0, z0] = Q(p, v - ww), [x1, z1] = Q(r, v + ww); return box(x0, x1, y - 0.36, y, z0, z1, 1); };
    if (len < 0.3) return; if (sty === 'solid' || sty === 'narrow' || len < 4.5) { bx(ua, ub, w); for (let t = 2; t < len; t += 5) pier(...Q(ua + dir * t, v), Math.min(0.26, w - 0.03)); wp.push([...Q(ub - dir * Math.min(0.1, len / 2), v), L]); return; }
    if (sty === 'gaps') { const n = Math.max(2, Math.round(len / 4.6)), g = 1.75, l = (len - g * (n - 1)) / n; for (let k = 0; k < n; k++) { const s = ua + dir * k * (l + g); bx(s, s + dir * l, w); pier(...Q(s + dir * l / 2, v), 0.3); wp.push([...Q(s + dir * Math.min(0.4, l / 2), v), L, k ? 1 : 0]); wp.push([...Q(s + dir * (l - 0.1), v), L]); } return; }
    const g = 1.55, s = 0.72, n = Math.max(1, Math.ceil(len / (s * 2 + 2.05))), sp = len / n; for (let k = 0; k < n; k++) { const [x, z] = Q(ua + dir * sp * (k + 0.5), v); if (sty === 'sink') E.sink.push([+x.toFixed(2), L, +z.toFixed(2), s * 2]); else if (sty === 'raft' && k % 2) { E.raft.push([+x.toFixed(2), L - 0.08, +z.toFixed(2), 1.9, along === !!h ? 0 : 1, 0.8, +rr(0.6, 0.9).toFixed(2), h ? 1 : 0]); } else { box(x - s, x + s, 0.08, L, z - s, z + s, 1); pier(x, z, 0.4); } wp.push([x, z, L, 1]); }
  };
  run(u0, mid + (Math.abs(bv - av) > 0.4 ? w : 0), av, true); if (Math.abs(bv - av) > 0.4) { const j = Math.sign(bv - av); const [x0, z0] = P(mid - w, av), [x1, z1] = P(mid + w, av); void x0; void z0; void x1; void z1; box(...(() => { const [p, r] = P(mid - 0.62, av - 0.62), [s, t] = P(mid + 0.62, av + 0.62); return [p, s, L - 0.36, L, r, t]; })(), 1); box(...(() => { const [p, r] = P(mid - 0.62, bv - 0.62), [s, t] = P(mid + 0.62, bv + 0.62); return [p, s, L - 0.36, L, r, t]; })(), 1); { const [px, pz] = P(mid, av), [rx, rz] = P(mid, bv); pier(px, pz, 0.35); pier(rx, rz, 0.35); wp.push([px, pz, L, 1]); if (Math.abs(bv - av) > 1.3) { const c = P(mid - 0.4, av + j * 0.6), d = P(mid + 0.4, bv - j * 0.6); box(c[0], d[0], L - 0.36, L, c[1], d[1], 1); } wp.push([rx, rz, L, 1]); } }
  run(mid - (Math.abs(bv - av) > 0.4 ? w : 0), u1, bv, true); if (sb) wp.push(sb);
  void seg; const A = [a.x, a.z, a.hi ? HI : L], Z = [b.x, b.z, b.hi ? HI : L]; const edge = { a: key(a.i, a.j), b: key(b.i, b.j), sty, wp: [A, ...wp, Z] }; route.push(edge);
}
/* things on the islands */
for (const n of Object.values(node)) { const y = n.hi ? HI : L; if (n.v) { E.valves.push([+n.x.toFixed(2), y, +n.z.toFixed(2)]); box(n.x - 0.16, n.x + 0.16, y, y + 0.95, n.z - 0.16, n.z + 0.16, 4, { d: 6 }); continue; }
  if ((n.hi && rnd() < 0.8) || n.st || n.end) { const lx = n.x + n.s - 0.35, lz = n.z + n.s - 0.35; box(lx - 0.06, lx + 0.06, y, y + 2.9, lz - 0.06, lz + 0.06, 4, { d: 5 }); box(lx - 0.75, lx + 0.06, y + 2.84, y + 2.9, lz - 0.05, lz + 0.05, 4, { d: 5 }); light(lx - 0.85, lx - 0.45, y + 2.76, y + 2.82, lz - 0.2, lz + 0.2, [115, 74, 33]); E.lamps.push([+(lx - 0.65).toFixed(2), +(y + 2.72).toFixed(2), +lz.toFixed(2)]); }
  else if (!n.hi && !n.st && rnd() < 0.55) E.balls.push([+n.x.toFixed(2), y, +n.z.toFixed(2)]); }
const st = node['3,6'], en = node['3,0']; E.start = [st.x, L, st.z]; E.gate = [GX, L, -HALF, GW, GH]; E.exit = [GX, L, -HALF - 9]; E.end = [en.x, L, en.z]; E.cols = COL.map((c) => c.map((v) => +v.toFixed(2))); E.isl = Object.values(node).map((n) => [+n.x.toFixed(2), +n.z.toFixed(2), +n.s.toFixed(2), n.hi ? 1 : 0]);
fs.mkdirSync('data', { recursive: true }); fs.writeFileSync('data/level.txt', `${B.length}\n` + B.map((b) => [...b.a, ...b.b, b.m, 0, ...(b.e ?? [0, 0, 0]), b.d].join(' ')).join('\n') + '\n');
fs.writeFileSync('public/level.json', JSON.stringify({ boxes: B.map((b) => [...b.a, ...b.b].map((v) => +v.toFixed(3)).concat(b.m)), ent: E })); fs.writeFileSync('data/route.json', JSON.stringify({ edges: route, start: '3,6', end: '3,0', valves: Object.keys(VALVE) }));
let area = 0; for (const b of B) if (b.d) { const s = [0, 1, 2].map((k) => b.b[k] - b.a[k]); area += 2 * (s[0] * s[1] + s[1] * s[2] + s[0] * s[2]) * b.d * b.d; } console.log('boxes', B.length, 'islands', Object.keys(node).length, 'links', link.length, 'max texels', Math.round(area / 1000) + 'k', 'sink', E.sink.length, 'raft', E.raft.length);
