import { interstitialAtPause, rewardedSupported, showRewarded } from './ads';
import { initAudio, play, refreshAudio, setHiddenAudio, setPausedAudio, setPlatformAudio } from './audio';
import { bbox, decode, dist, encode, INK, makeBeast, MAX_LIMBS, PAD, polyLen, simplify, stats, type Beast, type P } from './core/beast';
import { canSignIn, save, signIn } from './core/save';
import { COLORS, drawIdle, drawRacer, eyeIcon, EYES, Scene, THEMES, trace } from './game/draw';
import { PRESETS, preset } from './game/presets';
import { Race, type Racer } from './game/race';
import { groundAt, makeTrack } from './game/track';
import { lang, t } from './i18n';
import { bridge, onPlatform, platformMessage } from './platform/bridge';
import { PerfSampler, sendEvent } from './platform/telemetry';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const cv = $<HTMLCanvasElement>('cv'), c = cv.getContext('2d')!;
type Mode = 'draw' | 'born' | 'race' | 'end';
let mode: Mode = 'draw', W = 0, H = 0, D = 1;
let strokes: P[][] = [], cur: P[] | null = null, beast: Beast | null = null, bornT = 0;
let race: Race | null = null, scene: Scene, me: Racer | null = null, countT = 0, slow = false, legStroke: P[] | null = null, lastLeg: P[] = [];
let cam = { x: 0, y: 0, s: 40 }, paused = false, hostPaused = false, endT = 0, idle = 0;
let duel: { b: Beast; level: number } | null = null;
let earned = 0, warned = '', msgT = 0;
const parts: { x: number; y: number; vx: number; vy: number; l: number; c: string; r: number; rot: number }[] = [];
const talk: { r: Racer; s: string; l: number }[] = [];
const perf = new PerfSampler();
/** public addresses of the game on portals that pass ?payload= to it; filled in after the release */
const PORTAL_URL: Record<string, string> = { playgama: '', crazy_games: '' };

/* ---------- layout ---------- */
let pad = { x: 0, y: 0, s: 0 }, rp = { x: 0, y: 0, w: 0, h: 0 };
function resize() {
  D = Math.min(2, window.devicePixelRatio || 1);
  W = innerWidth; H = innerHeight;
  cv.width = W * D; cv.height = H * D;
  const wide = W > H * 1.05, st = $('stats').style, ac = $('acts').style, sd = $('side').style, tp = $('top').style;
  if (wide) {
    const head = H < 520 ? 56 : 92;
    pad.s = Math.min(H - head - 14, W * 0.48); pad.x = W / 2 - pad.s / 2 - Math.min(90, W * 0.06); pad.y = head;
    tp.top = '8px'; tp.left = '0'; tp.right = '190px';
    const rx = pad.x + pad.s + 18, rw = Math.min(330, W - rx - 14);
    Object.assign(st, { left: rx + 'px', top: pad.y + (H < 520 ? 4 : 30) + 'px', width: rw + 'px' });
    Object.assign(ac, { left: rx + 'px', width: rw + 'px', bottom: '16px', top: '' });
    Object.assign(sd, { left: Math.max(8, pad.x - 104) + 'px', width: '92px', top: pad.y + 'px', right: '' });
    rp = { w: Math.min(W * 0.3, 330), h: Math.min(H * 0.4, 250), x: 0, y: 0 }; rp.x = W - rp.w - 12; rp.y = H - rp.h - 12;
  } else {
    const top = 58, bottom = 236;
    pad.s = Math.min(W - 24, H - top - 74 - bottom); pad.x = (W - pad.s) / 2; pad.y = top + 74;
    tp.top = top - 4 + 'px'; tp.left = tp.right = '0';
    Object.assign(sd, { left: '6px', right: '6px', width: 'auto', top: pad.y + pad.s + 10 + 'px' });
    Object.assign(st, { left: '0', width: '100%', top: pad.y + pad.s + 104 + 'px' });
    Object.assign(ac, { left: '10px', width: W - 20 + 'px', bottom: 'max(10px, env(safe-area-inset-bottom))', top: '' });
    rp = { x: 12, w: W - 24, h: Math.min(H * 0.31, 290), y: 0 }; rp.y = H - rp.h - 12;
  }
  const bar = $('bar').style; bar.left = '26px'; bar.top = '26px'; bar.width = Math.min(W - 230, 560) + 'px';
  Object.assign($('msg').style, { top: '66px' });
  Object.assign($('padTip').style, { left: rp.x + 'px', width: rp.w + 'px', top: rp.y + 8 + 'px' });
}

