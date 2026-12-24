/* A living New Year card. The drawing and the words travel inside the link, there is no server. */
import './card.css';
import { bbox, decode, dist, encode, INK, makeBeast, MAX_LIMBS, PAD, polyLen, simplify, type Beast, type P } from './core/beast';
import { COLORS, drawIdle, face, trace } from './game/draw';
import { PRESETS } from './game/presets';

const TX = {
  ru: { s1: 'Нарисуй тело одной линией', s2: 'Теперь лапы и хвост: каждая линия отдельно', s3: 'Готово? Оживляй!', undo: 'Назад', dice: 'Нарисуй за меня', go: 'Оживить', to: 'Кому', from: 'От кого', text: 'Что он скажет', idea: 'Придумай за меня', see: 'Посмотреть', send: 'Отправить', edit: 'Изменить', mine: 'Нарисовать в ответ', again: 'Ещё раз', gift: (n: string) => (n ? `${n}, тебе подарок!` : 'Тебе подарок!'), tap: ['Тапни по коробке', 'Там кто-то живой. Ещё!', 'Почти! Ещё раз!'], by: (n: string) => `Нарисовано от руки. ${n}`, left: 'До Нового года', d: 'д', copied: 'Ссылка скопирована. Отправь другу!', nohost: 'Отправка заработает, когда открытка получит свой адрес', share: (n: string) => (n ? `${n}, тебе подарок. Внутри кто-то живой:` : 'Тебе подарок. Внутри кто-то живой:'),
    ideas: ['С Новым годом! Меня рисовали три секунды, а любят тебя всю жизнь.', 'С Новым годом! Денег не дарю, я сам нарисованный.', 'Пусть в новом году тебе везёт больше, чем мне с лапами!', 'С Новым годом! Оливье без меня не начинайте.', 'Желаю, чтобы понедельники в новом году отменили!', 'С Новым годом! Долг верни до курантов. Шучу. Или нет.', 'Пусть всё, что в этом году шло криво, пойдёт ровно. Не как я!'] },
  ky: { s1: 'Денесин бир сызык менен тарт', s2: 'Эми буттары: ар бир сызык өзүнчө бут', s3: 'Даярбы? Жандандыр!', undo: 'Артка', dice: 'Мен үчүн тарт', go: 'Жандандыр', to: 'Кимге', from: 'Кимден', text: 'Ал эмне дейт', idea: 'Мен үчүн ойлоп тап', see: 'Көрүү', send: 'Жөнөтүү', edit: 'Өзгөртүү', mine: 'Жооп тартуу', again: 'Дагы бир жолу', gift: (n: string) => (n ? `${n}, сага белек!` : 'Сага белек!'), tap: ['Кутучаны бас', 'Ичинде бирөө бар. Дагы!', 'Аз калды! Дагы бир жолу!'], by: (n: string) => `Кол менен тартылган. ${n}`, left: 'Жаңы жылга чейин', d: 'к', copied: 'Шилтеме көчүрүлдү. Досуңа жөнөт!', nohost: 'Жөнөтүү открытканын өз дареги болгондо иштейт', share: (n: string) => (n ? `${n}, сага белек. Ичинде бирөө бар:` : 'Сага белек. Ичинде бирөө бар:'),
    ideas: ['Жаңы жылың менен! Мени үч секундада тартышты, а сени өмүр бою жакшы көрүшөт.', 'Жаңы жылың менен! Акча бербейм, өзүм тартылганмын.', 'Жаңы жылда бактылуу бол! Бешбармакты менсиз баштаба.', 'Жаңы жылда баары түз жүрсүн. Мендей кыйшык эмес!'] },
  en: { s1: 'Draw a body with one line', s2: 'Now legs and a tail: one line each', s3: 'Ready? Bring it to life!', undo: 'Undo', dice: 'Draw it for me', go: 'Bring it to life', to: 'To', from: 'From', text: 'What it says', idea: 'Write it for me', see: 'See it', send: 'Send', edit: 'Edit', mine: 'Draw one back', again: 'Again', gift: (n: string) => (n ? `${n}, a present for you!` : 'A present for you!'), tap: ['Tap the box', 'Something is alive in there. Again!', 'Almost! One more!'], by: (n: string) => `Drawn by hand. ${n}`, left: 'Until New Year', d: 'd', copied: 'Link copied. Send it to a friend!', nohost: 'Sending will work once the card has its own address', share: (n: string) => (n ? `${n}, a present for you. Something is alive inside:` : 'A present for you. Something is alive inside:'),
    ideas: ['Happy New Year! I took three seconds to draw. You are loved for life.', 'Happy New Year! No money inside, I am a drawing.', 'May your year run straighter than my legs!', 'Happy New Year! Do not start the cake without me.', 'I wish you a year with no Mondays!'] },
};
type L = keyof typeof TX;
let lang: L = ((l) => (/^ky/i.test(l) ? 'ky' : /^(ru|kk|uk|be|uz|tg)/i.test(l) ? 'ru' : 'en'))(new URLSearchParams(location.search).get('lang') ?? navigator.language);
let t = TX[lang];
const $ = <T extends HTMLElement>(i: string) => document.getElementById(i) as T;
const cv = $<HTMLCanvasElement>('cv'), c = cv.getContext('2d')!;
type Mode = 'draw' | 'box' | 'show';
let mode: Mode = 'draw', W = 0, H = 0, strokes: P[][] = [], cur: P[] | null = null, beast: Beast | null = null, color = 0, preview = false;
let card = { to: '', from: '', text: '' }, taps = 0, shake = 0, T0 = 0, typed = 0, pad = { x: 0, y: 0, s: 0 }, ideaI = 0;
const now = () => performance.now() / 1000;
const sparks: { x: number; y: number; vx: number; vy: number; l: number; c: string }[] = [];
const flakes = Array.from({ length: 90 }, () => ({ x: Math.random(), y: Math.random(), r: 1 + Math.random() * 2.6, v: 0.02 + Math.random() * 0.05 }));

