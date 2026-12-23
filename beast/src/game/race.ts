/* Physics of one race (Box2D port "planck"). Beasts do not touch each other, only the ground. */
import * as pl from 'planck';
import { bbox, dist, polyLen, reach, wing, type Beast, type P } from '../core/beast';
import { groundAt, START, type Track } from './track';

const STEP = 1 / 60;
export interface Leg { body: pl.Body; joint: pl.RevoluteJoint; pts: P[]; hip: P; r: number }
export interface Racer {
  beast: Beast; body: pl.Body; legs: Leg[]; speed: number; you: boolean; ai: number;
  time: number; place: number; stuck: number; bestX: number; lost: number; air: number; wing: number; round: number; flap: number;
  own: P[][]; hopX: number; hop: number; fallX: number; mode: 'own' | 'short'; tries: number; fell: number; think: number; redraws: number; spring: number; bottom: number;
}
const V = (x: number, y: number) => new pl.Vec2(x, y);

function seg(b: pl.Body, a: P, c: P, t: number, density: number, friction: number, cat: number) {
  const l = dist(a, c);
  const o = { density, friction, restitution: 0.05, filterCategoryBits: cat, filterMaskBits: 1 };
  if (l > 0.05) b.createFixture({ shape: new pl.Box(l / 2, t, V((a.x + c.x) / 2, (a.y + c.y) / 2), Math.atan2(c.y - a.y, c.x - a.x)), ...o });
  b.createFixture({ shape: new pl.Circle(V(c.x, c.y), t), ...o });
}

/** 0 = a stick, 1 = a wheel. Wheels roll all the time, so they pay with speed and grip. */
export function roundness(pts: P[]): number {
  const m = Math.max(0.01, ...pts.map((p) => Math.hypot(p.x, p.y)));
  const hit = new Set<number>();
  for (let i = 1; i < pts.length; i++) for (let k = 0; k <= 6; k++) {
    const x = pts[i - 1].x + ((pts[i].x - pts[i - 1].x) * k) / 6, y = pts[i - 1].y + ((pts[i].y - pts[i - 1].y) * k) / 6;
    if (Math.hypot(x, y) > m * 0.45) hit.add(Math.floor(((Math.atan2(y, x) + Math.PI) / 6.2832) * 12) % 12);
  }
  return Math.max(0, (hit.size - 2) / 10);
}

export class Race {
  world = new pl.World({ gravity: V(0, 18), allowSleep: false });
  racers: Racer[] = [];
  t = 0;
  started = false;
  finished = 0;
  events: { kind: 'respawn' | 'spring' | 'boost' | 'finish' | 'land'; r: Racer }[] = [];
  private acc = 0;

  constructor(public track: Track) {
    const g = this.world.createBody();
    // solid blocks, not a thin line: a fast leg that dips in is pushed back out
    for (const line of track.ground) for (let i = 1; i < line.length; i++) {
      const a = line[i - 1], b = line[i];
      if (b.x - a.x < 0.02) continue;
      const deep = Math.max(a.y, b.y) + 7;
      g.createFixture({ shape: new pl.Polygon([V(a.x, a.y), V(b.x, b.y), V(b.x, deep), V(a.x, deep)]), friction: 1, filterCategoryBits: 1 });
    }
    for (const c of track.ceil) g.createFixture({ shape: new pl.Box((c.x1 - c.x0) / 2, 1.5, V((c.x0 + c.x1) / 2, c.y - 1.5), 0), friction: 0.2, filterCategoryBits: 1 });
  }

  add(beast: Beast, o: { you?: boolean; speed?: number; ai?: number; lane?: number }): Racer {
    const legs = beast.limbs.filter((l) => l.leg);
    const maxR = Math.max(...legs.map((l) => l.hip.y + reach(l)));
    const bot = bbox(beast.body).y1;
    const x = START - 2.6 - (o.lane ?? 0) * 0.9;
    const body = this.world.createBody({ type: 'dynamic', position: V(x, -Math.max(maxR, bot) - 0.15), linearDamping: 0.05, angularDamping: 1.2 });
    const n = beast.body.length;
    for (let i = 0; i < n; i++) seg(body, beast.body[i], beast.body[(i + 1) % n], 0.07, 1, 0.25, 2);
    // same weight for every drawing: a big body must not be a punishment
    const m = { mass: 1.6, center: V(0, 0.1), I: 0 };
    m.I = m.mass * (0.35 + 0.08 * Math.min(6, bbox(beast.body).w ** 2));
    body.setMassData(m);
    const r: Racer = { beast, body, legs: [], speed: o.speed ?? 1, you: !!o.you, ai: o.ai ?? 0, time: 0, place: 0, stuck: 0, bestX: x, lost: 0, air: 0, wing: wing(beast), round: 0, flap: 0, own: legs.map((l) => l.pts.map((p) => ({ x: p.x - l.hip.x, y: p.y - l.hip.y }))), hopX: 0, hop: 0, fallX: -99, mode: 'own', tries: 0, fell: 0, think: 0, redraws: 0, spring: 0, bottom: bot };
    this.racers.push(r);
    this.buildLegs(r, r.own);
    return r;
  }

