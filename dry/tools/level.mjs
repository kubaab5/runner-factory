// The whole building as axis-aligned boxes. d runs forward (z = -d). Writes data/level.txt for the light baker and public/level.json for the game.
import fs from 'fs';
const B = [], Lt = [], Z = [], E = { sink: [], move: [], chairs: [], balls: [], cps: [], signs: [], ladders: [] };
let zone = 0;
// materials: 0 white tile, 1 blue tile, 2 pool floor aqua, 3 plaster ceiling, 4 yellow tile, 5 light, 6 metal/white plastic, 7 dark green tile, 8 red
const box = (x0, x1, y0, y1, d0, d1, m = 0, o = {}) => { const b = { a: [Math.min(x0, x1), y0, -Math.max(d0, d1)], b: [Math.max(x0, x1), y1, -Math.min(d0, d1)], m, z: zone, ...o }; B.push(b); return b; };
const light = (x0, x1, y0, y1, d0, d1, rgb) => { box(x0, x1, y0, y1, d0, d1, 5, { e: rgb, ghost: 1 }); };
const DEPTH = -2.6, DAY = [15, 17.5, 19], WARM = [15, 12.4, 8.6], COLD = [8.6, 12, 13.5];
const wallWithDoor = (x0, x1, y0, y1, d0, d1, dx, dw, dy0, dy1, m) => { // wall across the way with an opening
  box(x0, dx - dw / 2, y0, y1, d0, d1, m); box(dx + dw / 2, x1, y0, y1, d0, d1, m); box(dx - dw / 2, dx + dw / 2, dy1, y1, d0, d1, m); box(dx - dw / 2, dx + dw / 2, y0, dy0, d0, d1, m);
};
function hall(name, d0, d1, x0, x1, h, o) {
  zone++; const t = 0.4; Z.push({ name, d0, d1, x0, x1, h, dark: o.dark ?? 0 });
  const wm = o.wall ?? 0;
  box(x0 - t, x1 + t, DEPTH - t, DEPTH, d0 - t, d1 + t, 2);
  if (!o.left) box(x0 - t, x0, DEPTH, h, d0 - t, d1 + t, wm); if (!o.right) box(x1, x1 + t, DEPTH, h, d0 - t, d1 + t, wm);
  if (!o.noTop) box(x0 - t, x1 + t, h, h + t, d0 - t, d1 + t, o.top ?? 3);
  wallWithDoor(x0, x1, DEPTH, h, d0 - t, d0, o.in ?? 0, 1.8, 0.3, 2.7, wm); wallWithDoor(x0, x1, DEPTH, h, d1, d1 + t, o.out ?? 0, 1.8, o.outY ?? 0.3, (o.outY ?? 0.3) + 2.4, wm);
  box((o.in ?? 0) - 2.2, (o.in ?? 0) + 2.2, DEPTH, 0.3, d0, d0 + 2.4, 0); if (o.outY === undefined) box((o.out ?? 0) - 2.2, (o.out ?? 0) + 2.2, DEPTH, 0.3, d1 - 2.4, d1, 0);
  // blue band above the water line, like in real pools
  box(x0, x0 + 0.03, 0.02, 0.32, d0, d1, 1); box(x1 - 0.03, x1, 0.02, 0.32, d0, d1, 1);
}
function corridor(d0, d1, x, y = 0.3, lit = WARM) {
  box(x - 1.3, x + 1.3, y - 0.4, y, d0, d1, 0); box(x - 1.7, x - 1.3, y - 0.4, y + 3.1, d0, d1, 0); box(x + 1.3, x + 1.7, y - 0.4, y + 3.1, d0, d1, 0); box(x - 1.7, x + 1.7, y + 2.7, y + 3.1, d0, d1, 3);
  const m = (d0 + d1) / 2; light(x - 0.55, x + 0.55, y + 2.66, y + 2.71, m - 0.3, m + 0.3, lit);
  E.cps.push({ x, y, d: m, z: zone });
}
// path pieces go down to the pool floor
const wall = (x0, x1, d0, d1, y = 0.36, m = 0) => box(x0, x1, DEPTH, y, d0, d1, m);
const col = (x, d, h, w = 0.7, m = 0) => box(x - w / 2, x + w / 2, DEPTH, h, d - w / 2, d + w / 2, m);

