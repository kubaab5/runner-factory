import './style.css'; import * as T from 'three';
import { interstitialAtPause, rewardedSupported, showRewarded } from './ads'; import { Guard } from './guard'; import { setLang, t } from './i18n';
import { bridge, initBridge, onPlatform, platformMessage } from './platform/bridge'; import { sendEvent } from './platform/telemetry';
import * as S from './sound'; import { Water } from './water'; import { dynMat, getJson, setLow, U, World, type Box } from './world';

const $ = <E extends HTMLElement>(i: string) => document.getElementById(i) as E;
const Q = new URLSearchParams(location.search), touch = matchMedia('(pointer: coarse)').matches || Q.has('touch');
const BASE = (window as unknown as { DRY_BASE?: string }).DRY_BASE ?? './';
let rd: T.WebGLRenderer; const sc = new T.Scene(), cam = new T.PerspectiveCamera(72, 1, 0.04, 160), W = new World(); let water: Water, G: Guard, gfx = 1, pr = 1;
type St = 'menu' | 'play' | 'die' | 'dead' | 'win'; let st: St = 'menu', ready = false, time = 0, falls = 0, deaths = 0, hostPause = false;
const P = { x: 0, y: 0.3, z: -2, vx: 0, vy: 0, vz: 0, yaw: 0, pitch: 0, ground: null as Box | null, onG: false, swim: false, mant: 0, mx: 0, my: 0, mz: 0, bob: 0, roll: 0, air: 0, step: 0, idle: 0, safe: [0, 0.3, -2] as number[], cp: 0, zone: 0, balls: 0, exp: 1, kx: 0, kz: 0 };
const M = { x: 0, z: 0, y: -1.5, tx: 0, tz: 0, mode: 'lurk' as 'lurk' | 'rush' | 'ball', t: 0, whN: 6, wh: -1, chair: -1, near: 9, anger: 0, breath: 3 };
const key: Record<string, boolean> = {}; const joy = { x: 0, y: 0 }; let jumpQ = 0, dieT = 0, dieWhy = 0;
interface Dy { box: Box; mesh: T.Mesh; s: number[]; t: number; kind: 's' | 'm' } const dyn: Dy[] = []; interface Ball { m: T.Mesh; v: T.Vector3; t: number; wet: boolean; home?: number[]; got?: boolean } const balls: Ball[] = [];
const H = 1.72, EYE = 1.58, R = 0.17, tmp = new T.Vector3(), lit = new T.Vector3();
const KEY = 'stay_dry'; const sv = { cp: 0, best: 0, sound: true };
async function loadS() { try { const b = bridge(); const r = b ? await b.storage.get([KEY], true) : localStorage.getItem(KEY); const v = Array.isArray(r) ? r[0] : r; Object.assign(sv, typeof v === 'string' ? JSON.parse(v) : v ?? {}); } catch { /* first visit */ } }
function saveS() { const s = JSON.stringify(sv), b = bridge(); try { if (b) void b.storage.set([KEY], [s]).catch(() => {}); else localStorage.setItem(KEY, s); } catch { /* private mode */ } }
let mt = 0; const seen = new Set<string>();
function msg(s: string, sec = 3, big = false) { const e = $('msg'); e.textContent = s; e.classList.toggle('big', big); e.classList.add('on'); mt = sec; }
const once = (k: string, s: string, sec = 4.5) => { if (seen.has(k)) return; seen.add(k); msg(s, sec); };
const hudBalls = () => ($('ball').innerHTML = '<i></i>'.repeat(P.balls));

