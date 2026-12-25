/* Files made by tools/audio.py, mixed here: a bed for the house, a second one that comes with fear, and voices placed left or right. */
import { getBase } from './base';
let ac: AudioContext | null = null, out: GainNode, bedG: GainNode, fearG: GainNode, heart = 0, muted = false; const blocked = new Set<string>(), B: Record<string, AudioBuffer> = {}, raw: Record<string, ArrayBuffer> = {};
const N: Record<string, number> = { amb: 0, fear: 0, step: 4, tap: 4, creak: 3, joint: 3, scrape: 3, laugh: 3, whisper: 2, breath: 0, box: 0, knock: 0, slam: 0, flick: 2, key: 0, blow: 0, lock: 0, beat: 0, scare: 0, sting: 0, win: 0 }, last: Record<string, number> = {}; export type Snd = keyof typeof N;
const files = Object.entries(N).flatMap(([k, n]) => (n ? Array.from({ length: n }, (_, i) => k + i) : [k]));
export async function preload() { const inl = (window as unknown as { DRY?: Record<string, Uint8Array> }).DRY, base = getBase(); await Promise.all(files.map(async (f) => { try { const u = inl?.[`${f}.mp3`]; raw[f] = u ? (u.slice().buffer as ArrayBuffer) : await (await fetch(`${base}snd/${f}.mp3`)).arrayBuffer(); } catch { /* the game goes on without this sound */ } })); }
const lvl = () => { if (ac) out.gain.setTargetAtTime(muted || blocked.size ? 0 : 0.95, ac.currentTime, 0.05); };
export const mute = (m: boolean) => { muted = m; lvl(); };
export const block = (k: string, on: boolean) => { if (on) blocked.add(k); else blocked.delete(k); lvl(); if (ac) void (blocked.size ? ac.suspend() : ac.resume()); };
export function setSuspended(s: boolean) { block('ad', s); }
export function start() {
  if (ac) { if (!blocked.size) void ac.resume(); return; } try { ac = new AudioContext(); } catch { return; } const c = ac; out = c.createGain(); out.gain.value = 0; const cp = c.createDynamicsCompressor(); cp.threshold.value = -12; out.connect(cp).connect(c.destination); bedG = c.createGain(); fearG = c.createGain(); bedG.gain.value = 0.7; fearG.gain.value = 0; bedG.connect(out); fearG.connect(out);
  for (const f of files) if (raw[f]) void c.decodeAudioData(raw[f]).then((b) => { B[f] = b; delete raw[f]; if (f === 'amb' || f === 'fear') { const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = 0.03; s.loopEnd = b.duration - 0.03; s.connect(f === 'amb' ? bedG : fearG); s.start(); } }).catch(() => {}); lvl();
}
/** far: 0 next to you, 1 behind several walls */
export function play(k: string, v: number, pan = 0, rate = 1, far = 0) { if (!ac || muted || blocked.size) return; const n = N[k]; let i = 0; if (n) { i = Math.floor(Math.random() * n); if (i === last[k]) i = (i + 1) % n; last[k] = i; } const b = B[n ? k + i : k]; if (!b) return; const s = ac.createBufferSource(), g = ac.createGain(), p = ac.createStereoPanner(), l = ac.createBiquadFilter(); s.buffer = b; s.playbackRate.value = rate * (0.95 + Math.random() * 0.1); g.gain.value = v; p.pan.value = Math.max(-1, Math.min(1, pan)); l.type = 'lowpass'; l.frequency.value = 16000 * Math.pow(0.045, Math.max(0, Math.min(1, far))); s.connect(l).connect(g).connect(p).connect(out); s.start(); }
/** fear 0..1 brings up the second bed and the heartbeat; hush makes the house hold its breath */
export function ambience(dt: number, fear: number, hush: boolean) { if (!ac) return; fearG.gain.setTargetAtTime(hush ? 0 : fear * fear * 0.95, ac.currentTime, hush ? 0.08 : 0.5); bedG.gain.setTargetAtTime(hush ? 0.12 : 0.7, ac.currentTime, 0.2); heart -= dt; if (fear > 0.3 && heart < 0) { play('beat', 0.15 + fear * 0.6); heart = 1.15 - fear * 0.6; } }
