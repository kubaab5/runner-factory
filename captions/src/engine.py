"""speech -> words with times -> text, SRT, VTT, and a video with word-by-word captions"""
import json, os, re, subprocess, math, socket, ipaddress, urllib.parse, urllib.request
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get('MODEL_DIR', os.path.join(ROOT, 'model'))
SR = 16000
class InputError(Exception): pass

# ---------- files
def _public(host):
    try: infos = socket.getaddrinfo(host, None)
    except OSError: raise InputError(f'Cannot find the site {host}')
    if any(not ipaddress.ip_address(i[4][0].split('%')[0]).is_global for i in infos): raise InputError('Links to private networks are not allowed')
class _Redir(urllib.request.HTTPRedirectHandler):
    def redirect_request(s, req, fp, code, msg, headers, url):
        check_url(url); return super().redirect_request(req, fp, code, msg, headers, url)
def check_url(u):
    p = urllib.parse.urlparse(u)
    if p.scheme not in ('http', 'https') or not p.hostname: raise InputError(f'Not a web link: {u[:120]}')
    if re.search(r'(^|\.)(youtube\.com|youtu\.be|tiktok\.com|instagram\.com|facebook\.com|vimeo\.com|x\.com|twitter\.com)$', p.hostname): raise InputError(f'{p.hostname} is a page, not a file. Send a direct link to an audio or video file.')
    _public(p.hostname)
