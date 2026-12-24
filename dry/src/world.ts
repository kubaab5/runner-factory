import * as T from 'three';
import { COMMON, LIT, TILE } from './glsl';

export interface Box { a: [number, number, number]; b: [number, number, number]; m: number; z: number; off?: boolean; vx?: number; vy?: number }
export interface Zone { name: string; d0: number; d1: number; x0: number; x1: number; h: number; dark: number; rise?: number }
export interface Ent { sink: number[][]; move: number[][]; chairs: number[][]; balls: number[][]; cps: { x: number; y: number; d: number; z: number }[]; exit: number[] }
interface Probe { lo: number[]; n: number[]; d: Uint8Array }
export const U = {
  uCam: { value: new T.Vector3() }, uDir: { value: new T.Vector3(0, 0, -1) }, uT: { value: 0 }, uWater: { value: 0 }, uExp: { value: 1 }, uFlash: { value: 0 }, uClip: { value: 0 }, uLinear: { value: 0 }, uGrain: { value: 0.035 }, uWet: { value: 1 },
  uWave: { value: new T.Vector4() }, uFogC: { value: new T.Color() }, uEnv: { value: null as T.Texture | null }, uEnvP: { value: new T.Vector3() }, uEnvA: { value: new T.Vector3() }, uEnvB: { value: new T.Vector3() }, uGlow: { value: new T.Vector3() },
};
const IN = () => (window as unknown as { DRY?: Record<string, unknown> }).DRY;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const getJson = async (base: string, f: string): Promise<any> => IN()?.[f] ?? (await fetch(base + f)).json();
let low = ''; export const setLow = (l: boolean) => (low = l ? '#define LOW\n' : '');
const b64 = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

