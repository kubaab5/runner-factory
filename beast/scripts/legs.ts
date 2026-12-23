// does the shape of the leg matter? the same body with different legs, on every kind of track
import { makeBeast, type P } from '../src/core/beast';
import { Race } from '../src/game/race';
import { makeTrack } from '../src/game/track';
const legs: Record<string, P[]> = { stub: [{ x: 0, y: 0 }, { x: 0, y: 0.45 }], mid: [{ x: 0, y: 0 }, { x: 0, y: 0.9 }], long: [{ x: 0, y: 0 }, { x: 0, y: 1.6 }], huge: [{ x: 0, y: 0 }, { x: 0, y: 2.2 }], hook: [{ x: 0, y: 0 }, { x: 0, y: 1.1 }, { x: 0.6, y: 1.1 }], ring: [{ x: 0, y: 0 }, ...Array.from({ length: 7 }, (_, i) => ({ x: Math.sin(i * 0.9) * 0.6, y: 0.6 - 0.6 * Math.cos(i * 0.9) }))] };
for (const lv of [1, 3, 5, 8, 14]) {
  const out: string[] = [];
  for (const [n, l] of Object.entries(legs)) {
    const body = Array.from({ length: 13 }, (_, i) => ({ x: 2 + Math.cos(i * 0.524) * 0.9, y: 1.4 + Math.sin(i * 0.524) * 0.5 }));
    const b = makeBeast([body, l.map((p) => ({ x: p.x + 1.5, y: p.y + 1.85 })), l.map((p) => ({ x: p.x + 2.5, y: p.y + 1.85 }))], 0);
    const r = new Race(makeTrack(lv)); r.add(b, { you: true }); for (let i = 0; i < 40; i++) r.step(); r.started = true;
    while (r.t < 120 && !r.finished) r.step();
    out.push(`${n} ${r.racers[0].time.toFixed(0)}`);
  }
  console.log(lv, out.join(' | '));
}
