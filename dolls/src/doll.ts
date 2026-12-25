import * as T from 'three'; import { MAT } from './mats'; import { geo, mix, skeleton, wrap, type M } from './util'; import type { House } from './house';
type Pose = Record<string, [number, number?, number?]>; const D = 0.01745;
/** Angles in degrees. Limb forward: negative x. Knee: positive x. Elbow: negative x. L is the doll's left (+x) */
const P: Record<string, Pose> = {
  stand: { head: [6, 0, 9], uaL: [4, 0, 5], uaR: [2, 0, -5], faL: [-14], faR: [-8], thL: [-2, 0, 2], thR: [3, 0, -2], shR: [4] },
  shop: { head: [-6, 24], chest: [0, 8], uaL: [-24, 0, 22], faL: [-78, 0, 0], haL: [0, 0, 20], uaR: [10, 0, -26], faR: [-30], thL: [-10, 0, 3], shL: [16], thR: [6] },
  shop2: { head: [4, -30, -5], uaL: [6, 0, 12], faL: [-10], uaR: [-60, 0, -14], faR: [-40], haR: [-30], thL: [3], thR: [-8], shR: [12] },
  hang: { head: [38, 0, 16], chest: [14], uaL: [-10, 0, 3], uaR: [-14, 0, -3], faL: [-4], faR: [-6], thL: [-3], shL: [6], thR: [-3], shR: [6] },
  walk1: { hips: [6], chest: [8, 12], head: [-10, -8, 14], uaL: [22, 0, 8], faL: [-24], uaR: [-34, 0, -8], faR: [-38], thL: [-34], shL: [18], ftL: [10], thR: [20], shR: [30], ftR: [-28] },
  walk2: { hips: [6], chest: [8, -12], head: [-10, 8, -14], uaR: [22, 0, -8], faR: [-24], uaL: [-34, 0, 8], faL: [-38], thR: [-34], shR: [18], ftR: [10], thL: [20], shL: [30], ftL: [-28] },
  bent1: { hips: [18], chest: [38, 10], head: [-46, 0, 24], uaL: [-20, 0, 26], faL: [-46], uaR: [-52, 0, -18], faR: [-18], haR: [-25], thL: [-52], shL: [42], ftL: [-6], thR: [8], shR: [34], ftR: [-30] },
  bent2: { hips: [18], chest: [34, -14], head: [-40, 0, -28], uaR: [-10, 0, -38], faR: [-70], uaL: [-68, 0, 14], faL: [-12], haL: [-30], thR: [-50], shR: [40], ftR: [-6], thL: [8], shL: [34], ftL: [-30] },
  reach1: { hips: [10], chest: [14, 6], head: [-22, 0, 10], uaL: [-86, -8, 10], faL: [-14], haL: [-34], uaR: [-74, 8, -12], faR: [-26], haR: [-28], thL: [-40], shL: [26], ftL: [4], thR: [18], shR: [26], ftR: [-28] },
  reach2: { hips: [12], chest: [18, -10], head: [-26, 0, -16], uaR: [-96, 6, -8], faR: [-8], haR: [-40], uaL: [-58, 0, 24], faL: [-58], haL: [-20], thR: [-42], shR: [28], ftR: [4], thL: [18], shL: [28], ftL: [-28] },
  face: { hips: [8], chest: [16], head: [-14, 0, 18], uaL: [-92, -14, 12], faL: [-34], haL: [-20], uaR: [-92, 14, -12], faR: [-34], haR: [-20], thL: [-22], shL: [16], thR: [14], shR: [14] },
};
const WALK = [['walk1', 'walk2'], ['bent1', 'bent2'], ['reach1', 'reach2']]; const eye = new T.MeshBasicMaterial({ color: new T.Color(5, 4.9, 4.2) }), eg = new T.SphereGeometry(0.0085, 10, 8); const Q = new T.Quaternion(), E1 = new T.Euler(), V = new T.Vector3();
export class Doll {
  root = new T.Group(); body: T.SkinnedMesh; b: Record<string, T.Bone>; private rest: T.Vector3; eyes = new T.Group(); x = 0; z = 0; yaw = 0; awake = false; seen = false; dist = 99; walk = 0; stepN = 0; near = 0; moved = 0; headY = 0; tall: number; hunt = 0; look = 0;
  constructor(J: Record<string, M> & { dbones: [string, string | null, number[]][] }, public kind: 0 | 1, sv: number) {
    const { b, L } = skeleton(J.dbones); this.b = b; this.rest = b.hips.position.clone(); const g = (CACHE[kind] ??= geo(kind ? J.doll2 : J.doll)); this.body = new T.SkinnedMesh(g, MAT.doll); this.body.add(b.hips); this.body.updateMatrixWorld(true); this.body.bind(new T.Skeleton(L)); this.body.castShadow = this.body.receiveShadow = true; this.body.frustumCulled = false; this.root.add(this.body);
    for (const s of kind ? [-1] : [-1, 1]) { const e = new T.Mesh(eg, eye); e.position.set(s * 0.0325, 0.162, 0.079); this.eyes.add(e); } b.head.add(this.eyes); this.eyes.visible = false; this.tall = kind ? 1.12 : 0.98 + sv * 0.05; this.root.scale.setScalar(this.tall); if (kind) { b.uaL.scale.y = b.uaR.scale.y = 1.12; b.head.scale.setScalar(1.05); }
  }
  put(x: number, z: number, yaw: number) { this.x = x; this.z = z; this.yaw = yaw; this.root.position.set(x, 0, z); this.root.rotation.y = yaw; }
  pose(n: string, j = 0) { const p = P[n]; for (const k in this.b) { const a = p[k] ?? [0], r = () => (Math.random() - 0.5) * j; this.b[k].quaternion.setFromEuler(E1.set((a[0] + r()) * D, ((a[1] ?? 0) + r()) * D, ((a[2] ?? 0) + r()) * D)); } this.look = 0; this.ground(); }
  /** the lowest foot stands on the floor */
  private ground() { this.b.hips.position.copy(this.rest); this.b.hips.updateWorldMatrix(true, true); let m = 9; for (const k of ['ftL', 'ftR']) for (const [y, z] of [[-0.09, 0.14], [-0.09, -0.06]]) { V.set(0, y, z).applyMatrix4(this.b[k].matrixWorld); m = Math.min(m, V.y); } this.b.hips.position.y -= m / this.tall; }
  /** the head finds you */
  face(px: number, py: number, pz: number, k = 1) { this.b.hips.updateWorldMatrix(true, true); this.b.chest.getWorldQuaternion(Q).invert(); this.b.head.getWorldPosition(V); V.set(px - V.x, py - V.y - 0.12, pz - V.z).applyQuaternion(Q); const y = Math.atan2(V.x, V.z), p = -Math.atan2(V.y, Math.hypot(V.x, V.z)); this.b.head.quaternion.setFromEuler(E1.set(Math.max(-1.0, Math.min(0.9, p)) * k, Math.max(-1.75, Math.min(1.75, y)) * k, (this.kind ? -0.3 : 0.22) * k, 'YXZ')); }
  step(dt: number, h: House, F: Float32Array, px: number, pz: number, sp: number) {
    const k = h.cell(this.x, this.z), d = Math.hypot(px - this.x, pz - this.z); let tx = px, tz = pz; if (!(d < 5 && h.clear(this.x, this.z, px, pz, 0.3))) { let q = k; for (let i = 0; i < 3; i++) { const e = h.down(F, q); if (e === q) break; q = e; } [tx, tz] = h.xz(q); if (q === k) { const e = h.down(F, k); [tx, tz] = h.xz(e); } } const a = Math.atan2(tx - this.x, tz - this.z), l = Math.hypot(tx - this.x, tz - this.z), m = Math.min(l, sp * dt); this.x += Math.sin(a) * m; this.z += Math.cos(a) * m; this.yaw += wrap(a - this.yaw) * Math.min(1, dt * 12); this.moved += m; this.walk += m; this.root.position.set(this.x, 0, this.z); this.root.rotation.y = this.yaw;
    if (this.walk > (this.kind ? 0.62 : 0.52)) { this.walk = 0; this.stepN++; const set = d < 3.4 ? 2 : this.kind || (this.stepN >> 3) % 2 ? 1 : 0; this.pose(WALK[set][this.stepN % 2], 9); this.face(px, 1.5, pz); return true; } return false;
  }
  headPos(v: T.Vector3) { this.b.head.updateWorldMatrix(true, false); return v.set(0, 0.16, 0.05).applyMatrix4(this.b.head.matrixWorld); }
}
const CACHE: T.BufferGeometry[] = []; export { mix };