/* ---------- drawing screen ---------- */
const inkUsed = () => strokes.reduce((s, q) => s + polyLen(q), 0) + (cur ? polyLen(cur) : 0);
function showDraw() {
  mode = 'draw'; race = null; me = null;
  const lv = duel?.level ?? save.data.level;
  scene = new Scene(makeTrack(lv));
  document.body.style.color = '';
  for (const k of ['race', 'end', 'album', 'pauseS']) $(k).classList.add('hide');
  $('draw').classList.remove('hide'); $('pauseB').classList.add('hide');
  $('lvl').textContent = duel ? `${duel.b.name} ${t.from}` : `${t.track} ${lv}`;
  $('logo').textContent = t.title1; $('go').textContent = t.go; $('undo').textContent = t.undo; $('dice').textContent = t.dice; $('zoo').textContent = t.zoo;
  $('draw').style.color = scene.th.ink;
  swatches(); refresh();
}
function refresh() {
  beast = strokes.length ? makeBeast(strokes, save.data.color) : null;
  const out = inkUsed() >= INK;
  $('tip').textContent = out ? t.ink : !strokes.length ? (duel ? t.beat + '. ' : '') + t.s1 : strokes.length === 1 ? t.s2 : t.s3;
  $<HTMLButtonElement>('go').disabled = !beast; $<HTMLButtonElement>('undo').disabled = !beast;
  const s = beast && stats(beast);
  $('stats').innerHTML = s ? ([[t.speed, s.speed], [t.climb, s.climb], [t.fly, s.fly]] as const).map(([n, v]) => `<div>${n}<i><u style="width:${v * 10}%"></u></i></div>`).join('') : '';
}
const price = (i: number) => 60 + i * 30;
function swatches() {
  const d = save.data, a = $('colors'), e = $('eyes');
  a.innerHTML = ''; e.innerHTML = '';
  const tap = (own: boolean, cost: number, set: () => void, add: () => void) => async () => {
    play('tap');
    if (!own) {
      if (d.coins >= cost) { save.update((s) => { s.coins -= cost; }); add(); play('tierup'); }
      else if (rewardedSupported()) { if (!(await showRewarded('unlock'))) return toast(t.adEarly); add(); play('tierup'); }
      else return toast(t.noCoins);
    }
    set(); swatches(); refresh(); coins();
  };
  // the first locked items are shown, the rest stay out of the way
  const nextC = COLORS.map((_, i) => i).filter((i) => d.colors.includes(i)).concat(COLORS.map((_, i) => i).filter((i) => !d.colors.includes(i)).slice(0, 2));
  for (const i of nextC) { const own = d.colors.includes(i), b = document.createElement('button'); b.style.setProperty('--c', COLORS[i]); b.ariaLabel = 'color ' + i; b.className = (i === d.color ? 'on ' : '') + (own ? '' : 'lock'); if (!own) b.innerHTML = `<b>${price(i - 4)}</b>`; b.onclick = tap(own, price(i - 4), () => save.update((s) => { s.color = i; }), () => save.update((s) => { s.colors.push(i); })); a.append(b); }
  const eyes = Array.from({ length: EYES }, (_, i) => i).filter((i) => d.eyes.includes(i) || i <= Math.max(...d.eyes) + 2);
  for (const i of eyes) {
    const own = d.eyes.includes(i), b = document.createElement('button'); b.ariaLabel = 'eyes ' + i; b.className = (i === d.eye ? 'on ' : '') + (own ? '' : 'lock');
    const k = document.createElement('canvas'); k.width = k.height = 64; const q = k.getContext('2d')!; q.translate(32, 32); q.scale(29, 29);
    eyeIcon(q, i);
    b.append(k); if (!own) b.insertAdjacentHTML('beforeend', `<b>${price(i * 2)}</b>`);
    b.onclick = tap(own, price(i * 2), () => save.update((s) => { s.eye = i; }), () => save.update((s) => { s.eyes.push(i); })); e.append(b);
  }
}
const toPad = (x: number, y: number): P => ({ x: ((x - pad.x) / pad.s) * PAD, y: ((y - pad.y) / pad.s) * PAD });

/* ---------- input ---------- */
let pid = -1;
cv.addEventListener('pointerdown', (e) => {
  if (pid !== -1 || paused) return;
  idle = 0;
  if (mode === 'draw') {
    const p = toPad(e.clientX, e.clientY), m = 0.25;
    if (p.x < -m || p.y < -m || p.x > PAD + m || p.y > PAD + m || inkUsed() >= INK || strokes.length > MAX_LIMBS) return;
    pid = e.pointerId; cur = [p]; cv.setPointerCapture?.(pid);
  } else if (mode === 'race' && me && !me.time && e.clientX > rp.x && e.clientX < rp.x + rp.w && e.clientY > rp.y && e.clientY < rp.y + rp.h) {
    pid = e.pointerId; legStroke = [{ x: e.clientX, y: e.clientY }]; slow = true; cv.setPointerCapture?.(pid);
  }
});
cv.addEventListener('pointermove', (e) => {
  if (e.pointerId !== pid) return;
  if (cur) {
    const p = toPad(e.clientX, e.clientY); p.x = Math.max(0.03, Math.min(PAD - 0.03, p.x)); p.y = Math.max(0.03, Math.min(PAD - 0.03, p.y));
    if (dist(p, cur[cur.length - 1]) > 0.035 && inkUsed() < INK) cur.push(p);
  } else if (legStroke) {
    const p = { x: Math.max(rp.x + 4, Math.min(rp.x + rp.w - 4, e.clientX)), y: Math.max(rp.y + 4, Math.min(rp.y + rp.h - 4, e.clientY)) };
    if (dist(p, legStroke[legStroke.length - 1]) > 3) legStroke.push(p);
  }
});
const up = (e: PointerEvent) => {
  if (e.pointerId !== pid) return;
  pid = -1;
  if (cur) {
    const l = polyLen(cur);
    if (l > (strokes.length ? 0.2 : 0.7)) { strokes.push(cur); play('good', 0.5, 0.9 + strokes.length * 0.07); if (strokes.length === 1) sendEvent('first_line'); }
    cur = null; refresh();
  } else if (legStroke && me && race) {
    slow = false;
    const k = legScale(), s = simplify(legStroke.map((p) => ({ x: p.x / k, y: p.y / k })), 9), m = Math.max(...s.map((p) => dist(p, s[0])));
    if (m > 0.16) {
      const f = Math.min(1, 2.3 / m), leg = s.map((p) => ({ x: (p.x - s[0].x) * f, y: (p.y - s[0].y) * f }));
      race.redraw(me, leg); lastLeg = leg; play('whoosh', 0.6); puff(me.body.getPosition().x, me.body.getPosition().y + 0.6, 8); warned = '';
      if (me.redraws === 1) sendEvent('first_redraw');
    }
    legStroke = null;
  }
};
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
const legScale = () => Math.min(rp.h / 2.5, rp.w / 3.2);