  private buildLegs(r: Racer, shapes: P[][]) {
    const hips = r.beast.limbs.filter((l) => l.leg).map((l) => l.hip);
    const old = Math.max(0, ...r.legs.map((l) => l.hip.y + l.r));
    for (const l of r.legs) this.world.destroyBody(l.body);
    r.legs = [];
    r.round = Math.max(...shapes.map(roundness));
    const next = Math.max(...hips.map((h, i) => h.y + Math.max(...shapes[i % shapes.length].map((p) => Math.hypot(p.x, p.y)))));
    const pos = r.body.getPosition();
    const low = this.track.ceil.some((c) => pos.x > c.x0 - 1.5 && pos.x < c.x1 + 1.5);
    if (old && next > old && !low) r.body.setPosition(V(pos.x, pos.y - (next - old)));
    hips.forEach((hip, i) => {
      const pts = shapes[i % shapes.length];
      const at = r.body.getWorldPoint(V(hip.x, hip.y));
      // neighbouring legs start in opposite phases, so the beast walks instead of hopping
      const b = this.world.createBody({ type: 'dynamic', position: at, angle: r.body.getAngle() + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0), angularDamping: 0.1 });
      const dens = 0.55 / Math.max(0.5, polyLen(pts)) / 0.14;
      for (let k = 1; k < pts.length; k++) seg(b, pts[k - 1], pts[k], 0.07, dens, 1.5 - r.round, 2);
      const len = Math.max(0.25, ...pts.map((p) => Math.hypot(p.x, p.y)));
      const joint = this.world.createJoint(new pl.RevoluteJoint({ enableMotor: true, motorSpeed: 0, maxMotorTorque: 26 + 16 * len }, r.body, b, at)) as pl.RevoluteJoint;
      r.legs.push({ body: b, joint, pts, hip, r: len });
    });
  }

  /** the player drew a new leg: every leg takes this shape */
  redraw(r: Racer, stroke: P[]) {
    const s = stroke.map((p) => ({ x: p.x - stroke[0].x, y: p.y - stroke[0].y }));
    this.buildLegs(r, [s]);
    r.redraws++;
    r.stuck = 0;
  }

  update(dt: number) {
    this.acc += Math.min(dt, 0.1);
    while (this.acc >= STEP) { this.acc -= STEP; this.step(); }
  }

  step() {
    if (this.started) this.t += STEP;
    for (const r of this.racers) this.drive(r);
    this.world.step(STEP, 8, 4);
    for (const r of this.racers) this.after(r);
  }

  private drive(r: Racer) {
    const pos = r.body.getPosition(), v = r.body.getLinearVelocity();
    const z = this.track.zones.find((k) => pos.x > k.x0 && pos.x < k.x1);
    const go = this.started && r.lost <= 0 && !r.time;
    const avg = r.legs.reduce((s, l) => s + l.r, 0) / r.legs.length;
    // longer legs turn slower; the tip still moves faster
    const w = (7.4 / (0.75 + avg * 0.62)) * r.speed * (1 - 0.42 * r.round);
    for (const l of r.legs) l.joint.setMotorSpeed(go ? w : 0);
    // stay roughly upright: funny, but never helpless on the back
    let a = r.body.getAngle() % (Math.PI * 2);
    if (a > Math.PI) a -= Math.PI * 2;
    if (a < -Math.PI) a += Math.PI * 2;
    r.body.applyTorque(-a * 34 - r.body.getAngularVelocity() * 4.5, true);
    const touching = r.legs.some((l) => { for (let c = l.body.getContactList(); c; c = c.next ?? null) if (c.contact.isTouching()) return true; return false; });
    if (touching) { if (r.air > 0.45) this.events.push({ kind: 'land', r }); r.air = 0; } else r.air += STEP;
    if (go && touching) {
      // straight sticks slip a lot; the push keeps the pace that the leg length promises
      const want = (1.6 * r.speed + w * avg * 0.85) * (1 - 0.3 * r.round), m = r.body.getMass() + r.legs.reduce((q, l) => q + l.body.getMass(), 0);
      if (v.x < want) r.body.applyForceToCenter(V(m * Math.min(26, (want - v.x) * 11), 0), true);
    }
    r.flap += STEP * (r.air > 0.1 ? 22 : 5);
    const mass = r.body.getMass() + r.legs.reduce((s, l) => s + l.body.getMass(), 0);
    if (r.air > 0.12 && v.y > 0 && r.wing > 0.05) r.body.applyForceToCenter(V(r.wing * 3.2, -mass * 18 * 0.62 * r.wing), true);
    if (go && z?.kind === 'boost' && v.x < 9.5) r.body.applyForceToCenter(V(mass * 20, 0), true);
    if (go && z?.kind === 'ice') for (const l of r.legs) l.body.applyForceToCenter(V(-l.body.getMass() * 5, 0), true);
    if (r.hop > 0) { r.hop -= STEP; if (r.hop < 0.5) r.body.applyForceToCenter(V(mass * 16, 0), true); }
    r.spring -= STEP;
    if (go && z?.kind === 'spring' && touching && r.spring <= 0) {
      r.spring = 1.2;
      const up = -8.2, fx = Math.max(5.2, v.x);
      for (const b of [r.body, ...r.legs.map((l) => l.body)]) b.setLinearVelocity(V(fx, up));
      this.events.push({ kind: 'spring', r });
    }
    if (r.ai && go) this.think(r, pos.x);
    if (v.x > 11) r.body.setLinearVelocity(V(11, v.y));
  }

  /** rivals also redraw their legs, only later and worse */
  private think(r: Racer, x: number) {
    const tun = this.track.zones.some((z) => z.kind === 'tunnel' && x > z.x0 - 0.5 && x < z.x1);
    const want = tun && r.legs.some((l) => l.r > 0.85) ? 'short' : tun ? r.mode : 'own';
    if (want === r.mode) { r.think = 0; return; }
    r.think += STEP;
    if (r.think < 1.7 - r.ai) return;
    r.mode = want;
    r.think = 0;
    this.buildLegs(r, want === 'own' ? r.own : r.own.map((s) => { const m = Math.max(...s.map((p) => Math.hypot(p.x, p.y))); const k = Math.min(1, 0.62 / m); return s.map((p) => ({ x: p.x * k, y: p.y * k })); }));
  }

  private after(r: Racer) {
    const p = r.body.getPosition();
    if (r.lost > 0) { r.lost -= STEP; if (r.lost <= 0) this.respawn(r); return; }
    const y = groundAt(this.track, p.x);
    if ((y === 99 && p.y > 4 + this.near(p.x)) || p.y > this.near(p.x) + 6 || (y < 90 && p.y > y + 1.2)) { r.lost = 0.9; this.events.push({ kind: 'respawn', r }); return; }
    if (!this.started || r.time) return;
    // a leg wedged inside the ground is put back on top
    if (r.legs.some((l) => { const h = r.body.getWorldPoint(V(l.hip.x, l.hip.y)), c = l.body.getPosition(); return Math.hypot(h.x - c.x, h.y - c.y) > 0.45; })) {
      const shapes = r.legs.map((l) => l.pts);
      r.body.setPosition(V(p.x, Math.min(p.y, y - 0.6 - r.bottom)));
      this.buildLegs(r, shapes);
      return;
    }
    if (p.x > r.bestX + 0.35) { r.bestX = p.x; r.stuck = 0; if (p.x > r.hopX + 3) r.tries = 0; } else r.stuck += STEP;
    // nobody stays stuck forever: a hop every few seconds
    if (r.stuck > (r.you ? (this.track.level < 3 ? 2.6 : 4.2) : 2.6)) { 
      r.stuck = 1.2; r.hopX = p.x;
      if (r.tries++ >= 2) { r.tries = 0; let nx = p.x + 1.6; while (nx < p.x + 6 && (groundAt(this.track, nx) > 90 || this.track.zones.some((z) => z.kind === 'gap' && nx > z.x0 - 0.3 && nx < z.x1 + 0.5))) nx += 0.4; this.events.push({ kind: 'respawn', r }); this.put(r, { x: nx, y: groundAt(this.track, nx) }); return; }
      r.hop = 0.7;
      for (const b of [r.body, ...r.legs.map((l) => l.body)]) b.setLinearVelocity(V(-0.4, -7.6));
    }
    if (p.x >= this.track.length) { r.time = this.t; r.place = ++this.finished; this.events.push({ kind: 'finish', r }); }
  }
  private near(x: number) { let b = 0; for (const s of this.track.safe) if (s.x <= x + 4) b = s.y; return b; }

  private respawn(r: Racer) {
    const p = r.body.getPosition();
    let s: P = { x: START - 2, y: 0 };
    for (const q of this.track.safe) if (q.x <= p.x) s = q;
    // the third fall into the same pit is forgiven: land on the far side
    r.fell = r.fallX === s.x ? r.fell + 1 : 1;
    r.fallX = s.x;
    const pit = this.track.zones.find((z) => z.kind === 'gap' && z.x1 > p.x - 0.5);
    if (r.fell > 2 && pit) { s = { x: pit.x1 + 1.2, y: pit.y + 0.6 }; r.fell = 0; }
    this.put(r, s);
  }

  private put(r: Racer, s: P) {
    const h = Math.max(r.bottom, ...r.legs.map((l) => l.hip.y + l.r));
    r.body.setTransform(V(s.x, s.y - h - 0.4), 0);
    r.body.setLinearVelocity(V(3.5, 0)); r.body.setAngularVelocity(0);
    const shapes = r.legs.map((l) => l.pts);
    r.legs.forEach((l) => (l.r = 99));
    this.buildLegs(r, shapes);
    r.bestX = s.x; r.stuck = 0;
  }

  /** order right now, first = leader */
  order() {
    return [...this.racers].sort((a, b) => (a.time && b.time ? a.time - b.time : a.time ? -1 : b.time ? 1 : b.body.getPosition().x - a.body.getPosition().x));
  }
}