/* ---------- world set-up ---------- */
const zoneOf = (d: number) => { let k = 0; W.zones.forEach((z, i) => { if (d >= z.d0 - 0.4) k = i; }); return k; };
function build() {
  const top = dynMat(0), wood = dynMat(1);
  const add = (s: number[], kind: 's' | 'm', w: number, l: number, z: number) => { const b: Box = { a: [s[0] - w / 2, s[1] - 0.3, -s[2] - l / 2], b: [s[0] + w / 2, s[1], -s[2] + l / 2], m: 0, z }; W.boxes.push(b); const m = new T.Mesh(new T.BoxGeometry(w, 0.3, l), (kind === 's' ? top : wood).clone()); (m.material as T.ShaderMaterial).uniforms = { ...U, uL: { value: new T.Vector3() }, uWetSkin: { value: 0 } }; sc.add(m); dyn.push({ box: b, mesh: m, s, t: 0, kind }); };
  for (const s of W.ent.sink) add(s, 's', s[3], s[3], 3); for (const s of W.ent.move) add(s, 'm', s[3], s[5], 5);
  // the chair of the lifeguard: a tall white ladder with a seat
  for (const [x, y, d] of W.ent.chairs) { const g = new T.Group(), m = dynMat(6), zc = zoneOf(d); W.light(zc, x, 2.5, -d, lit); (m.uniforms.uL.value as T.Vector3).copy(lit).addScalar(0.03); const b = (w: number, h: number, l: number, px: number, py: number, pz: number, rx = 0) => { const o = new T.Mesh(new T.BoxGeometry(w, h, l), m); o.position.set(px, py, pz); o.rotation.x = rx; g.add(o); }; for (const s of [-1, 1]) { b(0.05, 2.1, 0.05, s * 0.36, 1.0, 0.42, -0.12); b(0.05, 2.1, 0.05, s * 0.36, 1.0, -0.3, 0.1); b(0.05, 0.05, 0.75, s * 0.42, 2.25, 0.05); } for (let i = 0; i < 5; i++) b(0.7, 0.035, 0.06, 0, 0.3 + i * 0.38, 0.5 - i * 0.03); b(0.86, 0.05, 0.62, 0, 1.98, 0.02); b(0.86, 0.7, 0.05, 0, 2.4, -0.3); g.position.set(x, y, -d); g.rotation.y = -Math.PI / 2 * Math.sign(x); sc.add(g); }
  W.ent.balls.forEach((h) => { const b = mkBall(); b.home = h; b.m.position.set(h[0], h[1] + 0.13, -h[2]); balls.push(b); });
  sc.add(...W.groups, G.swim, G.sit, G.grab, water.mesh); G.grab.visible = false;
}
function mkBall(): Ball { const g = new T.SphereGeometry(0.13, 22, 14), n = g.getAttribute('position').count, c = new Float32Array(n * 3), p = g.getAttribute('position'); for (let i = 0; i < n; i++) { const a = Math.floor(((Math.atan2(p.getZ(i), p.getX(i)) + Math.PI) / 6.2832) * 6 + 0.001) % 2; c.set(a ? [0.9, 0.24, 0.15] : [0.95, 0.93, 0.86], i * 3); } g.setAttribute('color', new T.BufferAttribute(c, 3)); const m = new T.Mesh(g, dynMat(-1)); sc.add(m); return { m, v: new T.Vector3(), t: 0, wet: false }; }
let shown = -1;
function showZone(z: number) {
  if (z === shown) return; shown = z; W.groups.forEach((g, i) => (g.visible = Math.abs(i - z) <= 2)); for (const d of dyn) d.mesh.visible = Math.abs(d.box.z - z) <= 1;
  const a = W.zones[Math.max(1, z)], b = W.zones[Math.min(6, z + 1)]; void b; for (let i = Math.max(0, z - 1); i <= Math.min(7, z + 1); i++) W.makeEnv(rd, sc, i, touch ? 64 : 128); W.setEnv(z);
  if (z > 0 && z < 7) { water.place(a.x0, a.x1, a.d0, a.d1, z === 4); water.mesh.visible = true; }
  M.chair = z === 2 ? 0 : z === 5 ? 1 : -1; G.sit.visible = M.chair >= 0; if (M.chair >= 0) { const [x, y, d] = W.ent.chairs[M.chair]; G.sit.position.set(x - Math.sign(x) * 0.02, y + 2.13, -d); G.sit.rotation.y = -Math.PI / 2 * Math.sign(x); }
}
function respawn(kind: 'cp' | 'here') {
  const c = W.ent.cps[P.cp]; if (kind === 'cp') { P.x = c.x; P.y = c.y; P.z = -c.d; P.yaw = 0; U.uWater.value = 0; rise = false; } else [P.x, P.y, P.z] = P.safe;
  P.pitch = 0; P.vx = P.vy = P.vz = P.kx = P.kz = 0; P.swim = false; P.mant = 0; P.idle = 0; P.onG = true; M.mode = 'lurk'; M.wh = -1; M.whN = 5 + Math.random() * 4; M.anger = 0; resetM(); G.grab.visible = false; for (const b of balls) if (b.home) { b.got = false; b.m.visible = true; } if (kind === 'cp') P.balls = Math.min(P.balls, 1); hudBalls(); for (const d of dyn) if (d.kind === 's') { d.t = 0; }
  S.under(false); $('red').style.opacity = '0'; $('fade').style.opacity = '0';
}
const resetM = () => { M.x = P.x + 3; M.z = P.z + 9; M.y = -1.6; };
let rise = false;

/* ---------- collisions ---------- */
function overlap(b: Box, x: number, y: number, z: number, h: number) { return x + R > b.a[0] && x - R < b.b[0] && z + R > b.a[2] && z - R < b.b[2] && y < b.b[1] && y + h > b.a[1]; }
const near = (f: (b: Box) => void) => { for (const b of W.boxes) if (b.m !== 5 && Math.abs(b.z - P.zone) <= 1 && b.a[2] - 1.2 < P.z && b.b[2] + 1.2 > P.z && b.a[0] - 1.2 < P.x && b.b[0] + 1.2 > P.x) f(b); };
function moveXZ(dx: number, dz: number) {
  for (const [ax, d] of [[0, dx], [2, dz]] as const) { if (!d) continue; const o = ax ? P.z : P.x; if (ax) P.z += d; else P.x += d;
    near((b) => { if (!overlap(b, P.x, P.y + 0.001, P.z, H)) return; const up = b.b[1] - P.y; if (up <= 0.32 && P.onG && !P.swim) { let ok = true; const y = b.b[1]; near((q) => { if (overlap(q, P.x, y + 0.001, P.z, H)) ok = false; }); if (ok) { P.y = y; return; } } if (ax) (P.z = d > 0 ? b.a[2] - R - 1e-3 : b.b[2] + R + 1e-3), (P.vz = 0); else (P.x = d > 0 ? b.a[0] - R - 1e-3 : b.b[0] + R + 1e-3), (P.vx = 0); if (Math.abs((ax ? P.z : P.x) - o) > 0.6) { if (ax) P.z = o; else P.x = o; } }); }
}
/** a ledge in front of a swimmer */
function ledge(): Box | null { let r: Box | null = null; const w = U.uWater.value, fx = -Math.sin(P.yaw), fz = -Math.cos(P.yaw); near((b) => { if (b.b[1] < w + 0.02 || b.b[1] > w + 1.25) return; const cx = Math.max(b.a[0], Math.min(b.b[0], P.x)), cz = Math.max(b.a[2], Math.min(b.b[2], P.z)), dx = cx - P.x, dz = cz - P.z, d = Math.hypot(dx, dz); if (d < 0.62 && (dx * fx + dz * fz > -0.1 || d < 0.25)) { let free = true; const nx = cx + Math.sign(dx || 0) * Math.min(0.2, (b.b[0] - b.a[0]) / 2), nz = cz + Math.sign(dz || 0) * Math.min(0.2, (b.b[2] - b.a[2]) / 2); near((q) => { if (q !== b && overlap(q, nx, b.b[1] + 0.01, nz, H)) free = false; }); if (free && (!r || b.b[1] < r.b[1])) { r = b; P.mx = nx; P.my = b.b[1]; P.mz = nz; } } }); return r; }
const waveAt = (z: number) => { const w = U.uWave.value; if (w.x <= 0) return 0; let s = 0; for (let i = 0; i < 4; i++) { const d = z - (w.y + i * w.z); const k = Math.min(1, Math.max(0, (z - w.w) / 3)); s += Math.exp(-d * d * 0.9) * w.x * k * k * (3 - 2 * k); } return s; };

