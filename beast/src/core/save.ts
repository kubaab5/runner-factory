import { bridge } from '../platform/bridge';
export interface SaveData { v: 1; coins: number; level: number; beast: string; name: string; zoo: { c: string; n: string }[]; colors: number[]; eyes: number[]; color: number; eye: number; races: number; wins: number; settings: { sound: boolean; music: boolean } }
const KEY = 'scrawly_save';
const fresh = (): SaveData => ({ v: 1, coins: 0, level: 1, beast: '', name: '', zoo: [], colors: [0, 1, 2, 3], eyes: [0], color: 0, eye: 0, races: 0, wins: 0, settings: { sound: true, music: true } });
let data = fresh();
const local = { get() { try { return localStorage.getItem(KEY); } catch { return null; } }, set(v: string) { try { localStorage.setItem(KEY, v); } catch { /* private mode */ } } };
export async function loadSave() {
  try {
    const b = bridge();
    const raw = b ? await b.storage.get([KEY], true) : local.get();
    const v = Array.isArray(raw) ? raw[0] : raw;
    const p = (typeof v === 'string' ? JSON.parse(v) : v) as Partial<SaveData> | null;
    if (p && typeof p === 'object') data = { ...fresh(), ...p, settings: { ...fresh().settings, ...(p.settings ?? {}) } };
  } catch { data = fresh(); }
}
export const save = {
  get data() { return data; },
  update(fn: (d: SaveData) => void) {
    fn(data);
    const s = JSON.stringify(data), b = bridge();
    if (b) void b.storage.set([KEY], [s]).catch(() => {}); else local.set(s);
  },
};
export function canSignIn() { const p = bridge()?.player; return !!p && p.isAuthorizationSupported && !p.isAuthorized; }
export async function signIn(): Promise<boolean> {
  const p = bridge()?.player;
  if (!p) return false;
  try { await p.authorize(); } catch { return false; }
  const g = data;
  await loadSave();
  const a = data, u = (x: number[], y: number[]) => [...new Set([...x, ...y])];
  data = { ...a, coins: Math.max(a.coins, g.coins), level: Math.max(a.level, g.level), beast: g.beast || a.beast, name: g.name || a.name, zoo: [...g.zoo, ...a.zoo].slice(0, 12), colors: u(a.colors, g.colors), eyes: u(a.eyes, g.eyes), races: Math.max(a.races, g.races), wins: Math.max(a.wins, g.wins) };
  save.update(() => {});
  return true;
}
