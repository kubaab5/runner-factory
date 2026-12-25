import * as T from 'three'; import { texUrl } from './util';
/** One set of materials for the whole house. `b` files hold the relief in red and the roughness in green. */
export const MAT: Record<string, T.MeshStandardMaterial> = {}; export let marksMat: T.MeshStandardMaterial;
const KIND: [string, number, number][] = [['w0', 2, 1], ['w1', 2, 1], ['w2', 2, 1], ['w3', 2, 1], ['f0', 2.2, 1], ['f1', 1.5, 1], ['c0', 2.6, 1], ['wood', 1.2, 0], ['cloth', 1.5, 0], ['rug', 3, 1], ['doll', 1.4, 0]];
export async function loadMats(base: string, aniso: number, low: boolean, pg: (k: number) => void) {
  const L = new T.TextureLoader(); let n = 0; const tx = async (f: string, srgb: boolean) => { const t = await L.loadAsync(texUrl(base, f)); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = T.SRGBColorSpace; pg(++n / (KIND.length * 2 + 1)); return t; };
  await Promise.all(KIND.map(async ([k, bump, plain]) => { const [a, b] = await Promise.all([tx(`${k}.webp`, true), tx(`${k}_b.webp`, false)]); MAT[k] = new T.MeshStandardMaterial({ map: a, bumpMap: low ? null : b, bumpScale: bump, roughnessMap: b, roughness: 1, metalness: 0, vertexColors: !plain, shadowSide: T.DoubleSide }); }));
  MAT.doll.color.setScalar(0.66); MAT.paint = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, bumpMap: low ? null : MAT.cloth.bumpMap, bumpScale: 0.4, shadowSide: T.DoubleSide }); MAT.metal = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.75, shadowSide: T.DoubleSide }); MAT.glow = new T.MeshBasicMaterial({ vertexColors: true }) as unknown as T.MeshStandardMaterial;
  const mk = await tx('marks.webp', true); marksMat = new T.MeshStandardMaterial({ map: mk, transparent: true, depthWrite: false, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2 });
}