/* ---------- link ---------- */
const b64 = (s: string) => btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const un64 = (s: string) => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (q) => q.charCodeAt(0)));
const pack = () => `${encode(beast!)}.${b64([card.to, card.from, card.text].join('\n'))}.${lang}`;
function unpack(h: string) {
  try {
    const [b, w, l] = h.split('&')[0].split('.');
    const d = decode(b); if (!d || !w || w.length > 1400) return false;
    const [to = '', from = '', ...r] = un64(w).split('\n');
    beast = d; card = { to: to.slice(0, 24), from: from.slice(0, 24), text: r.join(' ').slice(0, 140) };
    if (l in TX) { lang = l as L; t = TX[lang]; }
    return true;
  } catch { return false; }
}
async function send() {
  const o = (window as unknown as { CARD_URL?: string }).CARD_URL, base = o ?? location.href.split('#')[0].split('?')[0];
  if (!base) return toast(t.nohost);
  const url = `${base}#${pack()}`, text = t.share(card.to);
  try { if (navigator.share && matchMedia('(pointer: coarse)').matches) return await navigator.share({ text, url }); } catch (e) { if ((e as Error).name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(`${text} ${url}`); toast(t.copied); } catch { prompt('', url); }
}
let tt = 0;
function toast(s: string) { $('toast').textContent = s; $('toast').classList.add('on'); clearTimeout(tt); tt = window.setTimeout(() => $('toast').classList.remove('on'), 2600); }

/* ---------- music box: "Jingle Bells" (1857) ---------- */
let ac: AudioContext | null = null, nextN = 0, ni = 0;
const N: [number, number][] = [[76, 1], [76, 1], [76, 2], [76, 1], [76, 1], [76, 2], [76, 1], [79, 1], [72, 1.5], [74, .5], [76, 4], [77, 1], [77, 1], [77, 1.5], [77, .5], [77, 1], [76, 1], [76, 1], [76, .5], [76, .5], [76, 1], [74, 1], [74, 1], [76, 1], [74, 2], [79, 2], [76, 1], [76, 1], [76, 2], [76, 1], [76, 1], [76, 2], [76, 1], [79, 1], [72, 1.5], [74, .5], [76, 4], [77, 1], [77, 1], [77, 1.5], [77, .5], [77, 1], [76, 1], [76, 1], [76, .5], [76, .5], [79, 1], [79, 1], [77, 1], [74, 1], [72, 4]];
const BEAT = 0.29;
function tone(m: number, at: number, d: number, v: number, type: OscillatorType = 'triangle') { if (!ac) return; const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = 440 * 2 ** ((m - 69) / 12); g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(v, at + 0.008); g.gain.exponentialRampToValueAtTime(0.0008, at + d); o.connect(g).connect(ac.destination); o.start(at); o.stop(at + d + 0.02); }
function unlock() { try { ac ??= new AudioContext(); void ac.resume(); } catch { /* no sound */ } }
function music() {
  if (!ac || mode !== 'show' || document.hidden) return;
  if (nextN < ac.currentTime) nextN = ac.currentTime + 0.05;
  while (nextN < ac.currentTime + 0.3) { const [m, d] = N[ni % N.length]; tone(m, nextN, 0.9, 0.15); tone(m + 12, nextN, 0.5, 0.045, 'sine'); tone(m - 24, nextN, 0.35, 0.09, 'sine'); nextN += d * BEAT; ni++; }
}
const thud = (k: number) => { if (ac) { tone(43 + k * 5, ac.currentTime, 0.25, 0.4, 'sine'); tone(80 + k * 4, ac.currentTime, 0.15, 0.1); } };

/* ---------- screens ---------- */
function ui() {
  for (const [i, k] of [['undo', 'undo'], ['dice', 'dice'], ['go', 'go'], ['lTo', 'to'], ['lFrom', 'from'], ['lText', 'text'], ['idea', 'idea'], ['see', 'see'], ['send', 'send'], ['edit', 'edit'], ['mine', 'mine'], ['again', 'again']] as const) $(i).textContent = t[k];
  document.querySelectorAll<HTMLElement>('#langs button').forEach((b) => b.classList.toggle('on', b.dataset.l === lang));
  document.documentElement.lang = lang;
  $('make').classList.toggle('hide', mode !== 'draw');
  $('after').classList.toggle('hide', !(mode === 'show' && preview)); $('reply').classList.toggle('hide', !(mode === 'show' && !preview));
  $('top').textContent = mode === 'draw' ? (!strokes.length ? t.s1 : strokes.length === 1 ? t.s2 : t.s3) : mode === 'box' ? t.gift(card.to) + ' ' + t.tap[Math.min(2, taps)] : '';
  $<HTMLButtonElement>('go').disabled = !strokes.length; $<HTMLButtonElement>('undo').disabled = !strokes.length;
}
function refresh() { beast = strokes.length ? makeBeast(strokes, color) : null; ui(); }
function toDraw() { mode = 'draw'; history.replaceState(null, '', location.pathname + location.search); strokes = []; card = { to: '', from: card.to, text: '' }; color = (color + 2) % 8; refresh(); }
function box() { mode = 'box'; taps = 0; shake = 0; ui(); }
function open() { mode = 'show'; T0 = now(); typed = 0; ni = 0; nextN = 0; boom(W / 2, H * 0.55, 90); if (ac) [72, 76, 79, 84].forEach((m, i) => tone(m, ac!.currentTime + i * 0.07, 0.6, 0.16)); $('reply').style.visibility = 'hidden'; $('after').style.visibility = 'hidden'; ui(); }
function boom(x: number, y: number, n: number) { const k = Math.floor(Math.random() * COLORS.length); for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = 60 + Math.random() * 330; sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, l: 0.7 + Math.random() * 0.8, c: COLORS[(k + (i % 3)) % COLORS.length] }); } }
function resize() { const D = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; c.setTransform(D, 0, 0, D, 0, 0); pad.s = Math.min(W - 24, H - 270, 560); pad.x = (W - pad.s) / 2; pad.y = 122; }

