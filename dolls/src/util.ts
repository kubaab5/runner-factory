import * as T from 'three';
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v)), mix = (a: number, b: number, k: number) => a + (b - a) * k, wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
export const sm = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** the same number gives the same house */
export class Rng { constructor(private s: number) {} next() { this.s = (this.s + 0x6d2b79f5) | 0; let t = Math.imul(this.s ^ (this.s >>> 15), 1 | this.s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; } r(a: number, b: number) { return a + (b - a) * this.next(); } i(n: number) { return Math.floor(this.next() * n); } pick<X>(a: X[]) { return a[this.i(a.length)]; } }
type Pk = Record<string, string | Uint8Array>;
/** itch and Y8 builds carry their files unpacked in window.DRY */
const DRY = () => (window as unknown as { DRY?: Record<string, unknown> }).DRY;
export const b64 = (s: string | Uint8Array) => (typeof s === 'string' ? Uint8Array.from(atob(s), (c) => c.charCodeAt(0)) : s);
export const getJson = async (base: string, f: string) => DRY()?.[f] ?? (await fetch(base + f)).json();
export const texUrl = (base: string, f: string) => (DRY()?.[f] as string) ?? base + f;
export type M = Pk & { lo: number[]; hi: number[] };
export function geo(m: M) {
  const g = new T.BufferGeometry(), p = new Uint16Array(b64(m.p).slice().buffer), n = p.length / 3, v = new Float32Array(n * 3), uv = new Float32Array(n * 2), c = b64(m.c), cl = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) { v[i] = m.lo[i % 3] + (p[i] / 65535) * (m.hi[i % 3] - m.lo[i % 3]); cl[i] = (c[i] / 255) ** 2; }
  for (let i = 0; i < n; i++) { uv[i * 2] = (v[i * 3] + v[i * 3 + 2] * 0.8) * 1.9; uv[i * 2 + 1] = v[i * 3 + 1] * 1.9; } const ib = b64(m.i).slice().buffer, ix = n < 65535 ? new Uint16Array(ib) : new Uint32Array(ib);
  g.setAttribute('position', new T.BufferAttribute(v, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(b64(m.n).slice().buffer), 3, true)); g.setAttribute('color', new T.BufferAttribute(cl, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(new T.BufferAttribute(ix, 1)); if (m.j) { g.setAttribute('skinIndex', new T.BufferAttribute(b64(m.j), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(b64(m.w), 4, true)); } return g;
}
export function skeleton(bones: [string, string | null, number[]][]) { const b: Record<string, T.Bone> = {}, L: T.Bone[] = [], pos: Record<string, number[]> = {}; for (const [k, p, c] of bones) { const o = new T.Bone(), q = p ? pos[p] : [0, 0, 0]; pos[k] = c; o.position.set(c[0] - q[0], c[1] - q[1], c[2] - q[2]); b[k] = o; if (p) b[p].add(o); L.push(o); } return { b, L }; }