/* ---------- race ---------- */
/** a rival never wears the player's colour */
const rival = (i: number, mine: number) => { const b = preset(i, lang); return b.color === mine ? { ...b, color: (mine + 5) % 9 } : b; };
function startRace(b: Beast) {
  beast = b;
  const lv = duel?.level ?? save.data.level;
  race = new Race(makeTrack(lv)); scene = new Scene(race.track);
  me = race.add(b, { you: true, lane: 0 });
  if (duel) race.add(duel.b, { ai: 0.9, lane: 1 });
  const n = duel ? 1 : 3, base = 0.8 + Math.min(0.3, lv * 0.016);
  for (let i = 0; i < n; i++) race.add(rival(lv * 3 + i * 3 + (duel ? 1 : 0), b.color), { ai: 0.3 + Math.min(0.9, lv * 0.06), speed: base - i * 0.07 + ((lv * 7 + i * 3) % 5) * 0.015, lane: i + (duel ? 2 : 1) });
  lastLeg = me.own[0]; countT = 0; slow = false; legStroke = null; talk.length = parts.length = 0; warned = ''; endT = 0;
  mode = 'race';
  $('draw').classList.add('hide'); $('end').classList.add('hide'); $('race').classList.remove('hide'); $('pauseB').classList.remove('hide');
  $('bar').innerHTML = race.racers.map((r) => `<span class="${r.you ? 'you' : ''}" style="background:${COLORS[r.beast.color % COLORS.length]}"></span>`).join('');
  $('padTip').textContent = t.pad; $('padTip').style.color = scene.th.ink;
  cam = { x: 1.5, y: -2, s: cam.s };
  save.update((d) => { d.beast = encode(b); d.name = b.name; d.races++; d.zoo = [{ c: d.beast, n: b.name }, ...d.zoo.filter((z) => z.c !== d.beast)].slice(0, 12); });
  platformMessage('level_started'); sendEvent('race_start', { level: lv, duel: !!duel, limbs: b.limbs.length });
}
function born() {
  if (!beast) return;
  bornT = 0; mode = 'born'; $('draw').classList.add('hide'); play('win', 0.8, 1.2);
}
const say = (r: Racer, a: readonly string[]) => { if (talk.length < 2 && !talk.some((q) => q.r === r)) talk.push({ r, s: a[Math.floor(Math.random() * a.length)], l: 1.5 }); };
function puff(x: number, y: number, n: number, col = '#c9b88f') { for (let i = 0; i < n; i++) parts.push({ x, y, vx: (Math.random() - 0.5) * 4, vy: -Math.random() * 3, l: 0.5 + Math.random() * 0.3, c: col, r: 0.12 + Math.random() * 0.12, rot: 0 }); }
function confetti(x: number, y: number) { for (let i = 0; i < 70; i++) parts.push({ x, y, vx: (Math.random() - 0.4) * 12, vy: -4 - Math.random() * 9, l: 1.6 + Math.random(), c: COLORS[i % COLORS.length], r: 0.14, rot: 1 }); }
function hint(k: string, s: string) { if (warned === k) return; warned = k; $('msg').innerHTML = `<span>${s}</span>`; $('msg').classList.add('on'); msgT = 2.6; }

