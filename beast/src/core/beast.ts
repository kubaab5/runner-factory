/* A beast is what the player drew: the first line is the body, every other line is a limb.
   Units are pad units (the drawing pad is PAD x PAD), y points down. */
export interface P { x: number; y: number }
export interface Limb { pts: P[]; leg: boolean; hip: P }
export interface Beast { body: P[]; limbs: Limb[]; color: number; name: string }

export const PAD = 4;
export const INK = 15;
export const MAX_LIMBS = 8;

export const dist = (a: P, b: P) => Math.hypot(a.x - b.x, a.y - b.y);
export const polyLen = (p: P[]) => p.reduce((s, q, i) => (i ? s + dist(q, p[i - 1]) : 0), 0);

export function rdp(p: P[], eps: number): P[] {
  if (p.length < 3) return p.slice();
  const a = p[0], b = p[p.length - 1], l = dist(a, b);
  let k = 0, m = -1;
  for (let i = 1; i < p.length - 1; i++) {
    const d = l < 1e-6 ? dist(p[i], a) : Math.abs((b.x - a.x) * (a.y - p[i].y) - (a.x - p[i].x) * (b.y - a.y)) / l;
    if (d > m) (m = d), (k = i);
  }
  if (m <= eps) return [a, b];
  return [...rdp(p.slice(0, k + 1), eps).slice(0, -1), ...rdp(p.slice(k), eps)];
}
/** simplify until there are at most n points */
export function simplify(p: P[], n: number): P[] {
  let e = 0.03, r = rdp(p, e);
  while (r.length > n) r = rdp(p, (e *= 1.35));
  return r;
}
export function nearest(poly: P[], q: P, closed: boolean): P {
  let best = poly[0], bd = Infinity;
  const n = closed ? poly.length : poly.length - 1;
  for (let i = 0; i < Math.max(1, n); i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy || 1e-9;
    const t = Math.max(0, Math.min(1, ((q.x - a.x) * dx + (q.y - a.y) * dy) / l2));
    const c = { x: a.x + dx * t, y: a.y + dy * t }, d = dist(c, q);
    if (d < bd) (bd = d), (best = c);
  }
  return best;
}
export function bbox(p: P[]) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const q of p) (x0 = Math.min(x0, q.x)), (y0 = Math.min(y0, q.y)), (x1 = Math.max(x1, q.x)), (y1 = Math.max(y1, q.y));
  return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
}
export const reach = (l: { pts: P[]; hip: P }) => l.pts.reduce((m, q) => Math.max(m, dist(q, l.hip)), 0);

export function toLimb(raw: P[], body: P[], fast = false): Limb {
  const s = fast ? raw : simplify(raw, 8);
  const a = s[0], b = s[s.length - 1];
  const na = nearest(body, a, true), nb = nearest(body, b, true);
  const pts = dist(na, a) <= dist(nb, b) ? s.slice() : s.slice().reverse();
  const hip = nearest(body, pts[0], true);
  // the limb is pulled to the body so that nothing hangs in the air
  const dx = hip.x - pts[0].x, dy = hip.y - pts[0].y;
  const moved = pts.map((q) => ({ x: q.x + dx, y: q.y + dy }));
  const bb = bbox(body);
  const lowest = moved.reduce((m, q) => Math.max(m, q.y), -Infinity);
  const highest = moved.reduce((m, q) => Math.min(m, q.y), Infinity);
  const leg = lowest > bb.y1 - bb.h * 0.12 && lowest - hip.y > (hip.y - highest) * 0.8;
  return { pts: moved, hip, leg };
}

/** Build a beast from raw strokes. Without legs it grows two stubs, so nobody gets stuck on the first try. */
export function makeBeast(strokes: P[][], color: number, name = ''): Beast {
  const raw = strokes[0];
  let body = simplify(raw, 22);
  let bb = bbox(body);
  if (bb.w < 0.5 && bb.h < 0.5) {
    const c = { x: bb.cx, y: bb.cy };
    body = Array.from({ length: 10 }, (_, i) => ({ x: c.x + Math.cos((i / 10) * 6.283) * 0.45, y: c.y + Math.sin((i / 10) * 6.283) * 0.4 }));
    bb = bbox(body);
  }
  const shift = (q: P) => ({ x: q.x - bb.cx, y: q.y - bb.cy });
  const b = body.map(shift);
  const limbs = strokes.slice(1, 1 + MAX_LIMBS).filter((s) => polyLen(s) > 0.18).map((s) => toLimb(s.map(shift), b));
  if (!limbs.some((l) => l.leg)) {
    for (const k of [-0.28, 0.28]) {
      const hip = nearest(b, { x: k * bb.w, y: bb.h }, true);
      limbs.push({ hip, leg: true, pts: [hip, { x: hip.x, y: hip.y + 0.55 }] });
    }
  }
  const beast = { body: b, limbs, color, name };
  beast.name = name || autoName(beast);
  return beast;
}

