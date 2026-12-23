/* Rivals: hand-written doodles, run through the same rules as the player's drawing. */
import { makeBeast, type Beast, type P } from '../core/beast';
const oval = (cx: number, cy: number, rx: number, ry: number, n = 14, wob = 0): P[] => Array.from({ length: n + 1 }, (_, i) => { const a = (i / n) * 6.283, k = 1 + wob * Math.sin(a * 3); return { x: cx + Math.cos(a) * rx * k, y: cy + Math.sin(a) * ry * k }; });
const L = (...v: number[]): P[] => { const r: P[] = []; for (let i = 0; i < v.length; i += 2) r.push({ x: v[i], y: v[i + 1] }); return r; };
export const PRESETS: { ru: string; en: string; color: number; s: P[][] }[] = [
  { ru: 'Гусь Аркадий', en: 'Arkady the Goose', color: 5, s: [L(0.9, 1.9, 1.3, 1.5, 2, 1.45, 2.4, 1.5, 2.5, 0.8, 2.75, 0.55, 3.05, 0.7, 2.95, 1, 2.8, 1.9, 2.4, 2.4, 1.5, 2.4, 0.9, 1.9), L(1.6, 2.4, 1.5, 3.1, 1.85, 3.15), L(2.1, 2.4, 2.1, 3.1, 2.45, 3.15), L(1.6, 1.6, 1, 0.9, 1.5, 0.8)] },
  { ru: 'Такса Длинная', en: 'Longest Dachshund', color: 1, s: [L(0.5, 1.6, 2.9, 1.5, 3.1, 1, 3.7, 1.2, 3.6, 1.6, 3.2, 1.8, 3, 2.2, 0.6, 2.2, 0.5, 1.6), L(0.8, 2.2, 0.8, 2.8), L(1.3, 2.2, 1.35, 2.8), L(2.4, 2.2, 2.4, 2.8), L(2.8, 2.2, 2.85, 2.8), L(0.5, 1.7, 0.2, 1.1)] },
  { ru: 'Картошка-Босс', en: 'Boss Potato', color: 6, s: [oval(2, 1.7, 1, 0.85, 14, 0.07), L(1.5, 2.4, 1.3, 3.3, 1.6, 3.35), L(2.4, 2.4, 2.6, 3.3, 2.9, 3.3)] },
  { ru: 'Паук Геннадий', en: 'Gennady the Spider', color: 3, s: [oval(2, 1.7, 0.6, 0.5), L(1.5, 1.9, 0.9, 2.1, 0.8, 3), L(1.8, 2.1, 1.5, 2.5, 1.5, 3.1), L(2.2, 2.1, 2.5, 2.5, 2.5, 3.1), L(2.5, 1.9, 3.1, 2.1, 3.2, 3)] },
  { ru: 'Стрекоза Мотор', en: 'Turbo Dragonfly', color: 2, s: [L(0.8, 1.8, 2.6, 1.6, 3, 1.4, 3.3, 1.7, 3, 2, 2.6, 2, 0.8, 2, 0.8, 1.8), L(2, 1.7, 1.3, 0.5, 1.9, 0.6, 2.1, 1.6), L(2.3, 1.7, 2.3, 0.4, 2.9, 0.6, 2.4, 1.6), L(1.6, 2, 1.5, 2.8), L(2.6, 2, 2.7, 2.8)] },
  { ru: 'Динозавр Толик', en: 'Tolik the Dino', color: 4, s: [L(0.5, 2, 1.4, 1.6, 2, 1.3, 2.2, 0.5, 3.2, 0.5, 3.2, 1, 2.7, 1.1, 2.6, 2.1, 1.8, 2.5, 0.5, 2), L(1.6, 2.4, 1.6, 3.4, 2, 3.4), L(2.2, 2.4, 2.2, 3.4, 2.6, 3.4), L(2.6, 1.5, 3, 1.7)] },
  { ru: 'Пылесос с Ногами', en: 'Vacuum with Legs', color: 0, s: [L(0.9, 1.5, 2.6, 1.5, 2.6, 2.4, 0.9, 2.4, 0.9, 1.5), L(1.2, 2.4, 1.2, 3, 1.6, 3, 1.6, 2.6), L(2.3, 2.4, 2.3, 3, 2.7, 3, 2.7, 2.6), L(2.6, 1.7, 3.2, 0.9, 3.6, 1.2)] },
  { ru: 'Краб Недоволен', en: 'Displeased Crab', color: 5, s: [oval(2, 1.9, 1.1, 0.5), L(1.1, 1.8, 0.6, 1.1, 0.9, 0.8), L(2.9, 1.8, 3.4, 1.1, 3.1, 0.8), L(1.3, 2.3, 1, 3), L(1.8, 2.4, 1.7, 3.1), L(2.3, 2.4, 2.4, 3.1), L(2.7, 2.3, 3, 3)] },
];
export const preset = (i: number, lang: 'ru' | 'en'): Beast => { const p = PRESETS[i % PRESETS.length]; return makeBeast(p.s, p.color, p[lang]); };
