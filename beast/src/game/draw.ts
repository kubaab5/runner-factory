/* Everything looks hand-drawn: lines wobble between three jittered copies, like a flip-book. */
import { bbox, dist, type Beast, type P } from '../core/beast';
import { Rng } from '../core/rng';
import type { Racer } from './race';
import type { Track } from './track';

type C = CanvasRenderingContext2D;
export const COLORS = ['#ff6b57', '#ff9f1c', '#3aa7ff', '#7b61ff', '#35b86b', '#ffd23f', '#b98a5a', '#ff7ac6', '#20c5b5', '#e63946', '#9be15d', '#5b6b8c'];
export const EYES = 6;
export const THEMES = [
  { bg: '#fdfbf4', grid: '#cfe3f5', ink: '#26283b', hill: '#eaf3e2', ground: '#fff6d8', hatch: '#d8c99a', acc: '#e4572e' },
  { bg: '#e2c79c', grid: '#d6b886', ink: '#3c2a1a', hill: '#d2b27f', ground: '#c89f66', hatch: '#a97f49', acc: '#b5331c' },
  { bg: '#23483f', grid: '#2b544a', ink: '#f3f6ee', hill: '#2d5b4f', ground: '#1b3a33', hatch: '#4a7a6c', acc: '#ffd23f' },
  { bg: '#1f4e8c', grid: '#2c60a3', ink: '#eaf3ff', hill: '#28599a', ground: '#173f75', hatch: '#5b8fd0', acc: '#ffd23f' },
];
export type Theme = (typeof THEMES)[number];

export const boil = () => Math.floor(performance.now() / 130) % 3;
const J: number[][] = [0, 1, 2].map((k) => { const r = new Rng(77 + k * 991); return Array.from({ length: 512 }, () => r.next() - 0.5); });