export interface Stats { speed: number; climb: number; fly: number }
export function stats(b: Beast): Stats {
  const legs = b.limbs.filter((l) => l.leg);
  const r = legs.reduce((s, l) => s + reach(l), 0) / Math.max(1, legs.length);
  const c = (v: number) => Math.max(1, Math.min(10, Math.round(v)));
  return { speed: c(3 + r * 3.2 + (legs.length > 1 ? 1 : 0)), climb: c(r * 4.2 + legs.length), fly: c(1 + wing(b) * 9) };
}
/** 0..1: how much the upper lines help in the air */
export const wing = (b: Beast) => Math.min(1, b.limbs.filter((l) => !l.leg).reduce((s, l) => s + polyLen(l.pts), 0) / 4.5);

/* ---------- names ---------- */
const A = ['Кривой', 'Шустрый', 'Лысый', 'Гордый', 'Тухлый', 'Дерзкий', 'Сонный', 'Бешеный', 'Мятый', 'Подозрительный', 'Квадратный', 'Нервный', 'Уволенный', 'Голодный', 'Великий', 'Безработный'];
const N = ['Пельмень', 'Кабачок', 'Шнурок', 'Батон', 'Гусь', 'Утюг', 'Чебурек', 'Пылесос', 'Огурец', 'Барсук', 'Тапок', 'Крендель', 'Носок', 'Шашлык', 'Валенок', 'Паштет'];
const AE = ['Crooked', 'Speedy', 'Bald', 'Proud', 'Stinky', 'Cheeky', 'Sleepy', 'Furious', 'Crumpled', 'Suspicious', 'Square', 'Nervous', 'Fired', 'Hungry', 'Mighty', 'Unemployed'];
const NE = ['Dumpling', 'Zucchini', 'Shoelace', 'Baguette', 'Goose', 'Toaster', 'Burrito', 'Vacuum', 'Pickle', 'Badger', 'Slipper', 'Pretzel', 'Sock', 'Kebab', 'Potato', 'Noodle'];
let lang: 'ru' | 'en' = 'en';
export const setNameLang = (l: 'ru' | 'en') => (lang = l);
export function autoName(b: Beast): string {
  let h = 7;
  for (const q of [...b.body, ...b.limbs.flatMap((l) => l.pts)]) h = (Math.imul(h, 31) + Math.round(q.x * 50) * 7 + Math.round(q.y * 50)) >>> 0;
  const i = h % 16, j = (h >>> 6) % 16;
  return lang === 'ru' ? `${A[i]} ${N[j]}` : `${AE[i]} ${NE[j]}`;
}

/* ---------- link code: the whole drawing fits in a link ---------- */
const S = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
const q = (v: number) => Math.max(0, Math.min(63, Math.round(((v + PAD) / (2 * PAD)) * 63 * 1)));
const fine = (v: number) => { const k = Math.max(0, Math.min(4095, Math.round(((v + PAD) / (2 * PAD)) * 4095))); return S[k >> 6] + S[k & 63]; };
export function encode(b: Beast): string {
  void q;
  const line = (p: P[]) => S[p.length] + p.map((v) => fine(v.x) + fine(v.y)).join('');
  return '1' + S[b.color & 63] + S[b.limbs.length] + line(b.body) + b.limbs.map((l) => line(l.pts)).join('');
}
export function decode(s: string, name = ''): Beast | null {
  try {
    let i = 0;
    const n = () => { const k = S.indexOf(s[i++] ?? '!'); if (k < 0) throw 0; return k; };
    if (s[i++] !== '1') return null;
    const color = n(), cnt = n();
    if (cnt > MAX_LIMBS + 2) return null;
    const co = () => ((n() * 64 + n()) / 4095) * 2 * PAD - PAD;
    const line = () => { const c = n(); if (c < 2 || c > 30) throw 0; return Array.from({ length: c }, () => ({ x: co(), y: co() })); };
    const body = line();
    const limbs = Array.from({ length: cnt }, () => toLimb(line(), body, true));
    const b = { body, limbs, color, name };
    b.name = name || autoName(b);
    return b;
  } catch {
    return null;
  }
}
