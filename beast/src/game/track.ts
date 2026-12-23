/* Tracks are built from a seed and a level number, so the same number is the same track for everyone. */
import { Rng } from '../core/rng';
import type { P } from '../core/beast';

export type Zone = { kind: 'ice' | 'boost' | 'spring' | 'tunnel' | 'climb' | 'gap'; x0: number; x1: number; y: number; h?: number };
export interface Track { level: number; ground: P[][]; ceil: { x0: number; x1: number; y: number }[]; zones: Zone[]; safe: P[]; length: number; theme: number }

export const START = 4;

export function makeTrack(level: number): Track {
  const r = new Rng(9176 + level * 7919);
  const zones: Zone[] = [], ceil: Track['ceil'] = [], safe: P[] = [];
  let line: P[] = [{ x: -14, y: -9 }, { x: -13.5, y: 0 }];
  const ground = [line];
  let x = -13.5, y = 0;
  const to = (dx: number, dy: number) => ((x += dx), (y += dy), line.push({ x, y }));
  const flat = (l: number) => to(l, 0);
  const mark = () => safe.push({ x, y });
  const pieces: Record<string, () => void> = {
    bumps() { const n = 2 + r.int(3), a = (0.25 + r.next() * 0.3) * Math.min(1, 0.45 + level * 0.12); for (let i = 0; i < n; i++) for (let k = 1; k <= 10; k++) { const o = (Math.cos(((k - 1) / 10) * 6.283) - Math.cos((k / 10) * 6.283)) * a; to(0.32, -o); } },
    hill() { const h = 1.4 + r.next() * 1.4; zones.push({ kind: 'climb', x0: x, x1: x + h * 1.7, y }); to(h * 1.7, -h); flat(1.2); to(h * 1.9, h); },
    stairs() { const n = 3 + r.int(3), h = 0.36 + Math.min(0.14, level * 0.01); zones.push({ kind: 'climb', x0: x, x1: x + n * 1.1, y }); for (let i = 0; i < n; i++) { to(0, -h); flat(1.1); } flat(1); to(n * 1.1, n * h); },
    wall() { const h = 0.75 + Math.min(0.4, level * 0.025); zones.push({ kind: 'climb', x0: x - 1, x1: x + 1, y, h }); to(0, -h); flat(4); to(0, h * 0.5); flat(1.4); to(0, h * 0.5); },
    tunnel() { const l = 5 + r.next() * 3; flat(1.5); ceil.push({ x0: x, x1: x + l, y: y - 2.15 }); zones.push({ kind: 'tunnel', x0: x - 1.2, x1: x + l, y }); flat(l + 1.5); },
    gap() { const w = 2 + Math.min(1.1, level * 0.05); to(1.6, -0.55); mark(); safe[safe.length - 1].x -= 3; safe[safe.length - 1].y += 0.55; zones.push({ kind: 'gap', x0: x, x1: x + w, y }); to(0.12, 4.4); line = [{ x: x + w - 0.24, y: y }]; ground.push(line); x += w - 0.24; to(0.12, -3.5); flat(2.5); },
    spring() { zones.push({ kind: 'spring', x0: x + 0.4, x1: x + 1.8, y }); flat(2.2); const h = 1.6; to(4.2, 0); void h; flat(1); },
    ice() { const l = 6 + r.next() * 3; zones.push({ kind: 'ice', x0: x, x1: x + l, y }); flat(l * 0.4); to(l * 0.3, -0.5); to(l * 0.3, 0.5); },
    boost() { zones.push({ kind: 'boost', x0: x + 0.5, x1: x + 3, y }); flat(5); },
  };
  // new obstacles arrive one at a time
  const pool = ['bumps', 'hill'];
  const add: [number, string][] = [[1, 'stairs'], [2, 'wall'], [3, 'tunnel'], [4, 'boost'], [5, 'gap'], [6, 'spring'], [8, 'ice']];
  for (const [l, k] of add) if (level >= l) pool.push(k);
  const fresh = add.find(([l]) => l === level)?.[1];
  flat(13.5 + START + 4);
  const count = Math.min(9, 5 + Math.floor(level * 0.4));
  const seq: string[] = [];
  let last = '';
  for (let i = 0; i < count; i++) {
    let k = r.pick(pool);
    while (k === last) k = r.pick(pool);
    seq.push((last = k));
  }
  if (fresh) { seq[1] = fresh; if (seq[2] === fresh) seq[2] = 'bumps'; if (seq[0] === fresh) seq[0] = 'hill'; seq[count - 1] = fresh; }
  if (level === 1) { seq.length = 0; seq.push('bumps', 'stairs', 'hill', 'bumps', 'stairs'); }
  for (const k of seq) { mark(); pieces[k](); flat(1.6 + r.next() * 1.6); }
  const length = x + 1.5;
  flat(16);
  to(0.5, -9);
  return { level, ground, ceil, zones, safe, length, theme: Math.floor((level - 1) / 4) % 4 };
}

export function groundAt(t: Track, x: number): number {
  for (const g of t.ground) {
    if (x < g[0].x || x > g[g.length - 1].x) continue;
    for (let i = 1; i < g.length; i++) if (x <= g[i].x && g[i].x > g[i - 1].x && x >= g[i - 1].x) { const a = g[i - 1], b = g[i]; return a.y + ((b.y - a.y) * (x - a.x)) / (b.x - a.x); }
  }
  return 99;
}
