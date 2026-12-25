// The editor itself: plain ffmpeg, no shell. edit(input, dir, log) -> { file, thumb, duration, width, height, clips }
import { spawn } from 'node:child_process';
import { createWriteStream } from 'node:fs';
import { writeFile, readFile, stat } from 'node:fs/promises';
import { lookup } from 'node:dns/promises';
import { isIP } from 'node:net';
import path from 'node:path';
import { Readable, Transform } from 'node:stream';
import { pipeline } from 'node:stream/promises';

export class InputError extends Error {}
const MAX_FILE = 1024 ** 3, MAX_SECONDS = 30 * 60;
const run = (cmd, args) => new Promise((ok, no) => {
  const p = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'] }); let out = '', err = '';
  p.stdout.on('data', (d) => (out += d)); p.stderr.on('data', (d) => (err = (err + d).slice(-4000)));
  p.on('error', no); p.on('close', (c) => (c ? no(new Error(`${cmd} failed: ${err.trim().split('\n').slice(-4).join(' ')}`)) : ok(out)));
});
const ff = (...a) => run('ffmpeg', ['-hide_banner', '-nostdin', '-y', '-loglevel', 'error', ...a.flat()]);

const privateIp = (ip) => /^(0\.|10\.|127\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.|::1?$|fc|fd|fe80|::ffff:)/i.test(ip);
async function open(url, what, hops = 0) {
  let u; try { u = new URL(url); } catch { throw new InputError(`${what}: "${String(url).slice(0, 120)}" is not a link.`); }
  if (!/^https?:$/.test(u.protocol)) throw new InputError(`${what}: only http and https links work.`);
  const host = u.hostname.replace(/^\[|\]$/g, ''), ips = isIP(host) ? [host] : (await lookup(host, { all: true }).catch(() => { throw new InputError(`${what}: the site ${host} was not found.`); })).map((a) => a.address);
  if (!process.env.ALLOW_LOCAL && ips.some(privateIp)) throw new InputError(`${what}: this address is not public.`);
  const r = await fetch(u, { redirect: 'manual', signal: AbortSignal.timeout(300_000), headers: { 'user-agent': 'Mozilla/5.0 (video-editor-api)' } });
  if (r.status >= 300 && r.status < 400 && r.headers.get('location')) { if (hops > 5) throw new InputError(`${what}: too many redirects.`); return open(new URL(r.headers.get('location'), u).href, what, hops + 1); }
  if (!r.ok) throw new InputError(`${what}: the link answered ${r.status}.`);
  if (/text\/html/i.test(r.headers.get('content-type') ?? '')) throw new InputError(`${what}: the link opens a web page, not a file. A direct link to the file is needed.`);
  if (+(r.headers.get('content-length') ?? 0) > MAX_FILE) throw new InputError(`${what}: the file is larger than 1 GB.`);
  return r;
}
async function save(url, file, what) {
  const r = await open(url, what); let n = 0;
  await pipeline(Readable.fromWeb(r.body), new Transform({ transform(c, _, cb) { n += c.length; cb(n > MAX_FILE ? new InputError(`${what}: the file is larger than 1 GB.`) : null, c); } }), createWriteStream(file)); return file;
}
async function probe(file, what) {
  let j; try { j = JSON.parse(await run('ffprobe', ['-v', 'error', '-protocol_whitelist', 'file', '-show_streams', '-show_format', '-of', 'json', file])); } catch { throw new InputError(`${what}: this is not a video, image or audio file that can be read.`); }
  const v = j.streams.find((s) => s.codec_type === 'video' && !s.disposition?.attached_pic), a = j.streams.find((s) => s.codec_type === 'audio'), d = +(j.format?.duration ?? v?.duration ?? 0) || 0;
  return { video: !!v, audio: !!a, duration: d, image: !!v && /image2|_pipe|^(png|webp|gif)/.test(j.format?.format_name ?? '') && !(d > 0.2) };
}
const num = (x, d, lo, hi, what) => { if (x === undefined || x === null || x === '') return d; const n = Number(x); if (!Number.isFinite(n)) throw new InputError(`${what} must be a number.`); return Math.min(hi, Math.max(lo, n)); };