function tick(dt: number) {
  if (!race || !me) return;
  if (!race.started) {
    const a = Math.floor(countT / 0.62); countT += dt;
    const b = Math.floor(countT / 0.62);
    $('count').textContent = t.go3[Math.min(3, b)];
    if (a !== b && b < 4) play('tap', 1, b === 3 ? 1.6 : 1);
    if (b >= 3 && !race.started) { race.started = true; play('tierup'); setTimeout(() => ($('count').textContent = ''), 500); }
  }
  race.update(dt * (slow ? 0.22 : 1));
  const p = me.body.getPosition();
  for (const e of race.events) {
    const q = e.r.body.getPosition(), near = Math.abs(q.x - p.x) < 9;
    if (e.kind === 'respawn') { if (e.r.you) play('bad', 0.7); if (near) say(e.r, t.yell); }
    if (e.kind === 'spring' && near) { play('whoosh', e.r.you ? 0.8 : 0.3); say(e.r, t.yell); }
    if (e.kind === 'land' && near) { puff(q.x, q.y + 0.9, 6); if (e.r.you) play('hit', 0.35, 1.2); }
    if (e.kind === 'finish') { if (e.r.you) { confetti(q.x, q.y); play('win'); endT = 1.7; } }
  }
  race.events.length = 0;
  if (race.started && Math.random() < dt * 0.22) say(race.racers[Math.floor(Math.random() * race.racers.length)], t.push);
  // hints speak only about what is right ahead
  if (!me.time && race.started) {
    const long = Math.max(...me.legs.map((l) => l.r));
    const z = race.track.zones.find((k) => k.x0 - 5 < p.x && k.x1 - 0.5 > p.x);
    if (me.stuck > 1.5) hint('stuck' + Math.floor(p.x), t.stuck);
    else if (z?.kind === 'tunnel' && long > 0.95) hint('t' + z.x0, t.tunnel);
    else if (z?.kind === 'climb' && long < 0.8) hint('w' + z.x0, t.wall);
    else if (z?.kind === 'gap' && save.data.level < 9) hint('g' + z.x0, t.gap);
  }
  if ((msgT -= dt) < 0) $('msg').classList.remove('on');
  [...$('bar').children].forEach((el, i) => ((el as HTMLElement).style.left = Math.max(0, Math.min(100, (race!.racers[i].body.getPosition().x / race!.track.length) * 100)) + '%'));
  for (const q of talk) q.l -= dt;
  for (let i = talk.length; i--; ) if (talk[i].l < 0) talk.splice(i, 1);
  if (endT > 0 && (endT -= dt) <= 0) finish();
}
function finish() {
  if (!race || !me) return;
  mode = 'end';
  const friend = duel && race.racers[1], beat = friend ? !friend.time || friend.time > me.time : me.place <= 2, lv = race.track.level;
  earned = [0, 50, 35, 20, 10][me.place] + Math.min(30, lv * 2);
  save.update((d) => { d.coins += earned; if (beat && !duel) d.level = Math.max(d.level, lv + 1); if (me!.place === 1) d.wins++; });
  platformMessage(beat ? 'level_completed' : 'level_failed'); sendEvent('race_end', { level: lv, place: me.place, time: Math.round(me.time * 10) / 10, redraws: me.redraws, duel: !!duel });
  $('place').textContent = duel ? (beat ? t.duelWin : t.duelLose) : t.p[me.place];
  $('place').style.color = beat ? '#1f9d57' : '#d2452f';
  $('who').textContent = me.beast.name;
  $('info').textContent = `${t.time}: ${me.time.toFixed(1)} ${t.sec} · +${earned} ${t.coins}` + (duel ? '' : `. ${beat ? t.won : t.lost}`);
  $('next').textContent = beat ? t.next : t.again; $('share').textContent = t.share; $('x2').textContent = t.x2; $('other').textContent = t.other; $('cardBtn').textContent = t.card;
  $('x2').classList.toggle('hide', !rewardedSupported());
  $<HTMLButtonElement>('x2').disabled = false;
  $('share').classList.toggle('hide', !shareBase());
  $('end').classList.remove('hide'); $('race').classList.add('hide'); $('pauseB').classList.add('hide');
  beatIt = beat; coins(); play(beat ? 'tierup' : 'fail', 0.7);
}
let beatIt = false;
const coins = () => ($('coins').textContent = String(save.data.coins));