/* ---------- input ---------- */
let pid = -1;
const used = () => strokes.reduce((s, q) => s + polyLen(q), 0) + (cur ? polyLen(cur) : 0);
const at = (e: PointerEvent): P => ({ x: Math.max(0.03, Math.min(PAD - 0.03, ((e.clientX - pad.x) / pad.s) * PAD)), y: Math.max(0.03, Math.min(PAD - 0.03, ((e.clientY - pad.y) / pad.s) * PAD)) });
cv.addEventListener('pointerdown', (e) => {
  unlock();
  if (mode === 'draw') { if (pid !== -1 || used() >= INK || strokes.length > MAX_LIMBS || e.clientY < pad.y - 20 || e.clientY > pad.y + pad.s + 20) return; pid = e.pointerId; cur = [at(e)]; cv.setPointerCapture?.(pid); }
  else if (mode === 'box') { taps++; shake = 1; thud(taps); boom(e.clientX, e.clientY, 12); if (taps >= 3) open(); else ui(); }
  else { boom(e.clientX, e.clientY, 46); thud(3); }
});
cv.addEventListener('pointermove', (e) => { if (e.pointerId !== pid || !cur) return; const p = at(e); if (dist(p, cur[cur.length - 1]) > 0.035 && used() < INK) cur.push(p); });
const up = (e: PointerEvent) => { if (e.pointerId !== pid) return; pid = -1; if (cur && polyLen(cur) > (strokes.length ? 0.2 : 0.7)) { strokes.push(cur); if (ac) tone(72 + strokes.length * 2, ac.currentTime, 0.25, 0.12); } cur = null; refresh(); };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);