/* ---------- captions ---------- */
const sec = (t) => { const m = /(\d+):(\d+):(\d+)[,.](\d{1,3})/.exec(t); return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +m[4].padEnd(3, '0') / 1000 : NaN; };
export function parseCaptions(text, total) {
  const t = text.replace(/^\uFEFF/, '').replace(/\r/g, '');
  if (/\d+:\d+:\d+[,.]\d+\s*-->/.test(t)) return t.split(/\n\s*\n/).map((b) => { const l = b.split('\n'), i = l.findIndex((x) => x.includes('-->')); if (i < 0) return null; const [a, z] = l[i].split('-->').map(sec); return { a, z, s: l.slice(i + 1).join('\n').trim() }; }).filter((c) => c && c.s && c.z > c.a && c.a < total);
  const words = t.replace(/\s+/g, ' ').trim().split(' ').filter(Boolean), rows = []; let row = '';
  for (const w of words) { if (row && (row.length + w.length > 26 || /[.!?:;,]$/.test(row) && row.length > 12)) (rows.push(row), (row = '')); row += (row ? ' ' : '') + w; } if (row) rows.push(row);
  const all = rows.reduce((n, r) => n + r.length + 4, 0); let at = 0; return rows.map((s) => { const d = ((s.length + 4) / all) * total, c = { a: at, z: at + d, s }; at += d; return c; });
}
const stamp = (t) => { const c = Math.max(0, Math.round(t * 100)); return `${Math.floor(c / 360000)}:${String(Math.floor(c / 6000) % 60).padStart(2, '0')}:${String(Math.floor(c / 100) % 60).padStart(2, '0')}.${String(c % 100).padStart(2, '0')}`; };
export function ass(caps, { w, h, style, position, color }) {
  const m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(color ?? '#FFFFFF'); if (!m) throw new InputError('Caption color must look like #FFFFFF.');
  const col = `&H00${m[3]}${m[2]}${m[1]}`.toUpperCase(), k = Math.min(w, h) / 1080, size = Math.round({ bold: 78, box: 60, clean: 50 }[style] * k), al = { bottom: 2, middle: 5, top: 8 }[position], mv = Math.round(h * (h > w ? 0.17 : 0.08));
  const box = style === 'box', st = `Style: C,Noto Sans,${size},${col},${col},${box ? '&H50000000' : '&H00000000'},&H80000000,${style === 'clean' ? 0 : -1},0,0,0,100,100,0,0,${box ? 3 : 1},${box ? Math.round(16 * k) : Math.max(1, Math.round((style === 'bold' ? 6 : 2.5) * k))},${style === 'clean' ? Math.round(2 * k) : 0},${al},${Math.round(w * 0.08)},${Math.round(w * 0.08)},${mv},1`;
  const safe = (s) => s.replace(/<[^>]*>/g, '').replace(/\\/g, '⧵').replace(/[{}]/g, (c) => (c === '{' ? '(' : ')')).replace(/\n/g, '\\N');
  return `[Script Info]\nScriptType: v4.00+\nPlayResX: ${w}\nPlayResY: ${h}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n${st}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n${caps.map((c) => `Dialogue: 0,${stamp(c.a)},${stamp(c.z)},C,,0,0,0,,${safe(c.s)}`).join('\n')}\n`;
}