export function trace(c: C, p: P[], closed: boolean, f = boil(), amp = 0.045, off = 0) {
  const j = J[f];
  const g = (i: number) => ({ x: p[i].x + j[(i * 2 + off) & 511] * amp, y: p[i].y + j[(i * 2 + 1 + off) & 511] * amp });
  const n = p.length;
  c.beginPath();
  if (n < 3) { const a = g(0), b = g(n - 1); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); return; }
  if (closed) {
    const s = g(n - 1), z = g(0);
    c.moveTo((s.x + z.x) / 2, (s.y + z.y) / 2);
    for (let i = 0; i < n; i++) { const a = g(i), b = g((i + 1) % n); c.quadraticCurveTo(a.x, a.y, (a.x + b.x) / 2, (a.y + b.y) / 2); }
    c.closePath();
  } else {
    const a = g(0); c.moveTo(a.x, a.y);
    for (let i = 1; i < n - 1; i++) { const q = g(i), b = g(i + 1); c.quadraticCurveTo(q.x, q.y, i === n - 2 ? b.x : (q.x + b.x) / 2, i === n - 2 ? b.y : (q.y + b.y) / 2); }
  }
}
export function limb(c: C, p: P[], color: string, ink: string, w = 0.17, off = 0) {
  c.lineCap = c.lineJoin = 'round';
  trace(c, p, false, boil(), 0.04, off);
  c.strokeStyle = ink; c.lineWidth = w + 0.1; c.stroke();
  c.strokeStyle = color; c.lineWidth = w; c.stroke();
}
function inside(p: P[], x: number, y: number) { let r = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i].y > y !== p[j].y > y && x < ((p[j].x - p[i].x) * (y - p[i].y)) / (p[j].y - p[i].y) + p[i].x) r = !r; return r; }
const faces = new WeakMap<Beast, { x: number; y: number; r: number }>();
export function face(b: Beast) {
  let f = faces.get(b);
  if (f) return f;
  const bb = bbox(b.body);
  let best = -Infinity;
  f = { x: bb.w * 0.25, y: -bb.h * 0.1, r: 0.2 };
  for (let i = 1; i < 16; i++) for (let k = 1; k < 16; k++) {
    const x = bb.x0 + (bb.w * i) / 16, y = bb.y0 + (bb.h * k) / 16;
    if (!inside(b.body, x, y)) continue;
    let d = Infinity;
    for (const q of b.body) d = Math.min(d, dist(q, { x, y }));
    const s = Math.min(d, 0.34) * 3.2 + (x - bb.x0) / Math.max(0.6, bb.w) - ((y - bb.y0) / Math.max(0.6, bb.h)) * 0.75;
    if (s > best) (best = s), (f = { x, y, r: Math.max(0.15, Math.min(0.3, d * 0.62)) });
  }
  faces.set(b, f);
  return f;
}
export interface Mood { air: number; look: number; happy?: boolean; sad?: boolean; eye?: number }
export function drawBody(c: C, b: Beast, ink: string, m: Mood) {
  const col = COLORS[b.color % COLORS.length];
  trace(c, b.body, true);
  c.save();
  c.fillStyle = col; c.fill();
  c.clip();
  // marker hatching
  c.strokeStyle = 'rgba(255,255,255,.28)'; c.lineWidth = 0.09;
  const bb = bbox(b.body), f = boil();
  c.beginPath();
  for (let i = 0, x = bb.x0 - bb.h; x < bb.x1; x += 0.27, i++) { c.moveTo(x + J[f][i] * 0.06, bb.y1); c.lineTo(x + bb.h + J[f][i + 9] * 0.06, bb.y0); }
  c.stroke();
  c.restore();
  c.lineJoin = c.lineCap = 'round';
  trace(c, b.body, true); c.strokeStyle = ink; c.lineWidth = 0.11; c.stroke();
  drawFace(c, face(b), m);
}
function drawFace(c: C, f: { x: number; y: number; r: number }, m: Mood) {
  const now = performance.now(), blink = (now + f.x * 9000) % 3100 < 130 && m.air < 0.2;
  const e = m.eye ?? 0, R = f.r * (m.air > 0.25 ? 1.22 : 1);
  const one = (x: number, r: number) => {
    c.fillStyle = '#fff'; c.strokeStyle = '#1d1e2c'; c.lineWidth = 0.05;
    c.beginPath(); c.ellipse(x, f.y, r, blink ? r * 0.12 : r, 0, 0, 7); c.fill(); c.stroke();
    if (blink) return;
    c.fillStyle = '#1d1e2c';
    c.beginPath(); c.arc(x + r * 0.34 * m.look, f.y + r * (m.air > 0.25 ? 0.3 : 0.08) + Math.sin(now / 90 + x) * r * 0.05, r * (m.air > 0.25 ? 0.3 : 0.48), 0, 7); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(x + r * 0.45 * m.look, f.y - r * 0.12, r * 0.14, 0, 7); c.fill();
  };
  if (e === 2) one(f.x, R * 1.35);
  else if (e === 5) { one(f.x - R * 1.3, R * 0.75); one(f.x, R * 0.95); one(f.x + R * 1.25, R * 0.75); }
  else { one(f.x - R * 0.85, R); one(f.x + R * 0.95, R * 0.92); }
  c.strokeStyle = '#1d1e2c'; c.lineWidth = 0.075; c.lineCap = 'round';
  if (e === 1 || m.sad) { const k = m.sad ? -1 : 1; c.beginPath(); c.moveTo(f.x - R * 1.9, f.y - R * (1.35 + 0.35 * k)); c.lineTo(f.x - R * 0.2, f.y - R * (1.35 - 0.35 * k)); c.moveTo(f.x + R * 1.9, f.y - R * (1.35 + 0.35 * k)); c.lineTo(f.x + R * 0.3, f.y - R * (1.35 - 0.35 * k)); c.stroke(); }
  if (e === 3) { c.fillStyle = '#1d1e2c'; c.beginPath(); c.roundRect(f.x - R * 2, f.y - R * 0.75, R * 1.85, R * 1.35, R * 0.3); c.roundRect(f.x + R * 0.1, f.y - R * 0.75, R * 1.85, R * 1.35, R * 0.3); c.fill(); c.fillRect(f.x - R * 2, f.y - R * 0.75, R * 3.9, R * 0.3); c.fillStyle = 'rgba(255,255,255,.7)'; c.fillRect(f.x - R * 1.6, f.y - R * 0.35, R * 0.45, R * 0.16); c.fillRect(f.x + R * 0.5, f.y - R * 0.35, R * 0.45, R * 0.16); }
  if (e === 4) { c.beginPath(); for (const s of [-0.85, 0.95]) for (const a of [-0.5, 0, 0.5]) { c.moveTo(f.x + s * R + a * R, f.y - R); c.lineTo(f.x + s * R + a * R * 2, f.y - R * 1.5); } c.stroke(); }
  // mouth
  const my = f.y + R * 1.55, w = R * 0.95;
  c.beginPath();
  if (m.air > 0.25) { c.fillStyle = '#7a1626'; c.ellipse(f.x + R * 0.1, my + R * 0.15, w * 0.62, R * 0.62, 0, 0, 7); c.fill(); c.stroke(); }
  else if (m.sad) { c.arc(f.x, my + w * 0.7, w * 0.8, Math.PI * 1.2, Math.PI * 1.8); c.stroke(); }
  else if (m.happy) { c.fillStyle = '#7a1626'; c.arc(f.x, my - w * 0.4, w, 0.1, Math.PI - 0.1); c.closePath(); c.fill(); c.stroke(); }
  else { c.arc(f.x, my - w * 0.65, w, 0.45, Math.PI - 0.45); c.stroke(); }
}
/** still or idle beast in its own coordinates (postcard, preview, album) */
export function drawIdle(c: C, b: Beast, ink: string, m: Mood, k = 0) {
  const col = COLORS[b.color % COLORS.length];
  b.limbs.forEach((l, i) => {
    const a = Math.sin(performance.now() / (l.leg ? 170 : 90) + i * 1.9) * (l.leg ? 0.32 : 0.22) * k;
    c.save(); c.translate(l.hip.x, l.hip.y); c.rotate(a);
    limb(c, l.pts.map((p) => ({ x: p.x - l.hip.x, y: p.y - l.hip.y })), col, ink, 0.17, i * 20);
    c.restore();
  });
  drawBody(c, b, ink, m);
}
export function drawRacer(c: C, r: Racer, ink: string, m: Mood) {
  const col = COLORS[r.beast.color % COLORS.length], p = r.body.getPosition(), a = r.body.getAngle();
  const legs = (o: number) => r.legs.forEach((l, i) => { if (i % 2 !== o) return; const q = l.body.getPosition(); c.save(); c.translate(q.x, q.y); c.rotate(l.body.getAngle()); limb(c, l.pts, col, ink, 0.17, i * 20); c.restore(); });
  legs(1);
  c.save(); c.translate(p.x, p.y); c.rotate(a);
  r.beast.limbs.forEach((l, i) => { if (l.leg) return; c.save(); c.translate(l.hip.x, l.hip.y); c.rotate(Math.sin(r.flap + i) * (r.air > 0.1 ? 0.55 : 0.2)); limb(c, l.pts.map((q) => ({ x: q.x - l.hip.x, y: q.y - l.hip.y })), col, ink, 0.15, i * 20); c.restore(); });
  drawBody(c, r.beast, ink, m);
  c.restore();
  legs(0);
}