/* ---------- picture ---------- */
function night() {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#101d45'); g.addColorStop(1, '#3a5fa8'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const s = Math.min(W, H) / 10, gy = H * 0.76, w = now();
  c.lineJoin = c.lineCap = 'round';
  c.fillStyle = '#fff3c4'; c.beginPath(); c.arc(W * 0.16, H * 0.17, s * 0.75, 0, 7); c.fill(); c.fillStyle = '#1a2a5b'; c.beginPath(); c.arc(W * 0.16 + s * 0.35, H * 0.17 - s * 0.15, s * 0.62, 0, 7); c.fill();
  c.fillStyle = '#e6effc'; c.beginPath(); c.moveTo(0, H); c.lineTo(0, gy); for (let x = 0; x <= W + 20; x += 20) c.lineTo(x, gy + Math.sin(x / 90) * 9); c.lineTo(W, H); c.fill();
  for (const [tx, k] of [[W * 0.12, 1.25], [W * 0.9, 1.5]] as const) {
    c.save(); c.translate(tx, gy + 12); c.scale(s * k, s * k); c.strokeStyle = '#132038'; c.lineWidth = 0.08; c.fillStyle = '#6b4a2f'; c.fillRect(-0.15, -0.4, 0.3, 0.45);
    for (let i = 0; i < 3; i++) { const y = -0.35 - i * 0.75, r = 1.05 - i * 0.25; c.fillStyle = '#2b8f57'; trace(c, [{ x: -r, y }, { x: -r, y }, { x: 0, y: y - 1.15 }, { x: 0, y: y - 1.15 }, { x: r, y }, { x: r, y }], true); c.fill(); c.stroke(); }
    for (let i = 0; i < 9; i++) { c.fillStyle = COLORS[i % 8]; c.globalAlpha = Math.sin(w * 4 + i * 1.7) > -0.2 ? 1 : 0.35; const l = i / 9; c.beginPath(); c.arc(Math.sin(i * 2.4) * 0.72 * (1 - l * 0.8), -0.5 - l * 2, 0.095, 0, 7); c.fill(); }
    c.globalAlpha = 1; c.fillStyle = '#ffd23f'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = i * 0.6283 - 1.571, r = i % 2 ? 0.13 : 0.3; c.lineTo(Math.cos(a) * r, -3.02 + Math.sin(a) * r); } c.closePath(); c.fill(); c.stroke(); c.restore();
  }
}
function snow(dt: number) { c.fillStyle = 'rgba(255,255,255,.85)'; for (const f of flakes) { f.y += f.v * dt * 1.6; f.x += Math.sin(now() + f.r * 9) * 0.0006; if (f.y > 1) (f.y = -0.02), (f.x = Math.random()); c.beginPath(); c.arc(f.x * W, f.y * H, f.r, 0, 7); c.fill(); } }
function hat(b: Beast, k: number) {
  const f = face(b), top = b.body.reduce((m, q) => (Math.abs(q.x - f.x) < 0.55 ? Math.min(m, q.y) : m), f.y - f.r), y = Math.min(top, f.y - f.r * 0.95) + 0.05, r = Math.max(0.42, f.r * 1.95);
  c.save(); c.translate(f.x, y); c.rotate(-0.12 + k * 0.1); c.scale(r, r); c.strokeStyle = '#1d1e2c'; c.lineWidth = 0.1 / r; c.lineJoin = 'round';
  c.fillStyle = '#e63946'; c.beginPath(); c.moveTo(-0.95, 0); c.quadraticCurveTo(-0.6, -1.5, 0.1, -1.6); c.quadraticCurveTo(-1.1 - k * 0.3, -1.75, -1.35 - k * 0.35, -0.75); c.lineTo(-1.2 - k * 0.3, -0.75); c.quadraticCurveTo(-0.9, -1.35, -0.2, -1.3); c.quadraticCurveTo(0.8, -1.1, 0.95, 0); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = '#fff'; c.beginPath(); c.roundRect(-1.12, -0.18, 2.24, 0.42, 0.2); c.fill(); c.stroke(); c.beginPath(); c.arc(-1.3 - k * 0.33, -0.6, 0.27, 0, 7); c.fill(); c.stroke(); c.restore();
}
function wrap(s: string, w: number) { const r: string[] = []; let l = ''; for (let q of s.split(/\s+/)) { while (c.measureText(q).width > w) { let n = q.length - 1; while (n > 1 && c.measureText(q.slice(0, n)).width > w) n--; if (l) r.push(l), (l = ''); r.push(q.slice(0, n)); q = q.slice(n); } const n = l ? l + ' ' + q : q; if (c.measureText(n).width > w && l) { r.push(l); l = q; } else l = n; } if (l) r.push(l); return r; }
function countdown() { const d = new Date(), y = new Date(d.getFullYear() + (d.getMonth() === 0 && d.getDate() < 15 ? 0 : 1), 0, 1), s = Math.floor((+y - +d) / 1000); if (s <= 0) return String(y.getFullYear()) + '!'; const p = (n: number) => String(n).padStart(2, '0'); return `${t.left}: ${Math.floor(s / 86400)}${t.d} ${p(Math.floor(s / 3600) % 24)}:${p(Math.floor(s / 60) % 60)}:${p(s % 60)}`; }
function gift(dt: number) {
  shake = Math.max(0, shake - dt * 1.8); const s = Math.min(W * 0.3, H * 0.19), w = now(), j = Math.sin(w * 40) * (0.02 + shake * 0.12) * (Math.sin(w * 1.7) > 0.3 || shake ? 1 : 0);
  c.save(); c.translate(W / 2, H * 0.78); c.rotate(j); c.scale(s * (1 + shake * 0.12), s * (1 - shake * 0.1)); c.lineWidth = 0.05; c.strokeStyle = '#1d1e2c'; c.lineJoin = 'round';
  const L = taps * 0.1 + Math.abs(Math.sin(w * 6)) * 0.03;
  // eyes in the gap
  if (taps) { c.fillStyle = '#1d1e2c'; c.fillRect(-0.85, -1.5 - L, 1.7, 0.4 + L); for (const e of [-0.22, 0.22]) { c.fillStyle = '#fff'; c.beginPath(); c.arc(e, -1.42 - L / 2, 0.13, 0, 7); c.fill(); c.fillStyle = '#1d1e2c'; c.beginPath(); c.arc(e + Math.sin(w * 3) * 0.05, -1.42 - L / 2, 0.06, 0, 7); c.fill(); } }
  c.fillStyle = '#ff6b57'; c.beginPath(); c.rect(-0.95, -1.35, 1.9, 1.35); c.fill(); c.stroke(); c.fillStyle = '#ffd23f'; c.beginPath(); c.rect(-0.17, -1.35, 0.34, 1.35); c.fill(); c.stroke();
  c.translate(0, -1.35 - L); c.rotate(-taps * 0.07 + j); c.fillStyle = '#ff8373'; c.beginPath(); c.rect(-1.07, -0.34, 2.14, 0.36); c.fill(); c.stroke(); c.fillStyle = '#ffd23f'; c.beginPath(); c.rect(-0.17, -0.34, 0.34, 0.36); c.fill(); c.stroke();
  for (const e of [-1, 1]) { c.beginPath(); c.ellipse(e * 0.32, -0.55, 0.34, 0.2, e * -0.45, 0, 7); c.fill(); c.stroke(); } c.beginPath(); c.arc(0, -0.45, 0.13, 0, 7); c.fill(); c.stroke(); c.restore();
}
function show(dt: number) {
  const b = beast!, a = now() - T0, beat = (a / (BEAT * 2)) * Math.PI, all = bbox([...b.body, ...b.limbs.flatMap((l) => l.pts)]), s = Math.min((W * 0.66) / all.w, (H * 0.27) / all.h, 150);
  const k = Math.min(1, a * 1.8), jump = (1 - k) * 0 + Math.sin(k * Math.PI) * H * 0.22, hop = Math.abs(Math.sin(beat)) * 26, sq = 1 + Math.sin(beat * 2) * 0.05, y = H * 0.75 - all.y1 * s;
  c.fillStyle = 'rgba(20,38,79,.28)'; c.beginPath(); c.ellipse(W / 2, H * 0.765, all.w * s * 0.45, 12, 0, 0, 7); c.fill();
  c.save(); c.translate(W / 2, y - jump - (k === 1 ? hop : 0)); c.rotate(Math.sin(beat) * 0.13 + (1 - k) * 6.283); c.scale((s * Math.max(0.05, k)) * sq * (Math.floor(a / (BEAT * 16)) % 2 ? -1 : 1), (s * Math.max(0.05, k)) / sq); c.translate(-all.cx, 0);
  drawIdle(c, b, '#1d1e2c', { air: 0, look: 1, happy: true }, 2); hat(b, Math.sin(beat)); c.restore();
  if (Math.random() < dt * 0.7) boom(W * (0.15 + Math.random() * 0.7), H * (0.12 + Math.random() * 0.2), 34);
}
/** words go over the snow and the sparks */
function speech(dt: number) {
  const a = now() - T0;
  // speech
  if (a > 0.9) {
    typed = Math.min(card.text.length, typed + dt * 24); const fs = Math.max(19, Math.min(27, W / 16)); c.font = `${fs}px P`; c.textAlign = 'center';
    const full = wrap(card.text, Math.min(W - 70, 470)), shown = wrap(card.text.slice(0, Math.ceil(typed)), Math.min(W - 70, 470)), w = Math.max(90, ...full.map((l) => c.measureText(l).width)) + 34, h = full.length * fs * 1.22 + 26, yy = Math.max(W > H ? 122 : 108, H * 0.3 - h / 2);
    c.fillStyle = '#fff'; c.strokeStyle = '#1d1e2c'; c.lineWidth = 3.5; c.beginPath(); c.roundRect(W / 2 - w / 2, yy, w, h, 22); c.fill(); c.stroke(); c.beginPath(); c.moveTo(W / 2 - 4, yy + h - 2); c.lineTo(W / 2 + 14, yy + h + 24); c.lineTo(W / 2 + 26, yy + h - 2); c.fill(); c.beginPath(); c.moveTo(W / 2 - 4, yy + h); c.lineTo(W / 2 + 14, yy + h + 24); c.lineTo(W / 2 + 26, yy + h); c.stroke();
    c.fillStyle = '#1d1e2c'; shown.forEach((l, i) => c.fillText(l, W / 2, yy + 13 + fs * (0.92 + i * 1.22)));
    if (typed >= card.text.length && a > 2.2) { $('reply').style.visibility = $('after').style.visibility = 'visible'; }
  }
  c.textAlign = 'center'; c.fillStyle = '#ffe9a3'; c.font = '20px P'; c.fillText(countdown(), W / 2, 82);
  if (card.from) { c.fillStyle = W > H ? '#cfe0ff' : '#24407c'; c.font = '19px P'; c.fillText(t.by(card.from), W / 2, W > H ? 109 : H * 0.8 + 8, W - 30); }
}
function drawing() {
  c.fillStyle = '#fffdf7'; c.strokeStyle = '#1d1e2c'; c.lineWidth = 4; c.beginPath(); c.roundRect(pad.x, pad.y, pad.s, pad.s, 20); c.fill(); c.stroke();
  c.save(); c.translate(pad.x, pad.y); c.scale(pad.s / PAD, pad.s / PAD); c.lineCap = c.lineJoin = 'round';
  if (!strokes.length && !cur) { let q = (now() * 2.6) % 17; c.globalAlpha = 0.25; c.strokeStyle = '#1d1e2c'; c.lineWidth = 0.11; for (const g of PRESETS[2].s) { c.beginPath(); c.moveTo(g[0].x, g[0].y); for (let i = 1; i < g.length && q > 0; i++) { const d = dist(g[i], g[i - 1]), k = Math.min(1, q / d); c.lineTo(g[i - 1].x + (g[i].x - g[i - 1].x) * k, g[i - 1].y + (g[i].y - g[i - 1].y) * k); q -= d; } c.stroke(); q -= 1; if (q <= 0) break; } c.globalAlpha = 1; }
  if (beast) { const b = bbox(simplify(strokes[0], 22)); c.save(); c.translate(b.cx, b.cy); drawIdle(c, beast, '#1d1e2c', { air: 0, look: 1 }, 0.3); c.restore(); }
  if (cur) { c.beginPath(); cur.forEach((p, i) => (i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y))); c.strokeStyle = COLORS[color]; c.lineWidth = 0.17; c.stroke(); }
  c.restore();
}
let last = 0;
function step(dt: number) {
  night(); if (mode === 'draw') drawing(); else if (mode === 'box') gift(dt); else show(dt);
  snow(dt); music();
  for (let i = sparks.length; i--; ) { const q = sparks[i]; q.l -= dt; if (q.l < 0) { sparks.splice(i, 1); continue; } q.x += q.vx * dt; q.y += q.vy * dt; q.vy += 190 * dt; q.vx *= 1 - dt * 1.2; c.globalAlpha = Math.min(1, q.l * 2); c.fillStyle = q.c; c.beginPath(); c.arc(q.x, q.y, 3.6, 0, 7); c.fill(); } c.globalAlpha = 1;
  if (mode === 'show') speech(dt);
}
function loop(n: number) { requestAnimationFrame(loop); step(Math.min(0.05, (n - last) / 1000)); last = n; }