/* ---------- the edit ---------- */
const FORMATS = { '9:16': [9, 16], '1:1': [1, 1], '4:5': [4, 5], '16:9': [16, 9] };
export async function edit(input, dir, log = () => {}) {
  const pick = (k, set, d) => { const v = input[k] ?? d; if (!set.includes(v)) throw new InputError(`"${k}" must be one of: ${set.join(', ')}.`); return v; };
  const format = pick('format', Object.keys(FORMATS), '9:16'), fit = pick('fit', ['crop', 'blur', 'bars'], 'crop'), style = pick('captionStyle', ['bold', 'box', 'clean'], 'bold'), position = pick('captionPosition', ['bottom', 'middle', 'top'], 'bottom'), short = +pick('resolution', ['720', '1080'], '1080');
  const [rw, rh] = FORMATS[format], even = (x) => Math.round(x / 2) * 2, w = even(rw <= rh ? short : (short * rw) / rh), h = even(rw <= rh ? (short * rh) / rw : short), fps = Math.round(num(input.fps, 30, 24, 60, 'fps'));
  if (!Array.isArray(input.clips) || !input.clips.length) throw new InputError('Add at least one clip.'); if (input.clips.length > 60) throw new InputError('Up to 60 clips fit in one video.');
  const fetchOnce = new Map(), parts = []; let total = 0;
  for (const [i, raw] of input.clips.entries()) {
    const c = typeof raw === 'string' ? { url: raw } : raw ?? {}, what = `Clip ${i + 1}`, out = path.join(dir, `part${i}.mp4`); let src, info;
    const smp = /^sample:([12])$/.exec(c.url ?? '');
    if (smp) { src = path.join(dir, `sample${smp[1]}.mp4`); if (!fetchOnce.has(c.url)) { const g = smp[1] === '1' ? ['0x1B1464', '0xE84393', 220] : ['0x0B3D2E', '0xF9CA24', 330]; await ff('-f', 'lavfi', '-i', `gradients=s=1280x720:r=30:c0=${g[0]}:c1=${g[1]}:x0=0:y0=0:x1=1280:y1=720:speed=0.03:d=8`, '-f', 'lavfi', '-i', `sine=f=${g[2]}:d=8`, '-af', 'volume=0.15', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', src); fetchOnce.set(c.url, src); } }
    else if (fetchOnce.has(c.url)) src = fetchOnce.get(c.url);
    else { log(`${what}: downloading`); src = await save(c.url, path.join(dir, `src${i}`), what); fetchOnce.set(c.url, src); }
    info = await probe(src, what); if (!info.video) throw new InputError(`${what} has no picture.`);
    const start = info.image ? 0 : num(c.start, 0, 0, 1e6, `${what}: start`), end = info.image ? num(c.duration ?? c.end, 4, 0.2, 600, `${what}: duration`) : Math.min(num(c.end, info.duration || 1e6, 0, 1e6, `${what}: end`), info.duration || 1e6), len = end - start;
    if (!(len >= 0.1)) throw new InputError(`${what}: "end" must be after "start", and "start" must be inside the clip (${info.duration.toFixed(1)} s long).`);
    total += len; if (total > MAX_SECONDS) throw new InputError('The finished video can be up to 30 minutes long.');
    const S = `scale=${w}:${h}:force_original_aspect_ratio`, tail = `setsar=1,fps=${fps},format=yuv420p,setpts=PTS-STARTPTS`;
    const vf = fit === 'crop' ? `[0:v:0]${S}=increase:flags=lanczos,crop=${w}:${h},${tail}[v]` : fit === 'bars' ? `[0:v:0]${S}=decrease:flags=lanczos,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2,${tail}[v]` : `[0:v:0]split[x][y];[x]scale=${even(w / 8)}:${even(h / 8)}:force_original_aspect_ratio=increase,crop=${even(w / 8)}:${even(h / 8)},gblur=sigma=6,scale=${w}:${h},eq=brightness=-0.12[bg];[y]${S}=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,${tail}[v]`;
    log(`${what}: preparing ${len.toFixed(1)} s`);
    // every part gets the same shape, frame rate and a sound track, so that they can be joined
    await ff(info.image ? ['-loop', '1', '-framerate', fps] : ['-ss', start], '-t', len, '-protocol_whitelist', 'file', '-i', src, '-f', 'lavfi', '-t', len, '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex', `${vf};${info.audio && !info.image ? '[0:a:0]aresample=48000,aformat=channel_layouts=stereo,apad[a]' : '[1:a]anull[a]'}`, '-map', '[v]', '-map', '[a]', '-t', len, '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 14, '-c:a', 'pcm_s16le', '-f', 'matroska', out);
    parts.push({ file: out, len: (await probe(out, what)).duration || len });
  }
  let T = num(input.transition, 0, 0, 2, 'transition'); if (parts.length < 2) T = 0; T = Math.min(T, Math.min(...parts.map((p) => p.len)) / 2.5); if (T < 1.5 / fps) T = 0;
  let dur = parts.reduce((n, p) => n + p.len, 0) - T * (parts.length - 1); const joined = path.join(dir, 'joined.mkv');
  if (parts.length === 1) parts[0].out = parts[0].file;
  else {
    log(`Joining ${parts.length} clips`); const ins = parts.flatMap((p) => ['-i', p.file]); let g;
    if (!T) g = parts.map((_, i) => `[${i}:v][${i}:a]`).join('') + `concat=n=${parts.length}:v=1:a=1[v][a]`;
    else { let off = 0; g = parts.slice(1).map((_, i) => { off += parts[i].len - T; return `[${i ? `v${i}` : '0:v'}][${i + 1}:v]xfade=transition=fade:duration=${T}:offset=${off.toFixed(3)}[${i === parts.length - 2 ? 'v' : `v${i + 1}`}];[${i ? `a${i}` : '0:a'}][${i + 1}:a]acrossfade=d=${T}[${i === parts.length - 2 ? 'a' : `a${i + 1}`}]`; }).join(';'); }
    await ff(ins, '-filter_complex', g, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 14, '-c:a', 'pcm_s16le', joined); parts[0].out = joined;
  }
  const args = [], F = []; let voice = null, music = null, n = 1;
  if (input.voiceUrl) { log('Voiceover: downloading'); const f = await save(input.voiceUrl, path.join(dir, 'voice'), 'Voiceover'), p = await probe(f, 'Voiceover'); if (!p.audio) throw new InputError('Voiceover has no sound.'); voice = { f, d: p.duration, i: n++ }; }
  if (input.musicUrl) { log('Music: downloading'); const f = await save(input.musicUrl, path.join(dir, 'music'), 'Music'), p = await probe(f, 'Music'); if (!p.audio) throw new InputError('Music has no sound.'); music = { f, i: n++ }; }
  const loop = !!(input.matchVoice && voice && voice.d > dur); if (input.matchVoice && voice?.d) dur = Math.min(MAX_SECONDS, voice.d);
  args.push(...(loop ? ['-stream_loop', '-1'] : []), '-i', parts[0].out); if (voice) args.push('-protocol_whitelist', 'file', '-i', voice.f); if (music) args.push('-protocol_whitelist', 'file', '-stream_loop', '-1', '-i', music.f);
  let v = '[0:v]null'; const text = String(input.captions ?? '').trim();
  if (text) { const srt = /^https?:\/\/\S+$/.test(text) ? await readFile(await save(text, path.join(dir, 'caps'), 'Captions'), 'utf8') : text, caps = parseCaptions(srt, dur); if (!caps.length) throw new InputError('No captions were found in the captions field.'); await writeFile(path.join(dir, 'c.ass'), ass(caps, { w, h, style, position, color: input.captionColor || '#FFFFFF' })); v = `[0:v]ass=${path.join(dir, 'c.ass').replace(/([\\:'])/g, '\\$1')}`; }
  F.push(`${v},format=yuv420p[v]`); const mix = [`[c]`]; F.push(`[0:a]volume=${num(input.clipVolume, 100, 0, 100, 'clipVolume') / 100},apad[c]`);
  if (voice) F.push(`[${voice.i}:a:0]aresample=48000,aformat=channel_layouts=stereo,apad${music ? ',asplit[o][k]' : '[o]'}`), mix.push('[o]');
  if (music) { F.push(`[${music.i}:a:0]aresample=48000,aformat=channel_layouts=stereo,volume=${num(input.musicVolume, 25, 0, 100, 'musicVolume') / 100},afade=t=out:st=${Math.max(0, dur - 1.5).toFixed(2)}:d=1.5[m0]`, voice ? '[m0][k]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[m]' : '[m0]anull[m]'); mix.push('[m]'); }
  F.push(`${mix.join('')}${mix.length > 1 ? `amix=inputs=${mix.length}:duration=longest:normalize=0,` : ''}alimiter=limit=0.95[a]`);
  log(`Rendering ${dur.toFixed(1)} s at ${w}x${h}`); const file = path.join(dir, 'video.mp4'), thumb = path.join(dir, 'thumb.jpg');
  await ff(args, '-filter_complex', F.join(';'), '-map', '[v]', '-map', '[a]', '-t', dur.toFixed(3), '-r', fps, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 21, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', file);
  await ff('-ss', Math.min(1, dur / 3), '-i', file, '-frames:v', 1, '-q:v', 3, thumb); const p = await probe(file, 'Result');
  return { file, thumb, duration: p.duration, width: w, height: h, clips: parts.length, bytes: (await stat(file)).size };
}