/* ---------- one step ---------- */
function splash(x: number, z: number, v: number) { water.ring(x, z, v * 1.6); const pan = Math.max(-1, Math.min(1, ((x - P.x) * Math.cos(P.yaw) - (z - P.z) * Math.sin(P.yaw)) / 6)); S.sfx.splash(v, pan); }
function player(dt: number) {
  const w = U.uWater.value; let ix = (key.KeyD || key.ArrowRight ? 1 : 0) - (key.KeyA || key.ArrowLeft ? 1 : 0) + joy.x, iy = (key.KeyW || key.ArrowUp ? 1 : 0) - (key.KeyS || key.ArrowDown ? 1 : 0) + joy.y; const il = Math.hypot(ix, iy); if (il > 1) (ix /= il), (iy /= il);
  const s = Math.sin(P.yaw), c = Math.cos(P.yaw), wx = ix * c - iy * s, wz = -ix * s - iy * c;
  if (P.mant > 0) { P.mant -= dt; const k = 1 - Math.max(0, P.mant) / 0.75; P.y += (P.my - P.y) * Math.min(1, dt * 7); if (k > 0.45) { P.x += (P.mx - P.x) * Math.min(1, dt * 9); P.z += (P.mz - P.z) * Math.min(1, dt * 9); } P.pitch += (-0.25 - P.pitch) * dt * 3; if (P.mant <= 0) { P.x = P.mx; P.z = P.mz; P.y = P.my; P.swim = false; P.onG = true; P.vx = P.vy = P.vz = 0; S.under(false); S.sfx.land(); M.mode = 'lurk'; M.t = 0; } return; }
  if (!P.swim && P.y < w - 0.75) { P.swim = true; falls++; P.vy *= 0.25; splash(P.x, P.z, 1); sendEvent('fall', { zone: P.zone }); if (P.zone === 6 && rise && w > 1.5) { /* the well gives no second chance for long */ } M.mode = 'rush'; M.t = 0; const d = Math.hypot(M.x - P.x, M.z - P.z); if (d < 5) { const k = 5.2 / Math.max(0.3, d); M.x = P.x + (M.x - P.x) * k; M.z = P.z + (M.z - P.z) * k; } msg(t.water, 3); }
  if (P.swim) {
    const sp = 2.05; P.vx += (wx * sp - P.vx) * dt * 3; P.vz += (wz * sp - P.vz) * dt * 3; const ty = w - EYE + 0.13 + Math.sin(time * 2.4) * 0.04; P.vy += ((ty - P.y) * 9 - P.vy * 3.4) * dt; moveXZ(P.vx * dt, P.vz * dt); P.y += P.vy * dt; if (P.y < -2.55) P.y = -2.55; P.step += il * dt; if (P.step > 0.75) { P.step = 0; S.sfx.stroke(); water.ring(P.x, P.z, 0.5); } S.under(P.y + EYE < w); if (P.y + EYE > w - 0.25 && ledge()) { P.mant = 0.75; S.sfx.stroke(); } return;
  }
  const sp = 3.5, ac = P.onG ? 13 : 4.2; P.vx += (wx * sp - P.vx) * Math.min(1, dt * ac); P.vz += (wz * sp - P.vz) * Math.min(1, dt * ac);
  P.kx *= Math.exp(-dt * 2.2); P.kz *= Math.exp(-dt * 2.2); jumpQ -= dt; if (jumpQ > 0 && (P.onG || P.air < 0.11) && P.vy <= 0.1) { P.vy = 4.75; P.onG = false; P.air = 1; jumpQ = 0; S.sfx.jump(); }
  const g = P.ground; let px = 0; if (P.onG && g?.vx) px = g.vx; moveXZ((P.vx + P.kx) * dt + px, (P.vz + P.kz) * dt);
  P.vy -= 13 * dt; const wasG = P.onG, vy = P.vy; let y = P.y + P.vy * dt; if (wasG && P.vy <= 0) y -= 0.06; P.ground = null; let best = -99; near((b) => { if (P.x + R > b.a[0] && P.x - R < b.b[0] && P.z + R > b.a[2] && P.z - R < b.b[2]) { if (P.vy <= 0 && y <= b.b[1] && P.y >= b.b[1] - 0.12 - Math.abs(b.vy ?? 0) && b.b[1] > best) (best = b.b[1]), (P.ground = b); if (P.vy > 0 && P.y + H <= b.a[1] + 0.02 && y + H > b.a[1]) (P.vy = 0), (y = b.a[1] - H - 0.001); } });
  if (P.ground) { P.y = best; P.vy = 0; if (!wasG && vy < -2) { S.sfx.land(); P.bob += 0.6; } P.onG = true; P.air = 0; } else { P.y = y + (wasG && P.vy <= 0 ? 0.06 : 0); P.onG = false; P.air += dt; }
  const v = Math.hypot(P.vx, P.vz); if (P.onG) { P.step += v * dt; if (P.step > 1.45) { P.step = 0; S.sfx.step(P.zone > 0 ? 1 : 0); } P.bob += v * dt * 4.3; const b = P.ground as Box | null; if (b && b.b[0] - b.a[0] > 0.3 && b.b[2] - b.a[2] > 0.3 && !b.vy && !b.vx) P.safe = [Math.max(b.a[0] + 0.1, Math.min(b.b[0] - 0.1, P.x)), P.y, Math.max(b.a[2] + 0.1, Math.min(b.b[2] - 0.1, P.z))]; }
  // how much of the feet is over nothing: the view leans towards the fall
  let l = 0, r = 0; if (P.onG && P.ground) { const b = P.ground as Box; const n = Math.min(b.b[0] - b.a[0], b.b[2] - b.a[2]); if (n < 0.7) { const e = (b.b[0] - b.a[0] < b.b[2] - b.a[2] ? (P.x - (b.a[0] + b.b[0]) / 2) * c : -(P.z - (b.a[2] + b.b[2]) / 2) * s) / 0.3; if (e > 0) r = e; else l = -e; l += (0.7 - n) * 0.5 * Math.sin(time * 1.9); } } P.roll += ((l - r) * 0.085 - P.roll) * dt * 5;
  const h = waveAt(P.z); if (h > 0.2 && w + h > P.y + 0.13 && P.y < 0.9) { P.kx = (P.x > -0.5 ? 1 : -1) * 5.5; P.kz = 2.5; P.vy = 1.6; P.onG = false; S.sfx.splash(0.9); }
}
function objects(dt: number) {
  for (const d of dyn) { const b = d.box; if (Math.abs(b.z - P.zone) > 1) continue; const on = P.ground === b && P.onG; if (d.kind === 's') { if (on && !d.t) S.sfx.creak(); d.t = Math.max(0, Math.min(2.4, d.t + (on ? dt : -dt * 0.75))); const y = d.s[1] - Math.max(0, d.t - 0.22) * 0.62; b.vy = y - b.b[1]; b.b[1] = y; b.a[1] = y - 0.3; if (on) P.y = y; } else { const x = d.s[0] + Math.sin(time * d.s[6]) * d.s[4] , o = (b.a[0] + b.b[0]) / 2; b.vx = x - o; b.a[0] = x - d.s[3] / 2; b.b[0] = x + d.s[3] / 2; } d.mesh.position.set((b.a[0] + b.b[0]) / 2, (b.a[1] + b.b[1]) / 2, (b.a[2] + b.b[2]) / 2); W.light(b.z, d.mesh.position.x, 0.9, d.mesh.position.z, (d.mesh.material as T.ShaderMaterial).uniforms.uL.value as T.Vector3); }
  const w = U.uWater.value; for (let i = balls.length; i--; ) { const b = balls[i], p = b.m.position; if (b.home) { if (b.got) continue; b.m.rotation.y += dt; if (Math.hypot(p.x - P.x, p.z - P.z) < 0.75 && Math.abs(p.y - P.y) < 1.2) { b.got = true; b.m.visible = false; P.balls++; hudBalls(); S.sfx.pick(); once('ball', t.ball, 5); } } else { b.t += dt; if (b.wet) { p.y += (w + 0.03 - p.y) * dt * 4; b.v.multiplyScalar(1 - dt); } else { b.v.y -= 11 * dt; if (p.y < w && b.v.y < 0) { b.wet = true; b.v.multiplyScalar(0.15); b.v.y = 0; splash(p.x, p.z, 0.8); M.mode = M.mode === 'rush' && P.swim && Math.hypot(M.x - P.x, M.z - P.z) < 1.5 ? 'rush' : 'ball'; M.tx = p.x; M.tz = p.z; M.t = 0; } } p.addScaledVector(b.v, dt); for (const q of W.boxes) if (q.m !== 5 && Math.abs(q.z - P.zone) <= 1 && p.x + 0.13 > q.a[0] && p.x - 0.13 < q.b[0] && p.y + 0.13 > q.a[1] && p.y - 0.13 < q.b[1] && p.z + 0.13 > q.a[2] && p.z - 0.13 < q.b[2]) { p.addScaledVector(b.v, -dt); if (p.y - 0.12 >= q.b[1]) (b.v.y = Math.abs(b.v.y) * 0.5), (b.v.x *= 0.8), (b.v.z *= 0.8); else (b.v.x *= -0.5), (b.v.z *= -0.5); break; } b.m.rotation.x += b.v.z * dt * 4; if (b.t > 14) { sc.remove(b.m); balls.splice(i, 1); continue; } } W.light(P.zone, p.x, p.y, p.z, (b.m.material as T.ShaderMaterial).uniforms.uL.value as T.Vector3); }
}
function throwBall() { if (st !== 'play' || P.balls <= 0 || P.swim) return; P.balls--; hudBalls(); const b = mkBall(), d = cam.getWorldDirection(new T.Vector3()); b.m.position.copy(cam.position).addScaledVector(d, 0.45); b.v.copy(d).multiplyScalar(9.5); b.v.y += 2.4; balls.push(b); S.sfx.jump(); }
function guard(dt: number) {
  const w = U.uWater.value, z = W.zones[P.zone], hall = P.zone > 0 && P.zone < 7 && -P.z > z.d0 + 0.2 && -P.z < z.d1 - 0.2; M.t += dt; const d = Math.hypot(M.x - P.x, M.z - P.z); M.near = d;
  // on the chair: the whistle
  if (M.chair >= 0) { const c = W.ent.chairs[M.chair], act = -P.z > z.d0 + 2.6 && -P.z < z.d1 - 2.6 && !P.swim; const a = Math.atan2(P.x - c[0], P.z + c[2]) - G.sit.rotation.y, y = Math.atan2(Math.sin(a), Math.cos(a)); G.sitHead.rotation.y += (Math.max(-1.9, Math.min(1.9, y)) - G.sitHead.rotation.y) * dt * (M.wh > 0 ? 9 : 1.6); G.sitHead.rotation.x = 0.16; G.sitHead.rotation.z = M.wh > 1 ? Math.sin(time * 31) * 0.05 : Math.sin(time * 0.7) * 0.12;
    if (M.wh < 0) { if (act) M.whN -= dt; if (M.whN < 0 && act && P.onG) { M.wh = 0; const pan = Math.max(-1, Math.min(1, ((c[0] - P.x) * Math.cos(P.yaw) + (c[2] + P.z) * Math.sin(P.yaw)) / 6)); S.sfx.whistle(pan); msg(t.freeze, 3.4, true); } }
    else { M.wh += dt; if (M.wh > 1.05 && M.wh < 3.4 && (Math.hypot(P.vx, P.vz) > 0.35 || (P.air > 0.1 && !P.onG))) return die(1); if (M.wh > 3.4) { M.wh = -1; M.whN = 7 + Math.random() * 6; $('msg').classList.remove('on'); S.sfx.ok(); } } $('red').style.opacity = String(M.wh > 0 ? 0.55 : 0); } else if (st === 'play') $('red').style.opacity = String(P.swim ? Math.max(0, 0.8 - d * 0.12) : M.anger > 0.5 ? (M.anger - 0.5) * 1.2 : 0);
  // in the water
  if (!hall) { M.anger = 0; M.y += (-1.8 - M.y) * dt; G.swim.visible = false; return; }
  const low = P.y < w + 0.95; if (Math.hypot(P.vx, P.vz) < 0.5 && low && !P.swim && M.wh < 0 && P.zone !== 6) P.idle += dt; else P.idle = Math.max(0, P.idle - dt * 3); M.anger = Math.max(0, Math.min(1.2, (P.idle - 5) / 8)); if (M.anger > 0.3) once('idle', t.idle);
  let gx: number, gz: number, sp: number; if (M.mode === 'rush') { gx = P.x; gz = P.z; sp = P.zone === 1 ? 1.75 : 2.5; if (!P.swim && P.mant <= 0) M.mode = 'lurk'; } else if (M.mode === 'ball') { gx = M.tx; gz = M.tz; sp = 3.4; if (M.t > 7) M.mode = P.swim ? 'rush' : 'lurk'; } else { const a = time * 0.13 + P.zone, k = 5.5 - Math.min(4.3, M.anger * 4.6); gx = P.x + Math.cos(a) * k * 0.6 + Math.sin(P.yaw) * k; gz = P.z + Math.sin(a) * k * 0.4 + Math.cos(P.yaw) * k; sp = 1.5 + d * 0.12; }
  const dx = gx - M.x, dz = gz - M.z, l = Math.hypot(dx, dz) + 1e-4, v = Math.min(sp, l * 1.6); M.x += (dx / l) * v * dt; M.z += (dz / l) * v * dt; M.x = Math.max(z.x0 + 0.4, Math.min(z.x1 - 0.4, M.x)); M.z = Math.min(-z.d0 - 0.4, Math.max(-z.d1 + 0.4, M.z));
  let block = false; for (const b of W.boxes) if (b.m !== 5 && b.z === P.zone && b.b[1] > w - 0.2 && b.a[1] < w && M.x + 0.3 > b.a[0] && M.x - 0.3 < b.b[0] && M.z + 0.3 > b.a[2] && M.z - 0.3 < b.b[2]) { block = true; break; }
  const up = block ? -1.7 : M.mode === 'rush' && d < 1.3 ? 0.02 : -0.02 + Math.sin(time * 1.1) * 0.03; M.y += (w + up - M.y) * dt * (block ? 5 : 2.2); G.swim.visible = M.chair < 0 || M.mode !== 'lurk' || true; G.swim.position.set(M.x, M.y, M.z); G.swim.rotation.set(0.12, Math.atan2(P.x - M.x, P.z - M.z), Math.sin(time * 1.7) * 0.07);
  if (!block && M.y > w - 0.2 && Math.random() < dt * (0.8 + v)) water.ring(M.x, M.z, 0.28 + v * 0.1); if ((M.breath -= dt) < 0 && d < 5 && !block) { M.breath = 6 + Math.random() * 5; S.sfx.breath(Math.max(-1, Math.min(1, ((M.x - P.x) * Math.cos(P.yaw) - (M.z - P.z) * Math.sin(P.yaw)) / 3))); }
  W.light(P.zone, M.x, w + 0.3, M.z, lit); G.light(lit.addScalar(0.02)); if (P.swim && P.mant <= 0 && d < 0.62) die(P.zone === 6 && w > 1 ? 3 : 0); if (M.anger >= 1.15) die(2);
}
function die(why: number) { if (st !== 'play') return; st = 'die'; dieT = 0; dieWhy = why; deaths++; S.sfx.scream(); S.under(false); G.grab.visible = true; $('msg').classList.remove('on'); platformMessage('level_failed'); sendEvent('death', { zone: P.zone, why }); if (document.pointerLockElement) document.exitPointerLock(); }
function dying(dt: number) {
  dieT += dt; const k = Math.min(1, dieT / 0.16), d = cam.getWorldDirection(tmp).clone(), sh = Math.max(0, 1 - dieT) * 0.03; G.grab.position.copy(cam.position).addScaledVector(d, 0.95 - k * 0.55 - Math.min(0.09, dieT * 0.07)); G.grab.position.y += 0.02; G.grab.position.x += (Math.random() - 0.5) * sh; G.grab.position.y += (Math.random() - 0.5) * sh; G.grab.quaternion.copy(cam.quaternion); G.grab.rotateZ(Math.sin(dieT * 33) * 0.05); G.hands.forEach((h, i) => { const s = i ? 1 : -1; h.position.set(s * (0.34 - k * 0.12), -0.34 + k * 0.18, 0.0 + k * 0.05); h.rotation.set(-1.15, s * -0.12, s * -0.12); });
  W.light(P.zone, cam.position.x, cam.position.y, cam.position.z, lit); G.light(lit.multiplyScalar(0.8).addScalar(0.16)); $('red').style.opacity = '0.85'; if (dieT > 0.85) $('fade').style.opacity = String(Math.min(1, (dieT - 0.85) * 3)); if (dieT > 1.35) { st = 'dead'; $('dT').textContent = t.dead; $('dS').textContent = t.d[dieWhy]; $('cont').textContent = t.go; $('cont').classList.toggle('hide', !rewardedSupported() || P.zone === 6); $('back').textContent = t.back; $('dead').classList.remove('hide'); $('menuB').classList.add('hide'); }
}
function flow() {
  const d = -P.z, z = zoneOf(d); if (z !== P.zone) { P.zone = z; showZone(z); resetM(); $('zone').textContent = t.zones[z]; $('zone').classList.add('on'); setTimeout(() => $('zone').classList.remove('on'), 2600); sendEvent('zone', { z }); platformMessage('level_started'); if (z === 2) setTimeout(() => once('wh', t.whistle, 5), 2800); if (z === 3) setTimeout(() => once('sink', t.sink), 2800); if (z === 4) setTimeout(() => once('wave', t.wave), 2800); if (z === 5) setTimeout(() => once('dark', t.dark), 2800); }
  W.ent.cps.forEach((c, i) => { if (i > P.cp && Math.abs(d - c.d) < 2.4 && Math.abs(P.x - c.x) < 1.4 && Math.abs(P.y - c.y) < 1) { P.cp = i; sv.cp = i; saveS(); S.sfx.ok(); msg(t.cp, 2); platformMessage('level_completed'); if (i >= 2) interstitialAtPause(); } });
  if (z === 1 && d > 14) once('first', t.first); if (z === 1 && d > 19.2) once('jump', touch ? t.jumpT : t.jump, 3);
  if (z === 6 && !rise && P.y > 0.55 && P.onG) { rise = true; S.sfx.thunder(); msg(t.rise, 4); } if (z === 6 && rise && U.uWater.value < 20.4 && P.y < 21.2) U.uWater.value += (Math.min(0.62, 0.30 + Math.max(0, P.y - U.uWater.value - 3.5) * 0.09)) * (1 / 60) * fdt; if (z !== 6) { if (z === 5) U.uWater.value = 0; rise = z === 7 ? rise : false; }
  if (z === 7 && d > 246.5) { st = 'win'; sv.cp = 0; const s = Math.floor(run); if (!sv.best || s < sv.best) sv.best = s; saveS(); $('wT').textContent = falls ? t.win2 : t.win; $('wS').textContent = t.stat(`${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`, falls, deaths); $('wB').textContent = t.again; $('win').classList.remove('hide'); $('menuB').classList.add('hide'); if (document.pointerLockElement) document.exitPointerLock(); sendEvent('win', { s, falls, deaths }); }
}
let fdt = 1, run = 0;
function view(dt: number) {
  const w = U.uWater.value, b = Math.sin(P.bob) * 0.028, ez = P.swim ? 0 : b; cam.position.set(P.x + Math.cos(P.yaw) * Math.cos(P.bob * 0.5) * 0.018, P.y + EYE + ez, P.z - Math.sin(P.yaw) * Math.cos(P.bob * 0.5) * 0.018); if (P.bob > 1e4) P.bob = 0; cam.rotation.set(P.pitch, P.yaw, P.roll + (P.swim ? Math.sin(time * 1.6) * 0.05 : 0), 'YXZ'); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); cam.getWorldDirection(U.uDir.value);
  const z = P.zone, dk = W.zones[z].dark, dd = -P.z, inDark = dk && dd > W.zones[z].d0 + 0.5 && dd < W.zones[z].d1 - 0.3; U.uFlash.value += ((inDark ? 6.5 : 0) - U.uFlash.value) * Math.min(1, dt * 3); W.light(z, P.x, Math.max(0.6, P.y + 1.4), P.z, lit); const l = lit.y * 0.7 + lit.x * 0.3 + (inDark ? 0.32 : 0); const e = Math.max(0.34, Math.min(2.2, 0.46 / Math.pow(l + 0.03, 0.7))); P.exp += (e - P.exp) * Math.min(1, dt * 1.6); U.uExp.value = P.exp; (water.mat.uniforms.uL.value as T.Vector3).copy(lit);
  // waves run towards the player
  if (z === 4) { const s = 13; U.uWave.value.set(0.72, -166 + ((time * 3.1) % s), s, -171); } else U.uWave.value.x = 0; void w;
}
function frame(dt: number, sim: boolean) {
  time += dt; U.uT.value = time; fdt = dt * 60; if (sim) { if (st === 'play') { run += dt; const n = Math.max(1, Math.ceil(dt / 0.012)); for (let i = 0; i < n && st === 'play'; i++) { player(dt / n); } objects(dt); if (st === 'play') guard(dt); if (st === 'play') flow(); } else if (st === 'die') { objects(dt); dying(dt); } S.ambience(dt, st === 'play' ? Math.max(P.swim ? Math.max(0.3, 1 - M.near * 0.12) : 0, M.anger, M.wh > 0 ? 0.6 : 0, M.near < 3 && G.swim.visible ? 0.4 : 0) : 0); }
  if (st === 'menu') { P.yaw = Math.sin(time * 0.1) * 0.25 + 0.12; } view(dt); if (st === 'menu') { cam.position.set(1.6, 2.2, -16); cam.rotation.set(-0.12, P.yaw + 0.1, 0, 'YXZ'); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); }
  if ((mt -= dt) < 0) $('msg').classList.remove('on'); if (water.mesh.visible) water.mirror(rd, sc, cam); rd.render(sc, cam);
}
let last = 0, slow = 0, fast = 0; let open = true; const paused = () => hostPause || (st === 'play' && (!locked || open));
let locked = false;
function loop(n: number) { requestAnimationFrame(loop); const raw = (n - last) / 1000; last = n; if (document.hidden) return; const p = paused(); frame(Math.min(0.05, raw), !p); if (raw < 0.2) { if (raw > 0.026) slow += raw; else fast += raw; if (slow + fast > 4) { if (slow > fast * 1.5 && gfx > 0.45) { gfx *= 0.8; size(); } slow = fast = 0; } } }
function size() { const w = innerWidth, h = innerHeight; pr = Math.min(devicePixelRatio || 1, touch ? 1.6 : 1.75) * gfx * (Number(Q.get('px')) || 1); rd.setPixelRatio(pr); rd.setSize(w, h, false); cam.aspect = w / h; cam.fov = w / h < 1 ? 84 : 72; cam.updateProjectionMatrix(); water.size(w, h, pr * (touch ? 0.45 : 0.6)); }

