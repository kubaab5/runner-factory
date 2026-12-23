import { PRESETS, preset } from '../src/game/presets';
import { Race } from '../src/game/race';
import { makeTrack } from '../src/game/track';
const lv = process.argv[2].split(',').map(Number), max = Number(process.argv[3] ?? 60);
for (const l of lv) {
  const t0 = performance.now();
  const r = new Race(makeTrack(l));
  PRESETS.forEach((_, i) => r.add(preset(i, 'en'), { ai: 0.8, lane: i % 4 }));
  for (let i = 0; i < 40; i++) r.step();
  r.started = true; let falls = 0, n = 0;
  while (r.t < max && r.finished < 8) { r.step(); n++; for (const e of r.events) if (e.kind === 'respawn') falls++; r.events.length = 0; }
  console.log(l, 'len', r.track.length.toFixed(0), 'falls', falls, r.racers.map((q) => (q.time ? q.time.toFixed(0) : `X${q.body.getPosition().x.toFixed(0)}`)).join(' '), ((performance.now() - t0) / n).toFixed(2) + 'ms/step');
}
if (process.argv[4]) {
  const r = new Race(makeTrack(lv[0]));
  const k = Number(process.argv[4]);
  r.add(preset(k, 'en'), { ai: 0.8 }); for (let i = 0; i < 40; i++) r.step(); r.started = true;
  const q = r.racers[0];
  const { groundAt } = await import('../src/game/track');
  for (let i = 0; i < max * 60; i++) { r.step(); if (i % 60 === 0) { const p = q.body.getPosition(); console.log(r.t.toFixed(0), p.x.toFixed(1), p.y.toFixed(2), 'g', groundAt(r.track, p.x).toFixed(2), 'a', q.body.getAngle().toFixed(1), 'st', q.stuck.toFixed(1), 'v', q.body.getLinearVelocity().x.toFixed(1), q.legs.map((l) => { const c = l.body.getPosition(); return Math.hypot(c.x - p.x, c.y - p.y).toFixed(1); }).join(',')); } }
}