export class World {
  zones: Zone[] = []; boxes: Box[] = []; ent!: Ent; groups: T.Group[] = []; envs: (T.WebGLCubeRenderTarget | null)[] = []; probes: Probe[] = []; em = 6;
  async load(base: string, on: (n: number) => void) {
    const j = (f: string) => getJson(base, f);
    const [lv, fc, pr] = await Promise.all([j('level.json'), j('faces.json'), j('probes.json')]);
    this.zones = lv.zones; this.ent = lv.ent; this.em = fc.em; this.probes = pr.map((p: { lo: number[]; n: number[]; d: string }) => ({ ...p, d: b64(p.d) }));
    this.boxes = lv.boxes.map((b: number[]) => ({ a: [b[0], b[1], b[2]], b: [b[3], b[4], b[5]], m: b[6], z: b[7] })); on(30);
    const L = new T.TextureLoader(); let k = 0;
    const tex = await Promise.all(this.zones.map((_, i) => L.loadAsync((IN()?.[`lm${i}.webp`] as string) ?? `${base}lm${i}.webp`).then((t) => { t.flipY = false; t.generateMipmaps = false; t.minFilter = T.LinearFilter; t.colorSpace = T.NoColorSpace; on(30 + (++k / this.zones.length) * 40); return t; })));
    this.zones.forEach((_, z) => {
      const P: number[] = [], N: number[] = [], C: number[] = [], M: number[] = [], I: number[] = [];
      for (const f of fc.faces as number[][]) {
        if (f[0] !== z) continue;
        const b = this.boxes[f[1]], a = f[2] >> 1, s = f[2] & 1, u = (a + 1) % 3, w = (a + 2) % 3, o = P.length / 3;
        for (const [x, y] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const p = [0, 0, 0], n = [0, 0, 0]; p[a] = s ? b.b[a] : b.a[a]; p[u] = x ? b.b[u] : b.a[u]; p[w] = y ? b.b[w] : b.a[w]; n[a] = s ? 1 : -1; P.push(...p); N.push(...n); C.push(x ? f[5] : f[3], y ? f[6] : f[4]); M.push(b.m); }
        I.push(...(s ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]).map((i) => i + o));
      }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(C, 2)); g.setAttribute('mt', new T.Float32BufferAttribute(M, 1)); g.setIndex(I);
      const G = new T.Group(), mesh = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { ...U, uLm: { value: tex[z] }, uEM: { value: this.em } }, vertexShader: 'attribute float mt; varying vec3 vP,vN; varying vec2 vU; varying float vM; void main(){ vP=position; vN=normal; vU=uv; vM=mt; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `${low}${COMMON}${TILE}${LIT} uniform sampler2D uLm; uniform float uEM; varying vec3 vP,vN; varying vec2 vU; varying float vM; void main(){ if(uClip>.5&&vP.y<uWater-.02) discard; vec3 e=texture2D(uLm,vU).rgb; e*=e*uEM; vec3 n=normalize(vN); vec2 uv=abs(n.y)>.5?vP.xz:(abs(n.x)>.5?vP.zy:vP.xy); gl_FragColor=fin(shade(vP,n,int(vM+.5),uv,e,0.),1.); }` }));
      G.add(mesh);
      // lamps and windows
      const lp: number[] = [], lc: number[] = [], raw = LIGHTS(this.boxes, z);
      for (const b of raw) { const g2 = new T.BoxGeometry(b.b[0] - b.a[0], b.b[1] - b.a[1], b.b[2] - b.a[2]).toNonIndexed(), q = g2.getAttribute('position'); const day = Math.min(b.b[0] - b.a[0], b.b[2] - b.a[2]) < 0.1 ? 1 : 0; for (let i = 0; i < q.count; i++) { lp.push(q.getX(i) + (b.a[0] + b.b[0]) / 2, q.getY(i) + (b.a[1] + b.b[1]) / 2, q.getZ(i) + (b.a[2] + b.b[2]) / 2); lc.push(...lampColor(b, day)); } }
      if (lp.length) { const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(lp, 3)); lg.setAttribute('col', new T.Float32BufferAttribute(lc, 3)); G.add(new T.Mesh(lg, new T.ShaderMaterial({ uniforms: U, vertexShader: 'attribute vec3 col; varying vec3 vP,vC; void main(){ vP=position; vC=col; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `${low}${COMMON} varying vec3 vP,vC; void main(){ vec3 c=vC*(.9+.1*vn(vP.zy*vec2(.7,2.)+3.)); gl_FragColor=fin(wet(c,vP,vec3(.4)),1.); }` }))); }
      G.visible = false; this.groups.push(G);
    });
  }
  /** soft light at a point, for things that move */
  light(z: number, x: number, y: number, zz: number, out: T.Vector3) {
    const p = this.probes[z], q = [x, y, zz].map((v, i) => Math.max(0, Math.min(p.n[i] - 1.001, (v - p.lo[i]) / 1.5))), f = q.map(Math.floor), r = [0, 0, 0]; let W = 0;
    for (let i = 0; i < 8; i++) { const c = [i & 1, (i >> 1) & 1, i >> 2], w = c.reduce((s, v, k) => s * (v ? q[k] - f[k] : 1 - q[k] + f[k]), 1) + 1e-5, o = ((f[2] + c[2]) * p.n[1] * p.n[0] + (f[1] + c[1]) * p.n[0] + f[0] + c[0]) * 3; if (p.d[o] === 255 && p.d[o + 1] === 0) continue; W += w; for (let k = 0; k < 3; k++) r[k] += w * (p.d[o + k] / 255) ** 2 * this.em; }
    return W ? out.set(r[0] / W, r[1] / W, r[2] / W) : out.set(0.05, 0.05, 0.05);
  }
  /** one still reflection picture per zone, taken from its middle */
  makeEnv(rd: T.WebGLRenderer, sc: T.Scene, z: number, size: number) {
    if (this.envs[z]) return; const q = this.zones[z], rt = new T.WebGLCubeRenderTarget(size, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }), cam = new T.CubeCamera(0.05, 120, rt); cam.position.set(z === 6 ? 4 : z === 5 ? 1.5 : 0, z === 7 ? 23.5 : 2, -(q.d0 + q.d1) / 2);
    const vis = this.groups.map((g) => g.visible); this.groups.forEach((g, i) => (g.visible = Math.abs(i - z) <= 1)); U.uLinear.value = 1; const c0 = U.uCam.value.clone(), f0 = U.uFlash.value; U.uFlash.value = 0; U.uCam.value.copy(cam.position); cam.update(rd, sc); U.uCam.value.copy(c0); U.uFlash.value = f0; U.uLinear.value = 0; this.groups.forEach((g, i) => (g.visible = vis[i])); this.envs[z] = rt;
  }
  setEnv(z: number) { const q = this.zones[z], e = this.envs[z]; if (!e) return; U.uEnv.value = e.texture; U.uEnvP.value.set(z === 6 ? 4 : z === 5 ? 1.5 : 0, z === 7 ? 23.5 : 2, -(q.d0 + q.d1) / 2); U.uEnvA.value.set(q.x0, -2.6, -q.d1); U.uEnvB.value.set(q.x1, q.h, -q.d0); }
}
const LIGHTS = (b: Box[], z: number) => b.filter((q) => q.m === 5 && q.z === z);
function lampColor(b: Box, day: number): number[] {
  const w = b.b[0] - b.a[0], h = b.b[1] - b.a[1], d = b.b[2] - b.a[2];
  if (b.z === 5) return h > 0.3 ? [9, 0.6, 0.35] : w > 1.5 ? [0.6, 5, 1.8] : [3, 4.2, 5];
  if (day && d > 20) return b.z === 4 ? [6.5, 5.6, 4.1] : [4.6, 5.8, 6.8];
  if (b.z === 7) return [7, 7.3, 7]; if (b.z === 3) return [7, 5.4, 3.2]; return w * d < 1 && !day ? [6, 5, 3.6] : [4.6, 5.6, 5.9];
}
/** material for moving things: vertex colours or a tile pattern, lit by the probes */
export function dynMat(tile: number, extra = '') {
  return new T.ShaderMaterial({ uniforms: { ...U, uL: { value: new T.Vector3(0.5, 0.5, 0.5) }, uWetSkin: { value: 0 } }, vertexColors: tile < 0,
    vertexShader: 'varying vec3 vP,vN,vO,vC,vOn; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vO=position; vOn=normal; vN=mat3(modelMatrix)*normal; ' + (tile < 0 ? 'vC=color;' : 'vC=vec3(1.);') + ' gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `${low}${COMMON}${TILE}${LIT} uniform vec3 uL; uniform float uWetSkin; varying vec3 vP,vN,vO,vC,vOn; void main(){ if(uClip>.5&&vP.y<uWater-.02) discard; vec3 n=normalize(vN);` + (tile < 0
      ? `vec3 V=normalize(uCam-vP); vec3 al=vC*vC; vec3 L=uL*(.62+.55*n.y*.5+.35*max(0.,dot(n,normalize(vec3(.4,.7,.5)))))+torch(vP,n)*1.1; vec3 c=al*L; float f=.03+.5*pow(1.-max(dot(n,V),0.),4.); vec3 R=reflect(-V,normalize(n+(vec3(vn(vO.xy*160.),vn(vO.yz*160.),vn(vO.zx*160.))-.5)*.25)); c+=env(vP,R,2.5)*f*.55+torch(vP,n)*pow(max(dot(R,V),0.),30.)*.5; ${extra} gl_FragColor=fin(wet(c,vP,uL*.5+uGlow),1.);`
      : `vec3 o=abs(vOn); vec2 uv=o.y>.5?vO.xz:(o.x>.5?vO.zy:vO.xy); vec3 e=uL*(n.y>.5?1.15:n.y<-.5?.4:.8); gl_FragColor=fin(shade(vP,n,${tile},uv+.5,e,1.),1.);`) + '}' });
}