/* ---------- the world ---------- */
export class Scene {
  th: Theme;
  private lines: Path2D[][] = [];
  private fill: Path2D[] = [];
  private props: { x: number; k: number; s: number; d: number }[] = [];
  constructor(public tr: Track) {
    this.th = THEMES[tr.theme];
    const r = new Rng(tr.level * 131 + 5);
    for (const g of tr.ground) {
      const pts: P[] = [];
      g.forEach((p, i) => { if (!i) { pts.push(p); return; } const a = g[i - 1], n = Math.max(1, Math.round(dist(a, p) / 0.7)); for (let k = 1; k <= n; k++) pts.push({ x: a.x + ((p.x - a.x) * k) / n, y: a.y + ((p.y - a.y) * k) / n }); });
      this.lines.push([0, 1, 2].map((f) => { const d = new Path2D(); pts.forEach((p, i) => { const x = p.x + J[f][(i * 2) & 511] * 0.05, y = p.y + J[f][(i * 2 + 1) & 511] * 0.05; if (i) d.lineTo(x, y); else d.moveTo(x, y); }); return d; }));
      const d = new Path2D(); pts.forEach((p, i) => (i ? d.lineTo(p.x, p.y) : d.moveTo(p.x, p.y))); d.lineTo(pts[pts.length - 1].x, 30); d.lineTo(pts[0].x, 30); d.closePath();
      this.fill.push(d);
    }
    for (let x = -12; x < tr.length + 20; x += 2.2 + r.next() * 3) this.props.push({ x, k: r.int(6), s: 0.7 + r.next() * 0.7, d: r.next() < 0.55 ? 0.35 : 0.65 });
  }
  back(c: C, W: number, H: number, cx: number, cy: number, sc: number) {
    const th = this.th;
    c.fillStyle = th.bg; c.fillRect(0, 0, W, H);
    c.strokeStyle = th.grid; c.lineWidth = 1; c.beginPath();
    const g = sc * 0.7, ox = -((cx * sc * 0.25) % g), oy = -((cy * sc * 0.25) % g);
    for (let x = ox; x < W; x += g) { c.moveTo(x, 0); c.lineTo(x, H); }
    for (let y = oy; y < H; y += g) { c.moveTo(0, y); c.lineTo(W, y); }
    c.stroke();
    c.lineCap = c.lineJoin = 'round';
    for (const p of this.props) {
      const X = (p.x - cx) * p.d * sc + W / 2 + (p.d < 0.5 ? 40 : 0);
      if (X < -200 || X > W + 200) continue;
      c.save(); c.translate(X, H * (p.k < 2 ? 0.2 : 0.63) - cy * sc * 0.15 * p.d); c.scale(sc * p.s, sc * p.s);
      c.globalAlpha = p.d < 0.5 ? 0.3 : 0.42; c.strokeStyle = th.ink; c.lineWidth = 0.06; c.fillStyle = th.hill;
      prop(c, p.k); c.restore();
    }
  }
  /** called with the camera transform already set */
  world(c: C, x0: number, x1: number) {
    const th = this.th, f = boil(), t = performance.now() / 1000;
    c.lineCap = c.lineJoin = 'round';
    for (const z of this.tr.zones) {
      if (z.x1 < x0 || z.x0 > x1) continue;
      if (z.kind === 'boost') { c.strokeStyle = th.acc; c.lineWidth = 0.14; c.globalAlpha = 0.9; c.beginPath(); for (let x = z.x0; x < z.x1 - 0.3; x += 0.6) { const o = ((t * 2 + x) % 0.6); c.moveTo(x + o, z.y - 0.55); c.lineTo(x + o + 0.28, z.y - 0.3); c.lineTo(x + o, z.y - 0.05); } c.stroke(); c.globalAlpha = 1; }
      if (z.kind === 'spring') { c.strokeStyle = th.ink; c.lineWidth = 0.09; c.beginPath(); for (let i = 0; i <= 10; i++) { const x = z.x0 + 0.2 + (i / 10) * (z.x1 - z.x0 - 0.4), y = z.y - (i % 2 ? 0.34 : 0.05); if (i) c.lineTo(x, y); else c.moveTo(x, y); } c.stroke(); c.strokeStyle = th.acc; c.lineWidth = 0.17; c.beginPath(); c.moveTo(z.x0, z.y - 0.42); c.lineTo(z.x1, z.y - 0.42); c.stroke(); }
    }
    this.fill.forEach((p) => { c.fillStyle = th.ground; c.fill(p); });
    // hatching under the line
    c.strokeStyle = th.hatch; c.lineWidth = 0.05;
    this.fill.forEach((p) => { c.save(); c.clip(p); c.beginPath(); for (let x = Math.floor(x0 / 0.55) * 0.55 - 12; x < x1; x += 0.55) { c.moveTo(x, 9); c.lineTo(x + 14, -5); } c.stroke(); c.restore(); });
    for (const z of this.tr.zones) if (z.kind === 'ice' && z.x1 > x0 && z.x0 < x1) { c.strokeStyle = '#7fd3ff'; c.lineWidth = 0.3; c.globalAlpha = 0.85; c.save(); c.beginPath(); c.rect(z.x0, z.y - 5, z.x1 - z.x0, 10); c.clip(); this.lines.forEach((l) => c.stroke(l[0])); c.restore(); c.globalAlpha = 1; }
    c.strokeStyle = th.ink; c.lineWidth = 0.13;
    this.lines.forEach((l) => c.stroke(l[f]));
    for (const q of this.tr.ceil) {
      if (q.x1 < x0 || q.x0 > x1) continue;
      c.fillStyle = th.ground; c.fillRect(q.x0, q.y - 3, q.x1 - q.x0, 3);
      c.save(); c.beginPath(); c.rect(q.x0, q.y - 3, q.x1 - q.x0, 3); c.clip(); c.strokeStyle = th.hatch; c.lineWidth = 0.05; c.beginPath(); for (let x = q.x0 - 4; x < q.x1; x += 0.45) { c.moveTo(x, q.y); c.lineTo(x + 3, q.y - 3); } c.stroke(); c.restore();
      trace(c, [{ x: q.x0, y: q.y - 3 }, { x: q.x0, y: q.y }, { x: (q.x0 + q.x1) / 2, y: q.y }, { x: q.x1, y: q.y }, { x: q.x1, y: q.y - 3 }].flatMap((p) => [p, p]), true, f, 0.06); c.strokeStyle = th.ink; c.lineWidth = 0.13; c.stroke();
    }
    this.flag(c, this.tr.length, t);
  }
  private flag(c: C, x: number, t: number) {
    c.strokeStyle = this.th.ink; c.lineWidth = 0.14; c.beginPath(); c.moveTo(x, 0); c.lineTo(x, -4.6); c.stroke();
    for (let i = 0; i < 6; i++) for (let k = 0; k < 4; k++) { const w = (n: number) => Math.sin(t * 5 + n * 0.7) * 0.1 * (n / 3); c.fillStyle = (i + k) % 2 ? '#fff' : '#1d1e2c'; c.beginPath(); c.moveTo(x + i * 0.4, -4.6 + k * 0.4 + w(i)); c.lineTo(x + (i + 1) * 0.4, -4.6 + k * 0.4 + w(i + 1)); c.lineTo(x + (i + 1) * 0.4, -4.2 + k * 0.4 + w(i + 1)); c.lineTo(x + i * 0.4, -4.2 + k * 0.4 + w(i)); c.fill(); }
  }
}
function prop(c: C, k: number) {
  const f = boil(), o = (cx: number, cy: number, rx: number, ry: number) => Array.from({ length: 12 }, (_, i) => ({ x: cx + Math.cos(i * 0.5236) * rx, y: cy + Math.sin(i * 0.5236) * ry }));
  const s = (p: P[], cl: boolean, fill = true) => { trace(c, p, cl, f, 0.06); if (fill && cl) c.fill(); c.stroke(); };
  if (k === 0) { s(o(-0.7, 0, 0.7, 0.45), true); s(o(0.7, 0.05, 0.8, 0.45), true); s(o(0, -0.3, 0.8, 0.6), true); }
  else if (k === 1) { s(o(0, 0, 0.6, 0.6), true); c.beginPath(); for (let i = 0; i < 10; i++) { const a = i * 0.628 + performance.now() / 4000; c.moveTo(Math.cos(a) * 0.8, Math.sin(a) * 0.8); c.lineTo(Math.cos(a) * 1.15, Math.sin(a) * 1.15); } c.stroke(); }
  else if (k === 2) { c.beginPath(); c.moveTo(0, 2); c.lineTo(0, 0.6); c.stroke(); s(o(0, 0, 0.9, 0.9), true); }
  else if (k === 3) { c.beginPath(); c.rect(-0.9, 0.2, 1.8, 1.8); c.fill(); c.stroke(); c.beginPath(); c.moveTo(-1.2, 0.2); c.lineTo(0, -0.9); c.lineTo(1.2, 0.2); c.closePath(); c.fill(); c.stroke(); c.strokeRect(-0.5, 0.7, 0.5, 0.5); c.strokeRect(0.25, 1, 0.4, 1); }
  else if (k === 4) { c.beginPath(); c.moveTo(-2.2, 2); c.lineTo(0, -0.6); c.lineTo(2.2, 2); c.fill(); c.stroke(); c.beginPath(); c.moveTo(-0.6, 0.1); c.lineTo(-0.2, 0.4); c.lineTo(0.1, 0.1); c.lineTo(0.55, 0.05); c.stroke(); }
  else { c.beginPath(); c.moveTo(0, 2); c.quadraticCurveTo(0.2, 1.2, 0, 0.7); c.stroke(); for (let i = 0; i < 5; i++) s(o(Math.cos(i * 1.257) * 0.32, 0.4 + Math.sin(i * 1.257) * 0.32, 0.22, 0.22), true); }
}

export function eyeIcon(c: C, eye: number) { drawFace(c, { x: 0, y: -0.12, r: eye === 5 ? 0.33 : 0.4 }, { air: 0, look: 1, eye }); }