addEventListener('resize', resize); resize();
document.querySelectorAll<HTMLElement>('#langs button').forEach((b) => (b.onclick = () => { lang = b.dataset.l as L; t = TX[lang]; ui(); }));
$('undo').onclick = () => { strokes.pop(); refresh(); };
$('dice').onclick = () => { unlock(); strokes = PRESETS[Math.floor(Math.random() * PRESETS.length)].s.map((s) => s.map((p) => ({ x: p.x + (Math.random() - 0.5) * 0.12, y: p.y + (Math.random() - 0.5) * 0.12 }))); refresh(); };
const idea = () => { $<HTMLTextAreaElement>('text').value = t.ideas[ideaI++ % t.ideas.length]; };
$('go').onclick = () => { unlock(); $<HTMLInputElement>('to').value = card.to; $<HTMLInputElement>('from').value = card.from; if (card.text) $<HTMLTextAreaElement>('text').value = card.text; else idea(); $('write').classList.remove('hide'); };
$('idea').onclick = idea;
$('see').onclick = () => { unlock(); const v = (i: string) => $<HTMLInputElement>(i).value.replace(/\s+/g, ' ').trim(); card = { to: v('to'), from: v('from'), text: v('text') || t.ideas[0] }; $('write').classList.add('hide'); preview = true; box(); };
$('send').onclick = () => void send();
$('edit').onclick = () => { mode = 'draw'; ui(); $('go').click(); };
$('mine').onclick = () => { preview = false; toDraw(); };
$('again').onclick = box;
const hash = () => { try { return decodeURIComponent(location.hash.slice(1)); } catch { return ''; } };
const load = () => { if (location.hash.length > 5 && unpack(hash())) { preview = false; box(); return true; } return false; };
addEventListener('hashchange', load);
if (!load()) refresh();
void document.fonts.load('20px P', 'Аңa');
requestAnimationFrame((n) => { last = n; loop(n); });
(window as unknown as { __c: unknown }).__c = { step, pack, get mode() { return mode; }, pad: () => pad };