/* ---------- sharing: the drawing itself travels in the link ---------- */
function shareBase(): string {
  const id = bridge()?.platform.id;
  if (id && id !== 'mock') return PORTAL_URL[id] ? PORTAL_URL[id] + '?payload=' : '';
  const h = (window as unknown as { SCRAWLY_URL?: string }).SCRAWLY_URL ?? (location.protocol.startsWith('http') ? location.href.split('#')[0] : '');
  return h ? h + '#' : '';
}
function readDuel() {
  const b = bridge() as unknown as { platform?: { payload?: string | null } } | undefined;
  const w = (window as unknown as { Telegram?: { WebApp?: { initDataUnsafe?: { start_param?: string } } } }).Telegram?.WebApp?.initDataUnsafe?.start_param;
  const raw = b?.platform?.payload || w || decodeURIComponent(location.hash.slice(1)).split('&')[0];
  const m = /^([A-Za-z0-9_-]{8,480})$/.exec(raw ?? '');
  if (!m) return;
  // last two characters: the track number in base 36
  const level = parseInt(m[1].slice(-2), 36), d = decode(m[1].slice(0, -2));
  if (d && level >= 1 && level < 1296) duel = { b: d, level };
}
async function share() {
  if (!me || !race) return;
  const url = shareBase() + encode(me.beast) + race.track.level.toString(36).padStart(2, '0'), text = t.shareText(me.beast.name, me.time.toFixed(1));
  sendEvent('share_tap', { level: race.track.level });
  try {
    if (navigator.share && matchMedia('(pointer: coarse)').matches) { await navigator.share({ text, url }); return; }
  } catch (e) { if ((e as Error).name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(`${text} ${url}`); toast(t.copied); } catch { prompt(t.share, url); }
}
export function postcard(b: Beast, line: string): HTMLCanvasElement {
  const k = document.createElement('canvas'); k.width = k.height = 1080;
  const q = k.getContext('2d')!, th = THEMES[0];
  q.fillStyle = th.bg; q.fillRect(0, 0, 1080, 1080); q.strokeStyle = th.grid; q.lineWidth = 2; q.beginPath();
  for (let i = 0; i < 1080; i += 54) { q.moveTo(i, 0); q.lineTo(i, 1080); q.moveTo(0, i); q.lineTo(1080, i); } q.stroke();
  const all = bbox([...b.body, ...b.limbs.flatMap((l) => l.pts)]), s = Math.min(820 / all.w, 560 / all.h);
  q.save(); q.translate(540 - all.cx * s, 520 - all.cy * s); q.scale(s, s); drawIdle(q, b, th.ink, { air: 0, look: 1, happy: true, eye: save.data.eye }); q.restore();
  q.fillStyle = th.ink; q.textAlign = 'center'; q.font = '84px N'; q.fillText(b.name, 540, 130, 1000); q.font = '50px N'; q.fillText(line, 540, 930, 1000); q.fillStyle = '#e4572e'; q.font = '62px N'; q.fillText(t.title1, 540, 1015);
  return k;
}
function saveCard() {
  if (!me) return;
  const a = document.createElement('a'); a.download = 'scrawly.png'; a.href = postcard(me.beast, `${t.track} ${race!.track.level}: ${me.time.toFixed(1)} ${t.sec}`).toDataURL('image/png'); a.click();
}
function toast(s: string) { const e = $('toast'); e.textContent = s; e.classList.add('on'); clearTimeout(tt); tt = window.setTimeout(() => e.classList.remove('on'), 2200); }
let tt = 0;

function album() {
  $('albumT').textContent = t.zoo; const g = $('grid'); g.innerHTML = save.data.zoo.length ? '' : `<span style="grid-column:1/-1;font-size:19px">${t.empty}</span>`;
  for (const z of save.data.zoo) {
    const b = decode(z.c, z.n); if (!b) continue;
    const e = document.createElement('button'), k = document.createElement('canvas'); k.width = 220; k.height = 180; paint(k, b, 0); e.append(k, b.name);
    e.onclick = () => { $('album').classList.add('hide'); play('tap'); beast = b; born(); }; g.append(e);
  }
  $('album').classList.remove('hide');
}
function paint(k: HTMLCanvasElement, b: Beast, wig: number, happy = true, sad = false) {
  const q = k.getContext('2d')!, a = bbox([...b.body, ...b.limbs.flatMap((l) => l.pts)]), s = Math.min((k.width * 0.86) / a.w, (k.height * 0.8) / a.h, k.height / 2.2);
  q.clearRect(0, 0, k.width, k.height); q.save(); q.translate(k.width / 2 - a.cx * s, k.height / 2 - a.cy * s); q.scale(s, s); drawIdle(q, b, '#26283b', { air: 0, look: 1, happy, sad, eye: save.data.eye }, wig); q.restore();
}

/* ---------- frame ---------- */
function page(x: number, y: number, w: number, h: number, th: (typeof THEMES)[number]) {
  c.fillStyle = 'rgba(20,20,40,.16)'; c.fillRect(x + 6, y + 8, w, h);
  c.fillStyle = th === THEMES[0] ? '#fff' : th.bg; c.fillRect(x, y, w, h);
  c.strokeStyle = th.grid; c.lineWidth = 1; c.beginPath(); for (let i = 20; i < w; i += 20) { c.moveTo(x + i, y); c.lineTo(x + i, y + h); } for (let i = 20; i < h; i += 20) { c.moveTo(x, y + i); c.lineTo(x + w, y + i); } c.stroke();
  c.save(); c.translate(x, y); c.scale(40, 40); const a = w / 40, b = h / 40; c.lineJoin = 'round'; trace(c, [{ x: 0, y: 0 }, { x: 0, y: 0 }, { x: a, y: 0 }, { x: a, y: 0 }, { x: a, y: b }, { x: a, y: b }, { x: 0, y: b }, { x: 0, y: b }], true); c.strokeStyle = th.ink; c.lineWidth = 0.09; c.stroke(); c.restore();
}
const GHOST = PRESETS[2].s;
function frameDraw(dt: number) {
  scene.back(c, W, H, performance.now() / 4000, 0, 44);
  const th = scene.th;
  page(pad.x, pad.y, pad.s, pad.s, th);
  c.save(); c.translate(pad.x, pad.y); c.scale(pad.s / PAD, pad.s / PAD); c.lineCap = c.lineJoin = 'round';
  idle += dt;
  if (!strokes.length && !cur) {
    // a finger shows what to do: body first, then legs
    const total = GHOST.reduce((s, g) => s + polyLen(g) + 1.2, 0); let L = ((performance.now() / 1000) * 2.6) % (total + 3), tip: P | null = null;
    c.globalAlpha = 0.3; c.strokeStyle = th.ink; c.lineWidth = 0.11;
    for (const g of GHOST) { c.beginPath(); c.moveTo(g[0].x, g[0].y); for (let i = 1; i < g.length && L > 0; i++) { const d = dist(g[i], g[i - 1]), k = Math.min(1, L / d); const q = { x: g[i - 1].x + (g[i].x - g[i - 1].x) * k, y: g[i - 1].y + (g[i].y - g[i - 1].y) * k }; c.lineTo(q.x, q.y); L -= d; tip = q; } c.stroke(); L -= 1.2; if (L <= 0) break; }
    c.globalAlpha = 1;
    if (tip) { c.save(); c.translate(tip.x, tip.y); c.rotate(-0.62); c.strokeStyle = '#26283b'; c.lineWidth = 0.06; c.fillStyle = '#ffe3b8'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-0.17, 0.4); c.lineTo(0.17, 0.4); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#ffb703'; c.beginPath(); c.rect(-0.17, 0.4, 0.34, 1.15); c.fill(); c.stroke(); c.fillStyle = '#ff7ac6'; c.beginPath(); c.roundRect(-0.17, 1.55, 0.34, 0.26, 0.08); c.fill(); c.stroke(); c.fillStyle = '#26283b'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-0.065, 0.15); c.lineTo(0.065, 0.15); c.fill(); c.restore(); }
  }
  if (beast && strokes.length) {
    const b = bbox(simplify(strokes[0], 22));
    c.save(); c.translate(b.cx, b.cy); drawIdle(c, beast, th.ink, { air: 0, look: cur ? Math.sign(cur[cur.length - 1].x - b.cx) || 1 : 1, eye: save.data.eye }, 0.25); c.restore();
  }
  if (cur) { c.beginPath(); cur.forEach((p, i) => (i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y))); if (cur.length === 1) c.lineTo(cur[0].x + 0.01, cur[0].y); c.strokeStyle = COLORS[save.data.color]; c.lineWidth = 0.17; c.stroke(); }
  c.restore();
  const k = Math.max(0, 1 - inkUsed() / INK); c.fillStyle = 'rgba(38,40,59,.15)'; c.fillRect(pad.x + 8, pad.y + pad.s - 12, pad.s - 16, 6); c.fillStyle = k < 0.2 ? '#e4572e' : '#3aa7ff'; c.fillRect(pad.x + 8, pad.y + pad.s - 12, (pad.s - 16) * k, 6);
}
function frameBorn(dt: number) {
  bornT += dt;
  scene.back(c, W, H, 0, 0, 44);
  const b = beast!, a = bbox([...b.body, ...b.limbs.flatMap((l) => l.pts)]), s = Math.min((W * 0.7) / a.w, (H * 0.42) / a.h, 130), k = Math.min(1, bornT * 2.4), hop = Math.abs(Math.sin(bornT * 7)) * 34;
  c.save(); c.translate(W / 2, H * 0.44);
  c.save(); c.rotate(bornT * 0.5); c.fillStyle = 'rgba(255,210,63,.45)'; for (let i = 0; i < 12; i++) { c.rotate(Math.PI / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(-40, -Math.max(W, H)); c.lineTo(40, -Math.max(W, H)); c.fill(); } c.restore();
  c.translate(0, -hop); const e = 1 + Math.sin(k * 9) * 0.35 * (1 - k); c.scale(s * k * e, (s * k) / e); c.translate(-a.cx, -a.cy);
  drawIdle(c, b, scene.th.ink, { air: bornT < 0.5 ? 1 : 0, look: 1, happy: true, eye: save.data.eye }, 1.2); c.restore();
  c.fillStyle = scene.th.ink; c.textAlign = 'center'; c.font = `${Math.min(54, W / 9)}px N`; c.fillText(b.name, W / 2, H * 0.8, W - 30);
  if (bornT > 1.7) startRace(b);
}
function frameRace(dt: number) {
  const r = race!, p = me!.body.getPosition(), wide = W > H * 1.05, vh = wide ? H : rp.y - 6;
  const want = Math.min(W / (wide ? 15 : 9.6), vh / 7.6);
  cam.s = want; cam.x += (p.x + (wide ? 2.2 : 1.6) - cam.x) * Math.min(1, dt * 5);
  const gy = groundAt(r.track, p.x), ty = Math.min(p.y - 0.2, (gy > 90 ? p.y : gy) - 1.5) ; cam.y += (ty - cam.y) * Math.min(1, dt * 4);
  scene.back(c, W, vh + 40, cam.x, cam.y, cam.s);
  c.save(); c.translate(W / 2, vh * 0.6); c.scale(cam.s, cam.s); c.translate(-cam.x, -cam.y);
  const hx = W / 2 / cam.s + 1.5;
  scene.world(c, cam.x - hx, cam.x + hx);
  const th = scene.th;
  for (const q of [...r.racers].reverse()) {
    if (Math.abs(q.body.getPosition().x - cam.x) > hx + 2) continue;
    if (!q.you) c.globalAlpha = 0.72;
    if (q.lost <= 0) drawRacer(c, q, th.ink, { air: q.air, look: 1, happy: !!q.time && q.place < 3, sad: !!q.time && q.place > 2, eye: q.you ? save.data.eye : q.beast.color % 5 });
    c.globalAlpha = 1;
  }
  const mp = me!.body.getPosition(), topY = mp.y - 1.9 + Math.sin(performance.now() / 200) * 0.12;
  if (me!.lost <= 0 && !me!.time) { c.fillStyle = th.acc; c.beginPath(); c.moveTo(mp.x - 0.28, topY); c.lineTo(mp.x + 0.28, topY); c.lineTo(mp.x, topY + 0.38); c.fill(); }
  for (const q of talk) { const b = q.r.body.getPosition(); c.save(); c.translate(b.x + 0.5, b.y - 2.2); c.scale(1 / cam.s, 1 / cam.s); c.font = '20px N'; const w = c.measureText(q.s).width + 20; c.fillStyle = '#fff'; c.strokeStyle = '#26283b'; c.lineWidth = 2.5; c.beginPath(); c.roundRect(-w / 2, -17, w, 32, 13); c.fill(); c.stroke(); c.beginPath(); c.moveTo(-8, 14); c.lineTo(-14, 27); c.lineTo(4, 14); c.fill(); c.stroke(); c.fillStyle = '#26283b'; c.textAlign = 'center'; c.fillText(q.s, 0, 6); c.restore(); }
  for (let i = parts.length; i--; ) { const q = parts[i]; q.l -= dt; if (q.l < 0) { parts.splice(i, 1); continue; } q.x += q.vx * dt; q.y += q.vy * dt; q.vy += (q.rot ? 11 : 2) * dt; c.fillStyle = q.c; c.globalAlpha = Math.min(1, q.l * 2.5); if (q.rot) { c.save(); c.translate(q.x, q.y); c.rotate(q.l * 9); c.fillRect(-q.r, -q.r / 2, q.r * 2, q.r); c.restore(); } else { c.beginPath(); c.arc(q.x, q.y, q.r, 0, 7); c.fill(); } }
  c.globalAlpha = 1; c.restore();
  if (slow) { c.fillStyle = 'rgba(58,167,255,.1)'; c.fillRect(0, 0, W, vh); }
  if (mode === 'race') {
    if (!wide) { c.fillStyle = th.bg; c.fillRect(0, rp.y - 10, W, H); }
    page(rp.x, rp.y, rp.w, rp.h, th);
    c.lineCap = c.lineJoin = 'round';
    const k = legScale(), col = COLORS[me!.beast.color % COLORS.length];
    if (legStroke) { c.beginPath(); legStroke.forEach((q, i) => (i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y))); c.strokeStyle = th.ink; c.lineWidth = 0.28 * k; c.stroke(); c.strokeStyle = col; c.lineWidth = 0.17 * k; c.stroke(); }
    else { const b = bbox(lastLeg); c.save(); c.globalAlpha = 0.38; c.translate(rp.x + rp.w / 2 - b.cx * k * 0.8, rp.y + rp.h / 2 + 8 - b.cy * k * 0.8); c.scale(k * 0.8, k * 0.8); trace(c, lastLeg, false); c.strokeStyle = th.ink; c.lineWidth = 0.27; c.stroke(); c.strokeStyle = col; c.lineWidth = 0.17; c.stroke(); c.fillStyle = th.ink; c.beginPath(); c.arc(0, 0, 0.14, 0, 7); c.fill(); c.restore(); }
  }
}
/** store cover: a hand draws a beast while the others already run */
function cover(w: number, h: number) {
  c.setTransform(1, 0, 0, 1, 0, 0); cv.width = w; cv.height = h;
  const th = THEMES[0], u = Math.min(w, h) / 10, wide = w > h * 1.2, gy = h * (wide ? 0.86 : 0.88);
  c.fillStyle = '#ffd23f'; c.fillRect(0, 0, w, h);
  c.save(); c.translate(w / 2, h * 0.5); c.fillStyle = '#ffdf6b'; for (let i = 0; i < 14; i++) { c.rotate(Math.PI / 7); c.beginPath(); c.moveTo(0, 0); c.lineTo(-w * 0.13, -w); c.lineTo(w * 0.13, -w); c.fill(); } c.restore();
  const put = (i: number, x: number, y: number, s: number, m: object, a = 0) => { const b = preset(i, 'en'); c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); drawIdle(c, b, th.ink, { air: 0, look: 1, ...m } as never, 1.6); c.restore(); };
  c.fillStyle = '#fdfbf4'; c.fillRect(0, gy, w, h); c.save(); c.scale(u, u); trace(c, Array.from({ length: Math.ceil(w / u) + 3 }, (_, i) => ({ x: i - 1, y: gy / u + Math.sin(i * 0.9) * 0.08 })), false); c.strokeStyle = th.ink; c.lineWidth = 0.16; c.stroke(); c.restore();
  if (wide) { put(5, w * 0.12, gy - u * 2.1, u * 1.45, { eye: 4 }, -0.12); put(4, w * 0.84, gy - u * 4.6, u * 1.45, { air: 1 }, -0.2); put(2, w * 0.88, gy - u * 1.5, u * 1.25, { eye: 1 }, 0.1); }
  else { put(5, w * 0.2, gy - u * 1.75, u * 1.15, { eye: 4 }, -0.12); put(2, w * 0.83, gy - u * 1.35, u * 1.1, { eye: 1 }, 0.1); if (h > w) put(4, w * 0.76, h * 0.38, u * 1.2, { air: 1 }, -0.2); }
  // the sheet with a cat being drawn
  const cat = makeBeast([[[0.9, 1.7], [1.9, 1.5], [2.3, 1.5], [2.4, 0.8], [2.7, 1.1], [3, 1.1], [3.3, 0.8], [3.4, 1.7], [2.9, 2.1], [2.7, 2.4], [0.9, 2.4], [0.8, 1.9]], [[1.1, 2.4], [1, 3.3]], [[1.6, 2.4], [1.6, 3.3]], [[2.2, 2.4], [2.2, 3.3]], [[2.6, 2.3], [2.7, 3.3]], [[0.9, 1.8], [0.4, 1.4], [0.5, 0.7]]].map((s) => s.map(([x, y]) => ({ x, y }))), 0);
  const cx = w * 0.49, cy = gy - u * (wide ? 2.75 : 2.6), s = u * (wide ? 1.95 : 1.75);
  c.save(); c.translate(cx, cy); c.scale(s, s); drawIdle(c, cat, th.ink, { air: 0, look: 1, happy: true }, 1.3);
  if (!wide) c.globalAlpha = 0;
  c.translate(1.72, 0.55); c.rotate(-0.62); c.strokeStyle = th.ink; c.lineWidth = 0.06; c.lineJoin = 'round'; c.fillStyle = '#ffe3b8'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-0.17, 0.4); c.lineTo(0.17, 0.4); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#3aa7ff'; c.beginPath(); c.rect(-0.17, 0.4, 0.34, 1.3); c.fill(); c.stroke(); c.fillStyle = '#ff7ac6'; c.beginPath(); c.roundRect(-0.17, 1.7, 0.34, 0.26, 0.08); c.fill(); c.stroke(); c.restore();
  c.save(); c.translate(w / 2, u * (wide ? 2.45 : h > w ? 3.1 : 2.45)); c.rotate(-0.035); c.textAlign = 'center'; c.lineJoin = 'round'; c.font = `${u * (wide ? 2.7 : 2.55)}px N`; c.strokeStyle = th.ink; c.lineWidth = u * 0.42; c.strokeText('SCRAWLY', 0, 0); c.fillStyle = '#fff'; c.fillText('SCRAWLY', 0, 0); c.restore();
}
let last = 0;
function frame(now: number) {
  requestAnimationFrame(frame);
  const raw = now - last; last = now;
  if (paused || hostPaused) return;
  step(Math.min(0.05, raw / 1000));
  if (mode === 'race') perf.frame(raw);
}
export function step(dt: number) {
  c.setTransform(D, 0, 0, D, 0, 0);
  if (mode === 'draw') frameDraw(dt);
  else if (mode === 'born') frameBorn(dt);
  else { if (mode === 'race') tick(dt); else race?.update(dt); if (race) race.events.length = mode === 'end' ? 0 : race.events.length; frameRace(dt); if (mode === 'end') paint($<HTMLCanvasElement>('hero'), me!.beast, 1, beatIt, !beatIt); }
}
function setPause(p: boolean) {
  if (p === paused) return;
  paused = p; setPausedAudio(p); $('pauseS').classList.toggle('hide', !p);
  $('pauseT').textContent = t.pause; $('resume').textContent = t.resume; $('quit').textContent = t.other; $('signB').textContent = t.sign; $('signB').classList.toggle('hide', !canSignIn());
  platformMessage(p ? 'level_paused' : 'level_resumed'); if (p) interstitialAtPause();
}