def fetch(u, path, limit=1 << 30):
    if u.startswith('sample:'):
        s = os.path.join(ROOT, 'samples', re.sub(r'\W', '', u[7:]) + '.mp4')
        if not os.path.exists(s): raise InputError('Unknown sample. Use sample:1')
        return s
    m = re.match(r'https://drive\.google\.com/(?:file/d/|open\?id=|uc\?.*id=)([\w-]+)', u)
    if m: u = f'https://drive.usercontent.google.com/download?id={m[1]}&export=download&confirm=t'
    if 'dropbox.com/' in u: u = re.sub(r'([?&])dl=0', r'\1dl=1', u)
    check_url(u)
    try:
        r = urllib.request.build_opener(_Redir).open(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; caption-actor)'}), timeout=60); n = 0
        with r, open(path, 'wb') as f:
            if 'text/html' in (r.headers.get('content-type') or ''): raise InputError('The link opens a web page, not a file. Send a direct link to the file.')
            while b := r.read(1 << 20):
                n += len(b)
                if n > limit: raise InputError('The file is larger than 1 GB')
                f.write(b)
    except InputError: raise
    except Exception as e: raise InputError(f'Could not download the file: {e}')
    return path
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], capture_output=True, text=True)
    if r.returncode: raise InputError('This file is not audio or video that can be read')
    j = json.loads(r.stdout); v = next((s for s in j['streams'] if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic')), None); a = any(s['codec_type'] == 'audio' for s in j['streams'])
    if not a: raise InputError('The file has no sound')
    w = h = 0
    if v:
        w, h = v['width'], v['height']; rot = next((abs(int(d.get('rotation', 0))) for d in v.get('side_data_list', []) if 'rotation' in d), 0)
        if rot in (90, 270): w, h = h, w
    return dict(duration=float(j['format'].get('duration') or 0), video=bool(v), w=w, h=h)

# ---------- speech
_rec = None
def recognizer():
    global _rec
    if _rec is None:
        import sherpa_onnx
        m = os.path.join(MODEL, 'asr')
        _rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{m}/encoder.int8.onnx', decoder=f'{m}/decoder.int8.onnx', joiner=f'{m}/joiner.int8.onnx', tokens=f'{m}/tokens.txt', num_threads=max(1, os.cpu_count() or 1), sample_rate=SR, feature_dim=80, model_type='nemo_transducer', decoding_method='greedy_search')
    return _rec
def pieces(path, lim=24.0):
    """parts of speech of up to `lim` seconds, cut in the pauses; the sound is read as a stream, so long files fit in memory"""
    import sherpa_onnx
    c = sherpa_onnx.VadModelConfig(); c.silero_vad.model = os.path.join(MODEL, 'silero_vad.onnx'); c.silero_vad.threshold = .35; c.silero_vad.min_silence_duration = .25; c.silero_vad.min_speech_duration = .15; c.silero_vad.max_speech_duration = 18; c.sample_rate = SR
    vad = sherpa_onnx.VoiceActivityDetector(c, buffer_size_in_seconds=60); W = c.silero_vad.window_size
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', str(SR), '-af', 'aresample=async=1:first_pts=0', '-f', 's16le', '-'], stdout=subprocess.PIPE)
    keep = np.zeros(0, np.float32); base = 0; cur = None
    def cut(a, b):
        nonlocal keep, base
        a = max(base, a); x = keep[a - base:b - base].copy(); return a / SR, x
    def drain():
        nonlocal cur
        while not vad.empty():
            s = vad.front; a, b = s.start - int(.18 * SR), s.start + len(s.samples) + int(.18 * SR); vad.pop()
            if cur and b - cur[0] <= lim * SR and a - cur[1] < 1.2 * SR: cur[1] = b
            else:
                if cur: yield cut(*cur)
                cur = [a, b]
    while True:
        raw = p.stdout.read(W * 2 * 32)
        if not raw: break
        x = np.frombuffer(raw[:len(raw) // 2 * 2], np.int16).astype(np.float32) / 32768; keep = np.concatenate([keep, x])
        for i in range(0, len(x), W): vad.accept_waveform(x[i:i + W])
        yield from drain()
        old = (cur[0] if cur else base + len(keep) - 40 * SR) - SR
        if old - base > 60 * SR: keep = keep[old - base:]; base = old
    vad.flush(); yield from drain()
    if cur: yield cut(*cur)
    if p.wait(): raise InputError('The sound of this file could not be read')
def transcribe(path, tell=lambda t: None):
    r = recognizer(); words = []
    for t0, x in pieces(path):
        s = r.create_stream(); s.accept_waveform(SR, x); r.decode_stream(s); q = s.result; end = t0 + len(x) / SR; part = []
        dur = list(getattr(q, 'durations', []) or [])
        for i, (k, t) in enumerate(zip(q.tokens, q.timestamps)):
            e = t0 + t + (dur[i] if i < len(dur) and dur[i] > 0 else .12)
            if k.startswith((' ', '▁')) or not part: part.append([k.lstrip(' ▁'), t0 + t, e])
            else: part[-1][0] += k; part[-1][2] = max(part[-1][2], e) if re.search(r'\w', k) else part[-1][2]
        part = [w for w in part if w[0]]
        for a, b in zip(part, part[1:] + [[None, end, end]]): a[2] = min(max(a[2], a[1] + .08), max(b[1], a[1] + .08))
        words += part; tell(end)
    return [dict(word=w, start=round(a, 2), end=round(b, 2)) for w, a, b in words]

# ---------- text files
def lines(words, chars=42, secs=6.0, gap=.8, rows=2, join=False):
    """phrases first (end of a sentence or a pause), then long phrases are cut into even parts; short ones may be joined"""
    L = lambda p: len(' '.join(x['word'] for x in p)); mx = chars * rows; ph = [[]]
    for w in words:
        c = ph[-1]
        if c and (re.search(r'[.!?…]["»”)]?$', c[-1]['word']) or w['start'] - c[-1]['end'] > gap): ph.append(c := [])
        c.append(w)
    out = []
    for p in filter(None, ph):
        while p:
            n = max(math.ceil(L(p) / mx), math.ceil((p[-1]['end'] - p[0]['start']) / secs))
            if n < 2 or len(p) < 2: out.append(p); break
            goal = L(p) / n; ok = [i for i in range(1, len(p)) if L(p[:i]) <= mx and p[i - 1]['end'] - p[0]['start'] <= secs] or [1]
            i = min(ok, key=lambda i: abs(L(p[:i]) - goal) - (goal * .4 if re.search(r'[,;:—]$', p[i - 1]['word']) else 0) - 20 * max(0, p[i]['start'] - p[i - 1]['end'])); out.append(p[:i]); p = p[i:]
    if not join: return out
    o = []
    for p in out:
        if o and L(o[-1] + p) <= mx and p[-1]['end'] - o[-1][0]['start'] <= secs and p[0]['start'] - o[-1][-1]['end'] < gap: o[-1] = o[-1] + p
        else: o.append(p)
    return o
def _wrap(t, n):
    if len(t) <= n: return t
    c = [m.start() for m in re.finditer(' ', t)]; ok = [i for i in c if i <= n and len(t) - i - 1 <= n] or c
    i = min(ok, key=lambda i: abs(i - len(t) / 2)) if ok else None; return t if i is None else t[:i] + '\n' + t[i + 1:]
def _ts(t, s): ms = round(t * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{s}{ms % 1000:03d}'
def cues(words):
    L = lines(words, join=True); o = []
    for i, l in enumerate(L):
        nx = L[i + 1][0]['start'] if i + 1 < len(L) else 1e9; o.append((l[0]['start'], min(max(l[-1]['end'] + .25, l[0]['start'] + 1.0), nx - .02), _wrap(' '.join(w['word'] for w in l), 42)))
    return o
def srt(words): return '\n'.join(f'{i}\n{_ts(a, ",")} --> {_ts(b, ",")}\n{t}\n' for i, (a, b, t) in enumerate(cues(words), 1))
def vtt(words): return 'WEBVTT\n\n' + '\n'.join(f'{_ts(a, ".")} --> {_ts(b, ".")}\n{t}\n' for a, b, t in cues(words))
def text(words):
    o = ''
    for i, w in enumerate(words): o += ('' if not i else '\n\n' if w['start'] - words[i - 1]['end'] > 2 and re.search(r'[.!?…]$', words[i - 1]['word']) else ' ') + w['word']
    return o

# ---------- captions on the video
STYLES = {'pop': dict(font='Inter Black', size=.078, out=.0085, upper=True), 'box': dict(font='Inter', bold=1, size=.056, box=True), 'clean': dict(font='Inter Semi Bold', size=.05, out=.0035)}
def _col(h, name):
    m = re.fullmatch(r'#?([0-9a-fA-F]{6})', (h or '').strip())
    if not m: raise InputError(f'{name}: use a hex color such as #FFE600')
    r, g, b = m[1][:2], m[1][2:4], m[1][4:]; return f'&H00{b}{g}{r}'.upper()
def ass(words, w, h, style='pop', color='#FFFFFF', accent='#FFE600', pos='bottom', per=0):
    st = STYLES[style]; k = min(w, h * 9 / 16 * 1.25) if h > w else min(w * .62, h * 1.0); fs = k * st['size'] * 1.18; c, a = _col(color, 'Text color'), _col(accent, 'Highlight color'); up = str.upper if st.get('upper') else str
    chars = int(w * .86 / (fs * (.66 if st.get('upper') else .52))); mv = int(h * {'bottom': .17 if h > w else .08, 'middle': 0, 'top': .1}[pos]); al = {'bottom': 2, 'middle': 5, 'top': 8}[pos]
    pages = lines(words, max(6, min(chars, 30)), 2.6 if style == 'pop' else 3.6, .6, 1 if style == 'pop' else 2)
    if per: pages = [p[i:i + per] for p in pages for i in range(0, len(p), per)]
    bs, ol, sh, oc = (3, fs * .22, 0, '&H50101010') if st.get('box') else (1, k * st['out'], k * .004, '&H00101010')
    o = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {w}', f'PlayResY: {h}', 'WrapStyle: 0', 'ScaledBorderAndShadow: yes', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         f'Style: C,{st["font"]},{fs:.0f},{c},{c},{oc},&H80000000,{-st.get("bold", 0)},0,0,0,100,100,0,0,{bs},{ol:.1f},{sh:.1f},{al},{int(w * .07)},{int(w * .07)},{mv},1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    T = lambda t: (lambda q: f'{q // 360000}:{q // 6000 % 60:02d}:{q // 100 % 60:02d}.{q % 100:02d}')(max(0, round(t * 100))); esc = lambda t: up(t).replace('\\', '').replace('{', '(').replace('}', ')')
    for i, p in enumerate(pages):
        nx = pages[i + 1][0]['start'] if i + 1 < len(pages) else 1e9
        for j, x in enumerate(p):
            s, e = x['start'], p[j + 1]['start'] if j + 1 < len(p) else min(x['end'] + .35, nx)
            if e - s < .02: continue
            pop = r'\fscx88\fscy88\t(0,90,\fscx100\fscy100)' if style == 'pop' and j == 0 else ''
            o.append(f'Dialogue: 0,{T(s)},{T(e)},C,,0,0,0,,' + (f'{{{pop}}}' if pop else '') + ' '.join((f'{{\\1c{a}&}}{esc(y["word"])}{{\\1c{c}&}}' if m == j else esc(y['word'])) for m, y in enumerate(p)))
    return '\n'.join(o) + '\n'
def burn(src, words, dst, info, tell=lambda t: None, **k):
    w, h = info['w'], info['h']; m = max(w, h)
    if m > 1920: w, h = w * 1920 / m, h * 1920 / m
    w, h = int(w) // 2 * 2, int(h) // 2 * 2; f = dst + '.ass'; open(f, 'w', encoding='utf-8').write(ass(words, w, h, **k)); q = lambda s: s.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v:0', '-map', '0:a:0', '-vf', f"scale={w}:{h},setsar=1,ass='{q(f)}':fontsdir='{q(os.path.join(ROOT, 'fonts'))}',format=yuv420p", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-progress', 'pipe:1', dst], stdout=subprocess.PIPE, text=True)
    for l in p.stdout:
        if l.startswith('out_time_ms=') and l[12:].strip().isdigit(): tell(int(l[12:]) / 1e6)
    if p.wait(): raise RuntimeError('ffmpeg failed')
    return w, h