/* 0: changing room */
zone = 0; Z.push({ name: 'Раздевалка', d0: 0, d1: 10, x0: -3, x1: 3, h: 3, dark: 0 });
box(-3.4, 3.4, -0.1, 0.3, -0.4, 10.4, 0); box(-3.4, -3, 0.3, 3.3, -0.4, 10, 0); box(3, 3.4, 0.3, 3.3, -0.4, 10, 0); box(-3.4, 3.4, 0.3, 3.3, -0.8, -0.4, 7); box(-3.4, 3.4, 3.3, 3.7, -0.8, 10.4, 3);
box(-3.4, -0.9, 0.3, 3.3, 10, 10.4, 0); box(0.9, 3.4, 0.3, 3.3, 10, 10.4, 0); box(-0.9, 0.9, 2.7, 3.3, 10, 10.4, 0);
for (let i = 0; i < 6; i++) box(-3, -2.4, 0.3, 2.2, 1 + i * 0.92, 1.88 + i * 0.92, 1); // lockers
box(1.7, 2.3, 0.68, 0.78, 1.5, 5.5, 6); box(1.8, 1.95, 0.3, 0.68, 1.7, 1.85, 6); box(1.8, 1.95, 0.3, 0.68, 5.1, 5.25, 6);
light(-0.6, 0.6, 3.26, 3.31, 2, 3.2, WARM); light(-0.6, 0.6, 3.26, 3.31, 6.5, 7.7, WARM);
E.cps.push({ x: 0, y: 0.3, d: 2, z: 0 });
corridor(10.4, 13.6, 0); E.cps.pop();

/* 1: paddling pool. Big daylight windows, teaches walking and jumping */
hall('Лягушатник', 14, 44, -8, 8, 6, { left: 1 });
box(-8.4, -8, DEPTH, 1.6, 13.6, 44.4, 0); box(-8.4, -8, 4.9, 6, 13.6, 44.4, 0);
for (let i = 0; i <= 5; i++) box(-8.4, -8, 1.6, 4.9, 13.6 + i * 5.96, 14.6 + i * 5.96, 0);
light(-9, -8.95, 1.4, 5.2, 13.6, 44.4, DAY);
for (const d of [20, 28, 36]) { col(-4.6, d, 6); col(4.6, d, 6); }
wall(-0.6, 0.6, 16.4, 21); wall(-0.6, 0.6, 21.9, 23.6); wall(0.6, 2.4, 24.6, 26.2, 0.36, 4); wall(-1, 0.6, 27.2, 28.8, 0.36, 4); wall(-0.9, -0.35, 29.7, 35); wall(-0.9, 2.2, 35, 35.55); wall(1.65, 2.2, 35.55, 38.4); wall(0.2, 1.8, 39.2, 40.8, 0.36, 4);
light(-1, 1, 5.95, 6.01, 27, 31, [6, 6.6, 6.8]);
E.balls.push([2, 0.36, 25.4]);
corridor(44.4, 49.6, 0);

/* 2: lanes. The lifeguard sits here */
hall('Дорожки', 50, 88, -7, 7, 7, { wall: 0, out: -2 });
for (const d of [57, 65, 73, 81]) for (const x of [-3.5, 3.5]) light(x - 0.9, x + 0.9, 6.95, 7.01, d - 1.4, d + 1.4, COLD);
wall(-0.2, 0.2, 52.4, 58); wall(-3.4, 0.2, 58, 58.4); wall(-3.4, -3, 58.4, 64); wall(-3.4, -0.4, 64, 64.4); wall(-0.6, 0.6, 65.2, 66.4, 0.36, 4); wall(-0.17, 0.17, 67.2, 72.5); wall(1, 2.4, 73, 74.4, 0.36, 4); wall(1.5, 1.84, 75.2, 80); wall(-2.2, 1.84, 80, 80.34); wall(-2.2, -1.8, 80.34, 85.6);
for (const d of [54, 70, 86]) { col(-5.6, d, 7, 0.8, 1); col(5.6, d, 7, 0.8, 1); }
box(4.2, 7, DEPTH, 0.3, 66.6, 70.4, 0);
E.chairs.push([5.4, 0.3, 68.5]); E.balls.push([-3.2, 0.36, 61.5], [1.7, 0.36, 73.7]);
corridor(88.4, 95.6, -2);