export async function startApp() {
  addEventListener('resize', resize); resize();
  readDuel(); showDraw(); coins();
  $('undo').onclick = () => { strokes.pop(); play('tap'); refresh(); };
  $('dice').onclick = () => { const i = Math.floor(Math.random() * PRESETS.length); strokes = PRESETS[i].s.map((s) => s.map((p) => ({ x: p.x + (Math.random() - 0.5) * 0.12, y: p.y + (Math.random() - 0.5) * 0.12 }))); play('whoosh', 0.6); refresh(); };
  $('zoo').onclick = () => { play('tap'); album(); };
  $('albumX').onclick = () => { play('tap'); $('album').classList.add('hide'); };
  $('go').onclick = born;
  $('next').onclick = () => { play('tap'); interstitialAtPause(); if (duel && beatIt) { duel = null; strokes = []; showDraw(); } else startRace(me!.beast); };
  $('other').onclick = () => { play('tap'); interstitialAtPause(); if (beatIt) duel = null; strokes = []; showDraw(); };
  $('share').onclick = () => void share();
  $('cardBtn').onclick = saveCard;
  $('x2').onclick = async () => { if (!(await showRewarded('coins_x2'))) return toast(t.adEarly); save.update((d) => { d.coins += earned; }); $<HTMLButtonElement>('x2').disabled = true; play('coin'); coins(); };
  $('pauseB').onclick = () => setPause(true); $('resume').onclick = () => setPause(false);
  $('quit').onclick = () => { setPause(false); strokes = []; showDraw(); };
  $('signB').onclick = async () => { if (await signIn()) { coins(); $('signB').classList.add('hide'); } };
  const mu = () => $('mute').classList.toggle('off', !save.data.settings.sound);
  $('mute').onclick = () => { save.update((d) => { d.settings.sound = d.settings.music = !d.settings.sound; }); mu(); refreshAudio(); }; mu();
  addEventListener('keydown', (e: KeyboardEvent) => { if (e.code === 'KeyP' && mode === 'race') setPause(!paused); });
  document.addEventListener('visibilitychange', () => { setHiddenAudio(document.hidden); if (document.hidden && mode === 'race' && !me?.time) setPause(true); });
  setPlatformAudio(bridge()?.platform.isAudioEnabled ?? true);
  onPlatform('AUDIO_STATE_CHANGED', setPlatformAudio); onPlatform('PAUSE_STATE_CHANGED', (p) => { hostPaused = p; setPausedAudio(p || paused); });
  await Promise.race([document.fonts.load('30px N', 'Аa'), new Promise((r) => setTimeout(r, 1500))]);
  $('boot').remove();
  requestAnimationFrame((n) => { last = n; frame(n); platformMessage('game_ready'); sendEvent('game_ready_shown', { duel: !!duel }); });
  void initAudio();
  // hooks for tests and for filming the game
  (window as unknown as { __g: unknown }).__g = { get mode() { return mode; }, get race() { return race; }, get me() { return me; }, pad: () => pad, rp: () => rp, k: legScale, set: (s: P[][]) => { strokes = s; refresh(); }, born, step, save, coins, cover };
}
