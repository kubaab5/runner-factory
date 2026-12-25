"""text -> speech: one voice or a talk between several, with subtitles timed by the real length of every phrase"""
import os, re, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get('MODEL_DIR', os.path.join(ROOT, 'model'))
SR = 24000
class InputError(Exception): pass
LANG = {'a': 'en-us', 'b': 'en-gb', 'e': 'es', 'f': 'fr-fr', 'i': 'it', 'p': 'pt-br'}
VOICES = 'af_heart af_bella af_nicole af_aoede af_kore af_sarah af_nova af_sky af_alloy af_jessica af_river am_michael am_fenrir am_puck am_echo am_eric am_liam am_onyx am_adam bf_emma bf_isabella bf_alice bf_lily bm_george bm_fable bm_lewis bm_daniel ef_dora em_alex ff_siwis if_sara im_nicola pf_dora pm_alex'.split()
_k = None
def engine():
    global _k
    if _k is None:
        import onnxruntime as ort
        from kokoro_onnx import Kokoro
        o = ort.SessionOptions(); o.intra_op_num_threads = max(1, min(6, os.cpu_count() or 1)); o.add_session_config_entry('session.intra_op.allow_spinning', '0')
        _k = Kokoro.from_session(ort.InferenceSession(os.path.join(MODEL, 'kokoro-v1.0.onnx'), o, providers=['CPUExecutionProvider']), os.path.join(MODEL, 'voices-v1.0.bin'))
    return _k
def voice(v):
    v = str(v or '').strip().lower()
    if v not in VOICES: raise InputError(f'Unknown voice "{v[:40]}". Use one of: {", ".join(VOICES)}')
    return v

# ---------- script
ABBR = re.compile(r'\b(?:Mr|Mrs|Ms|Dr|Prof|St|vs|etc|Sr|Jr|No|Sra|Dra|Mme|Sig|e\.g|i\.e|[A-Z])\.$')
def sentences(t):
    o = []; a = 0
    for m in re.finditer(r'[.!?…]+["»”’)\]]*(?=\s|$)', t):
        if ABBR.search(t[a:m.end()]) and m.end() < len(t): continue
        o.append(t[a:m.end()].strip()); a = m.end()
    o.append(t[a:].strip()); return [s for s in o if s]
def cut(s, n=260):
    """a very long sentence is cut at a comma, or at a space"""
    while len(s) > n:
        c = [m.end() for m in re.finditer(r'[,;:—]\s', s[:n]) if m.end() > n * .35] or [m.end() for m in re.finditer(r'\s', s[:n])] or [n]
        yield s[:c[-1]].strip(); s = s[c[-1]:].strip()
    if s: yield s
def script(text, main, cast=None):
    """list of (kind, ...): ('say', speaker, voice, phrase) or ('wait', seconds)"""
    text = re.sub(r'\r\n?', '\n', text or ''); cast = {k.strip().lower(): (k.strip(), voice(v)) for k, v in (cast or {}).items() if k.strip()}; o = []; who, vc = '', voice(main)
    for para in text.split('\n'):
        para = re.sub(r'\s+', ' ', para).strip()
        if not para: continue
        if cast and (m := re.match(r'[*_]*([^:：]{1,40}?)[*_]*\s*[:：][*_]*\s*(.*)', para)) and m[1].strip().lower() in cast:
            new, v = cast[m[1].strip().lower()]
            if o and o[-1][0] == 'say': o.append(('wait', .38 if new != who else .55))
            who, vc, para = new, v, m[2]
        elif o and o[-1][0] == 'say': o.append(('wait', .55))
        for part in re.split(r'(\[pause(?:\s+[\d.]+\s*s?)?\])', para, flags=re.I):
            if m := re.fullmatch(r'\[pause(?:\s+([\d.]+)\s*s?)?\]', part, re.I):
                try: o.append(('wait', min(10.0, float(m[1] or 1))))
                except ValueError: o.append(('wait', 1.0))
                continue
            buf = ''
            for s in sentences(part):
                if buf and (len(buf) >= 45 or len(buf) + len(s) > 200): o += [('say', who, vc, x) for x in cut(buf)]; buf = ''
                buf = (buf + ' ' + s).strip()
            if buf: o += [('say', who, vc, x) for x in cut(buf)]
    return [x for x in o if x[0] == 'wait' or re.search(r'\w', x[3])]
def size(parts): return sum(len(p[3]) for p in parts if p[0] == 'say')

# ---------- sound
def trim(x, th=.004, pad=.03):
    i = np.flatnonzero(np.abs(x) > th)
    return x[:0] if not len(i) else x[max(0, i[0] - int(pad * SR)):i[-1] + int(pad * SR * 2)]
def speak(parts, raw, speed=1.0, tell=lambda t: None):
    k = engine(); pos = 0; seg = []; done = 0; total = max(1, size(parts))
    with open(raw, 'wb') as f:
        def add(x):
            nonlocal pos
            f.write((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); pos += len(x)
        add(np.zeros(int(.15 * SR), np.float32)); last = 'wait'
        for p in parts:
            if p[0] == 'wait': add(np.zeros(int(p[1] / max(speed, .8) * SR), np.float32)); last = 'wait'; continue
            _, who, v, t = p
            if last == 'say': add(np.zeros(int(.22 / speed * SR), np.float32))
            x, _r = k.create(t, voice=v, speed=speed, lang=LANG[v[0]], trim=False); x = trim(np.asarray(x, np.float32).reshape(-1))
            if not len(x): raise RuntimeError('no sound for: ' + t[:60])
            a = pos / SR; add(x); seg.append(dict(start=round(a, 2), end=round(pos / SR, 2), speaker=who, voice=v, text=t)); done += len(t); tell(done / total); last = 'say'
        add(np.zeros(int(.3 * SR), np.float32))
    return seg, pos / SR
def encode(raw, out, fmt='mp3'):
    c = ['-c:a', 'libmp3lame', '-b:a', '128k'] if fmt == 'mp3' else ['-c:a', 'pcm_s16le']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', *c, out], check=True)

# ---------- subtitles
def cues(seg, n=84):
    o = []
    for s in seg:
        t = s['text']; w = t.split(); k = -(-len(t) // n); goal = len(t) / k; g = [[]]
        for x in w:
            if len(' '.join(g[-1])) >= goal and len(g) < k or g[-1] and len(' '.join(g[-1] + [x])) > n: g.append([])
            g[-1].append(x)
        L = [' '.join(x) for x in g if x]; tot = sum(map(len, L)); a = s['start']; d = s['end'] - s['start']
        for i, l in enumerate(L):
            b = a + d * len(l) / tot
            if len(l) > 42:
                c = [m.start() for m in re.finditer(' ', l)]
                if c: j = min(c, key=lambda j: abs(j - len(l) / 2)); l = l[:j] + '\n' + l[j + 1:]
            o.append((a, b, (f'{s["speaker"]}: ' if s['speaker'] and i == 0 and (not o or o[-1][3] != s['speaker']) else '') + l, s['speaker'])); a = b
    return o
def _ts(t, s): ms = round(t * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{s}{ms % 1000:03d}'
def srt(seg): return '\n'.join(f'{i}\n{_ts(c[0], ",")} --> {_ts(c[1], ",")}\n{c[2]}\n' for i, c in enumerate(cues(seg), 1))
def vtt(seg): return 'WEBVTT\n\n' + '\n'.join(f'{_ts(c[0], ".")} --> {_ts(c[1], ".")}\n{c[2]}\n' for c in cues(seg))