/* ---------- input and screens ---------- */
function lock() { if (touch) { locked = true; return; } const p = cv.requestPointerLock?.() as unknown as Promise<void> | undefined; p?.catch?.(noLock); }
/** some pages forbid catching the mouse: then you hold the button to look around */
function noLock() { if (drag || st !== 'play') return; drag = true; locked = true; menu(false); msg(t.drag, 6); }
let drag = false; const cv = $<HTMLCanvasElement>('cv');
function menu(on: boolean) { open = on; $('menu').classList.toggle('hide', !on); $('menuB').classList.toggle('hide', on || st !== 'play'); $('touch').classList.toggle('hide', on || !touch || st !== 'play'); if (on) { $('play').textContent = run > 0 || sv.cp > 0 ? t.cont : t.play; $('fresh').classList.toggle('hide', !(run > 0 || sv.cp > 0)); } }
function begin(cp: number) { P.cp = cp; seen.clear(); P.balls = 0; for (const b of balls) b.got = false; st = 'play'; shown = -1; P.zone = -1; respawn('cp'); P.zone = zoneOf(-P.z); showZone(P.zone); run = Math.max(run, 0.01); }
function ui() { $('ttl').textContent = t.title; $('sub').textContent = t.sub; $('fresh').textContent = t.fresh; $('keys').innerHTML = touch ? t.keysT : t.keys; $('snd').textContent = sv.sound ? t.sndOn : t.sndOff; }
function binds() {
  addEventListener('resize', size); addEventListener('keydown', (e: KeyboardEvent) => { if (!e.repeat) key[e.code] = true; if (e.code === 'Space') { jumpQ = 0.14; e.preventDefault(); } if (e.code === 'KeyE') throwBall(); if (/^Arrow/.test(e.code)) e.preventDefault(); }); addEventListener('keyup', (e: KeyboardEvent) => (key[e.code] = false)); addEventListener('blur', () => Object.keys(key).forEach((k) => (key[k] = false)));
  const turn = (x: number, y: number, k: number) => { if (st !== 'play') return; P.yaw -= x * k; P.pitch = Math.max(-1.45, Math.min(1.45, P.pitch - y * k)); };
  document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === cv || touch || drag; if (st === 'play') menu(!locked); }); document.addEventListener('pointerlockerror', noLock); document.addEventListener('mousemove', (e) => { if (document.pointerLockElement === cv || (drag && e.buttons)) turn(e.movementX, e.movementY, 0.0023); }); cv.addEventListener('mousedown', () => { if (locked && !drag && !touch) throwBall(); });
  let lk = -1, lx = 0, ly = 0, js = -1; const sk = $('stick'), nub = sk.firstElementChild as HTMLElement; cv.addEventListener('pointerdown', (e) => { if (!touch || st !== 'play') return; if (e.clientX < innerWidth * 0.45 && js < 0) { js = e.pointerId; stick(e); } else if (lk < 0) { lk = e.pointerId; lx = e.clientX; ly = e.clientY; } cv.setPointerCapture?.(e.pointerId); });
  const stick = (e: PointerEvent) => { const r = sk.getBoundingClientRect(); let x = (e.clientX - r.left - r.width / 2) / 52, y = (e.clientY - r.top - r.height / 2) / 52; const l = Math.hypot(x, y); if (l > 1) (x /= l), (y /= l); joy.x = Math.abs(x) < 0.12 ? 0 : x; joy.y = Math.abs(y) < 0.12 ? 0 : -y; nub.style.transform = `translate(${x * 42}px,${y * 42}px)`; };
  cv.addEventListener('pointermove', (e) => { if (e.pointerId === js) stick(e); else if (e.pointerId === lk) { turn(e.clientX - lx, e.clientY - ly, 0.0056); lx = e.clientX; ly = e.clientY; } }); const up = (e: PointerEvent) => { if (e.pointerId === js) { js = -1; joy.x = joy.y = 0; nub.style.transform = ''; } if (e.pointerId === lk) lk = -1; }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  $('bJump').addEventListener('pointerdown', (e) => { e.preventDefault(); jumpQ = 0.14; }); $('bThrow').addEventListener('pointerdown', (e) => { e.preventDefault(); throwBall(); });
  const go = (cp: number) => { S.start(); if (st === 'menu') begin(cp); lock(); if (touch) menu(false); }; $('play').onclick = () => go(sv.cp); $('fresh').onclick = () => { st = 'menu'; run = falls = deaths = 0; sv.cp = 0; saveS(); go(0); };
  $('snd').onclick = () => { sv.sound = !sv.sound; S.mute(!sv.sound); saveS(); ui(); }; $('menuB').onclick = () => { if (document.pointerLockElement) document.exitPointerLock(); locked = false; menu(true); };
  const back = (k: 'cp' | 'here') => { $('dead').classList.add('hide'); respawn(k); st = 'play'; lock(); menu(false); }; $('back').onclick = () => { interstitialAtPause(); back('cp'); }; $('cont').onclick = async () => { if (await showRewarded('continue')) back('here'); };
  $('wB').onclick = () => { $('win').classList.add('hide'); run = falls = deaths = 0; begin(0); lock(); menu(false); };
  document.addEventListener('visibilitychange', () => S.block('tab', document.hidden)); onPlatform('PAUSE_STATE_CHANGED', (p) => { hostPause = p; S.block('host', p); }); onPlatform('AUDIO_STATE_CHANGED', (a) => S.block('plat', !a)); S.block('plat', !(bridge()?.platform.isAudioEnabled ?? true)); S.mute(!sv.sound);
}
(async () => {
  await initBridge(); setLang(Q.get('lang') ?? bridge()?.platform.language ?? navigator.language); const pg = (n: number) => { $('play').textContent = `${t.load} ${Math.round(n)}%`; (bridge() as unknown as { setGameLoadingProgress?(n: number): void } | undefined)?.setGameLoadingProgress?.(n); };
  ui(); pg(5); setLow(touch); await loadS(); ui(); rd = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }); rd.outputColorSpace = T.LinearSRGBColorSpace; rd.autoClear = true; rd.setClearColor(0x0a1a1d);
  const gj = getJson(BASE, 'guard.json'); await W.load(BASE, pg); G = new Guard(await gj); pg(85); water = new Water(Q.has('nomirror') ? 0 : 1); build(); size(); P.zone = 1; showZone(1); G.swim.visible = false; binds(); pg(100); $<HTMLButtonElement>('play').disabled = false; ready = true; menu(true); requestAnimationFrame((n) => { last = n; loop(n); platformMessage('game_ready'); });
})();
(window as unknown as { __d: unknown }).__d = { P, M, U, W, key, get st() { return st; }, set st(v: St) { st = v; }, get ready() { return ready; }, frame, begin, respawn, die, jump: () => (jumpQ = 0.14), throwBall, setLocked: () => (locked = true), get stat() { return { falls, deaths, run }; }, rise: () => rise, dyn, msgText: () => $('msg').textContent };