/* 3: sinking tiles, low and warm */
hall('Тонущий пол', 96, 126, -5, 5, 3.8, { wall: 4, in: -2, out: 2 });
for (const [x, d] of [[-3, 101], [2.6, 108], [-2.6, 115], [3, 121]]) light(x - 0.8, x + 0.8, 3.75, 3.81, d - 0.8, d + 0.8, WARM);
for (const [x, d] of [[-2, 99.4], [-1.4, 101.6], [0.2, 103.4], [1.8, 105], [2, 107.2]]) E.sink.push([x, 0.36, d, 1.15]);
wall(1.2, 3, 108.4, 110.2, 0.36, 0);
for (const [x, d] of [[1.2, 111.7], [-0.6, 113], [-2.4, 114.3], [-2.4, 116.6], [-0.8, 118], [0.9, 119.4], [2, 121.4]]) E.sink.push([x, 0.36, d, 1.0]);
E.balls.push([2.1, 0.36, 109.3]);
for (const d of [104, 118]) { col(-4.2, d, 3.8, 0.6, 4); col(4.2, d, 3.8, 0.6, 4); }
corridor(126.4, 131.6, 2);

/* 4: waves */
hall('Волны', 132, 172, -9, 9, 8, { in: 2, out: 0, right: 1 });
box(9, 9.4, DEPTH, 3, 131.6, 172.4, 0); box(9, 9.4, 6.4, 8, 131.6, 172.4, 0); for (let i = 0; i <= 5; i++) box(9, 9.4, 3, 6.4, 131.6 + i * 7.96, 132.6 + i * 7.96, 0);
light(9.9, 9.95, 2.8, 6.8, 131.6, 172.4, [16, 15, 12.5]);
wall(1.7, 2.3, 134.4, 140); wall(1, 3, 140, 142, 1.05, 1); wall(1.7, 2.3, 142, 148); wall(-1.4, 2.3, 148, 148.6); wall(-2.4, -0.8, 148.6, 150.4, 1.05, 1); wall(-1.9, -1.4, 150.4, 157); wall(-2.6, -0.8, 157, 158.8, 1.05, 1); wall(-0.9, -0.4, 159.6, 166); wall(-0.9, 0.3, 166, 166.6); wall(-0.2, 0.3, 166.6, 169.6);
for (const d of [138, 150, 162]) { col(-6.5, d, 8, 0.9, 0); col(6, d, 8, 0.9, 0); }
light(-1.4, 1.4, 7.95, 8.01, 150, 154, [5, 5.6, 6]);
E.balls.push([-1.6, 1.05, 149.5]);
corridor(172.4, 177.6, 0);

/* 5: no light */
hall('Без света', 178, 212, -6, 6, 5, { wall: 7, dark: 1, out: 0 });
light(-5.98, -5.93, 1.2, 1.7, 193, 193.5, [14, 1.2, 0.8]); light(5.93, 5.98, 1.2, 1.7, 203, 203.5, [14, 1.2, 0.8]); light(-0.4, 0.4, 4.95, 5.01, 187, 187.5, [3, 4.2, 5]); light(-0.9, 0.9, 2.76, 2.82, 211.95, 212, [1, 8, 3]);
wall(-0.2, 0.2, 180.4, 184); wall(-0.2, 2.6, 184, 184.4); wall(2.2, 2.6, 184.4, 188.4); wall(-0.6, 0.8, 197.4, 198.8, 0.36, 7); wall(-0.2, 0.2, 205, 209.6); wall(-3, -1.6, 192.2, 193.6, 0.36, 7);
E.move.push([1.6, 0.36, 190.4, 1.5, 1.6, 2.2, 0.8], [-1, 0.36, 195.6, 1.4, 1.2, 2.4, 0.7], [0, 0.36, 200.8, 1.5, 2.2, 2.4, 0.9], [0, 0.36, 203.6, 1.4, 1.6, 2.4, 1.15]);
E.chairs.push([4.9, 0.3, 197.8]); box(4, 6, DEPTH, 0.3, 196.4, 199.6, 7); E.balls.push([2.4, 0.36, 187.6], [-2.4, 0.36, 192.9]);
for (const d of [186, 200]) col(-4.4, d, 5, 0.7, 7);
corridor(212.4, 219.6, 0, 0.3, COLD);

