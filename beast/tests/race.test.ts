import { expect, test } from 'vitest';
import { decode, encode, makeBeast } from '../src/core/beast';
import { PRESETS, preset } from '../src/game/presets';
import { Race } from '../src/game/race';
import { makeTrack } from '../src/game/track';

export function run(beasts: ReturnType<typeof preset>[], level: number, max = 100, ai = 0.8) {
  const r = new Race(makeTrack(level));
  beasts.forEach((b, i) => r.add(b, { ai, lane: i % 4 }));
  for (let i = 0; i < 40; i++) r.step();
  r.started = true;
  let falls = 0;
  while (r.t < max && r.finished < beasts.length) { r.step(); for (const e of r.events) if (e.kind === 'respawn') falls++; r.events.length = 0; }
  return { r, falls };
}
test('every rival finishes every track', () => {
  const bad: string[] = [];
  for (const lv of [1, 3, 5, 8, 14]) {
    const { r, falls } = run(PRESETS.map((_, i) => preset(i, 'en')), lv);
    expect(falls).toBeLessThan(60);
    r.racers.forEach((q) => !q.time && bad.push(`${lv}:${q.beast.name}`));
  }
  expect(bad).toEqual([]);
});
test('link code keeps the drawing', () => {
  for (let i = 0; i < PRESETS.length; i++) {
    const b = preset(i, 'en'), c = decode(encode(b), b.name)!;
    expect(c.limbs.map((l) => l.leg)).toEqual(b.limbs.map((l) => l.leg));
    expect(Math.abs(c.body[3].x - b.body[3].x)).toBeLessThan(0.01);
    expect(encode(b).length).toBeLessThan(420);
  }
  for (const s of ['', '1', '1AAA', 'zzz', '1' + 'z'.repeat(400)]) expect(decode(s)).toBeNull();
});
test('a single scribble still becomes a beast that finishes level 1', () => {
  for (const s of [[{ x: 1, y: 2 }, { x: 3, y: 2 }], [{ x: 2, y: 2 }, { x: 2.01, y: 2 }], [{ x: 2, y: 0.2 }, { x: 2, y: 3.8 }]]) {
    const { r } = run([makeBeast([s], 0)], 1);
    expect(r.racers[0].time).toBeGreaterThan(0);
  }
});
