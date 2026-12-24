import * as T from 'three';
import { dynMat } from './world';
interface M { lo: number[]; hi: number[]; p: string; n: string; c: string; i: string }
const b = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer;
function geo(m: M) { const p = new Uint16Array(b(m.p)), v = new Float32Array(p.length); for (let i = 0; i < p.length; i++) v[i] = m.lo[i % 3] + (p[i] / 65535) * (m.hi[i % 3] - m.lo[i % 3]); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(v, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(b(m.n)), 3, true)); g.setAttribute('color', new T.BufferAttribute(new Uint8Array(b(m.c)), 3, true)); g.setIndex(new T.BufferAttribute(p.length / 3 < 65535 ? new Uint16Array(b(m.i)) : new Uint32Array(b(m.i)), 1)); return g; }
/** All the bodies of the Lifeguard: one that swims, one on the chair, one that grabs you. */
export class Guard {
  swim = new T.Group(); sit = new T.Group(); grab = new T.Group(); sitHead!: T.Mesh; mats: T.ShaderMaterial[] = []; hands: T.Mesh[] = []; eyes: T.MeshBasicMaterial;
  constructor(j: Record<string, M>) {
    const g = { head: geo(j.head), scream: geo(j.scream), body: geo(j.body), hand: geo(j.hand), swim: geo(j.swim) }; this.eyes = new T.MeshBasicMaterial({ color: 0xd8efe8 });
    const mk = (k: keyof typeof g, p: T.Object3D) => { const m = dynMat(-1); this.mats.push(m); const o = new T.Mesh(g[k], m); p.add(o); return o; };
    const eye = (p: T.Object3D, s = 1) => { for (const x of [-0.043, 0.043]) { const e = new T.Mesh(new T.SphereGeometry(0.0055 * s, 8, 6), this.eyes); e.position.set(x, 0.015, 0.092); p.add(e); } };
    const h = mk('head', this.swim); eye(h, 1.25); h.scale.setScalar(1.35); mk('swim', this.swim).scale.setScalar(1.1);
    mk('body', this.sit); this.sitHead = mk('head', this.sit); this.sitHead.position.set(0, 1.0, 0.04); this.sitHead.scale.setScalar(1.15); eye(this.sitHead, 1.3);
    const s = mk('scream', this.grab); eye(s, .85); s.scale.setScalar(1.25);
    for (const k of [-1, 1]) { const q = mk('hand', this.grab); q.scale.set(1.5 * k, 1.5, 1.5); if (k < 0) (q.material as T.ShaderMaterial).side = T.DoubleSide; this.hands.push(q); }
  }
  light(v: T.Vector3) { for (const m of this.mats) (m.uniforms.uL.value as T.Vector3).copy(v); }
}