/* 6: the well. The water rises */
hall('Колодец', 220, 236, -8, 8, 25, { outY: 21.3, top: 3 });
Z[Z.length - 1].rise = 1;
{ // a spiral of ledges along the walls
  const P = []; let y = 0.36; const pts = []; const r = 6.1, cx = 0, cd = 228;
  for (let k = 0; k < 40; k++) { const s = (k * 0.0545 + 0.56) % 1, q = s * 4, i = Math.floor(q), f = q - i; const c = [[-r, -r], [r, -r], [r, r], [-r, r]], a = c[i], b = c[(i + 1) % 4]; y += k ? 0.5 : 0.2; pts.push([cx + a[0] + (b[0] - a[0]) * f, cd + a[1] + (b[1] - a[1]) * f, y]); }
  void P; globalThis.SP = pts;
}
for (let i = 0; i < 5; i++) light(-7.97, -7.92, 3 + i * 4.4, 3.5 + i * 4.4, 224, 232, [7, 9, 10]);
for (let i = 0; i < 5; i++) light(7.92, 7.97, 5 + i * 4.4, 5.5 + i * 4.4, 224, 232, [7, 9, 10]);
light(-3, 3, 24.95, 25.01, 225, 231, [13, 15, 16]);
col(0, 228, 25, 2.2, 1);
{ // steps start at the landing and climb clockwise; the last one is level with the exit
  const N = 34, y0 = 0.62, y1 = 21.3, s0 = [0, 223.4]; let i = 0; const ring = (t) => { const L = 11.6, p = ((t % 4) + 4) % 4, e = Math.floor(p), f = (p - e) * L - L / 2; return e === 0 ? [f, 228 - L / 2] : e === 1 ? [L / 2, 228 + f] : e === 2 ? [-f, 228 + L / 2] : [-L / 2, 228 - f]; };
  void s0; const T = 0.62, step = (4 * 2 + 1.88 + 0) / N * 1; void step;
  const total = 6; // ring units (4 = one full turn)
  for (i = 0; i < N - 1; i++) { const [x, d] = ring(T + (total - 0.12) * (i / (N - 1))), y = y0 + (y1 - y0) * (i / (N - 1)), big = i % 7 === 6; const w = big ? 1.0 : 0.72; box(x - w, x + w, y - 0.28, y, d - w, d + w, big ? 4 : 0); }
  box(-0.95, 0.95, 21.02, 21.3, 232.9, 236, 4);
}
corridor(236.4, 241.6, 0, 21.3, DAY);
/* the way out */
zone++; Z.push({ name: 'Выход', d0: 242, d1: 250, x0: -4, x1: 4, h: 26, dark: 0 });
box(-4.4, 4.4, 20.9, 21.3, 241.6, 250.4, 0); box(-4.4, -4, 21.3, 26, 241.6, 250.4, 0); box(4, 4.4, 21.3, 26, 241.6, 250.4, 0); box(-4.4, 4.4, 26, 26.4, 241.6, 250.4, 3); wallWithDoor(-4, 4, 21.3, 26, 241.6, 242, 0, 1.8, 21.3, 23.7, 0);
light(-4, 4, 21.3, 26, 250.3, 250.35, [22, 23, 22]);
E.exit = [0, 21.3, 248];

const tag = B.map((b, i) => ({ ...b, i }));
fs.writeFileSync('data/level.txt', `${tag.length}\n` + tag.map((b) => [...b.a, ...b.b, b.m, b.z, ...(b.e ?? [0, 0, 0])].join(' ')).join('\n') + '\n');
fs.writeFileSync('public/level.json', JSON.stringify({ zones: Z, boxes: tag.map((b) => [...b.a, ...b.b].map((v) => +v.toFixed(3)).concat(b.m, b.z)), ent: E }));
console.log('boxes', B.length, 'zones', Z.length, 'cps', E.cps.length);
