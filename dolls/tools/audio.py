# Sounds: cut, slowed and layered from the CC0 "SFX Kit" (npm @fastmotion/sfx, LICENSE-SOUNDS: CC0 1.0) plus synthesis (laughs, whispers, music box). python3 tools/audio.py <pack>/sounds → public/snd/*.mp3
import numpy as np, subprocess, sys, glob
from scipy.signal import butter, sosfilt, fftconvolve
P = sys.argv[1]; R = 44100; rn = np.random.RandomState(4)
def ld(n, sp=1.0):
    f = glob.glob(f'{P}/*/{n}.flac')[0]; b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'aresample={R},asetrate={int(R * sp)},aresample={R}', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-'], capture_output=True).stdout; a = np.frombuffer(b, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() + 1e-9)
def bp(a, lo, hi): return sosfilt(butter(2, [lo / (R / 2), min(hi, 20000) / (R / 2)], 'band', output='sos'), a, axis=0)
def lp(a, f): return sosfilt(butter(2, f / (R / 2), output='sos'), a, axis=0)
def hp(a, f): return sosfilt(butter(2, f / (R / 2), 'high', output='sos'), a, axis=0)
def mix(n, *L):
    o = np.zeros((int(n * R), 2))
    for a, t, v in L: i = int(t * R); m = min(len(a), len(o) - i); o[i:i + m] += a[:m] * v
    return o
def ir(t, f, k): _t = np.arange(int(t * R)) / R; q = np.stack([lp(rn.randn(len(_t)), f) * np.exp(-_t * k) * np.minimum(1, _t / .008) for _ in (0, 1)], 1); return q / np.sqrt((q ** 2).sum(0))
ROOM, HALL = ir(.9, 4200, 6), ir(3.0, 3000, 2.1)
def rev(a, w, I=ROOM, tail=None): d = np.concatenate([a, np.zeros((int((tail or len(I) / R) * R), 2))]); return d + np.stack([fftconvolve(d[:, i], I[:, i])[:len(d)] for i in (0, 1)], 1) * w
def stretch(a, k, w=1 << 15):
    a = np.concatenate([a, np.zeros((w, 2))]); h = w // 2; W = np.hanning(w)[:, None]; n = int(len(a) * k / h); o = np.zeros((n * h + w, 2))
    for i in range(n): j = int(i * h / k); s = a[j:j + w]; s = np.pad(s, ((0, w - len(s)), (0, 0))); X = np.abs(np.fft.rfft(s * W, axis=0)); o[i * h:i * h + w] += np.fft.irfft(X * np.exp(2j * np.pi * rn.rand(*X.shape)), axis=0) * W
    return o / np.abs(o).max()
def env(a, i, o): n = len(a); e = np.ones(n); i, o = int(i * R), int(o * R); e[:i] = np.linspace(0, 1, i) ** 1.5; e[n - o:] *= np.linspace(1, 0, o) ** 1.5; return a * e[:, None]
def loop(a, x): n = int(x * R); b = a[:-n].copy(); k = np.linspace(0, 1, n)[:, None]; b[:n] = a[:n] * np.sqrt(k) + a[-n:] * np.sqrt(1 - k); return b
def wr(n, a, pk=.8, br='64k'):
    a = a / (np.abs(a).max() + 1e-9) * pk; e = np.where(np.abs(a).max(1) > .003)[0]; a = a if n in ('amb', 'fear') else a[max(0, e[0] - 100):min(len(a), e[-1] + 800)]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-ac', '2' if n in ('amb', 'fear', 'scare') else '1', '-b:a', br, f'public/snd/{n}.mp3'], input=a.astype(np.float32).tobytes()); F = np.abs(np.fft.rfft(a[:, 0])); print(n, round(len(a) / R, 2), 's rms', round(float(np.sqrt((a ** 2).mean())), 3), 'centre', int((F * np.fft.rfftfreq(len(a), 1 / R)).sum() / F.sum()))
T = lambda n: np.arange(int(n * R)) / R; st = lambda m: np.stack([m, m], 1)
fit = lambda a, s: np.resize(np.tile(a, (int(s * R / len(a)) + 2, 1)), (int(s * R), 2)); sl = lambda n, f, ph: (.55 + .45 * np.sin(2 * np.pi * f * T(n) + ph))[:, None]
# the house: a low bed, wind in the chimney
d = 46; low = fit(stretch(ld('sting-minimal-long', .3), 10), d); met = fit(stretch(ld('cinematic-metal-big', .4), 14), d); w = np.stack([rn.randn(int(d * R)) for _ in (0, 1)], 1); wind = bp(w, 180, 420) * sl(d, 1 / 13, 0) + bp(w, 500, 760) * .5 * sl(d, 1 / 9, 2) ** 2
wr('amb', loop(lp(low, 300) * .9 * sl(d, 1 / 23, 1) + bp(met, 50, 700) * .35 * sl(d, 1 / 17, 2) + wind / np.abs(wind).max() * .40, 5), .5, '80k')
s = stretch(ld('sting-airy-long', .7), 8); t = T(30); hi = sum(np.sin(2 * np.pi * f * t + 6 * np.sin(2 * np.pi * r * t)) for f, r in ((622, .21), (659, .17), (932, .13), (988, .19))); wr('fear', loop(lp(fit(met, 30), 180) * .8 + st(hi * .035 * (.6 + .4 * np.sin(2 * np.pi * 5.5 * t))) + bp(fit(s, 30), 400, 2400) * .35, 4), .6, '80k')
for i, (a, b, k) in enumerate((('foley-wood-touch', 'impact-medium-soft', .62), ('foley-wood-touch', 'impact-deep-soft', .55), ('foley-card-touch', 'impact-medium-soft', .68), ('foley-wood-touch', 'impact-heavy-soft', .7))): wr(f'step{i}', rev(mix(.6, (lp(ld(b, 1.0), 260), 0, .8), (lp(ld(a, k), 1500), .012, .45)), .12), .7)
for i, k in enumerate((.95, 1.12, .84, 1.25)): wr(f'tap{i}', rev(mix(.7, (bp(ld('impact-light-hard', k), 300, 5200), 0, .8), (bp(ld('foley-wood-touch', k * 1.3), 500, 6000), .055, .6), (lp(ld('impact-medium-firm', k), 420), 0, .5)), .30), .8)
def crk(n, f0, f1, seed): # stick-slip: a door or a wooden joint
    r = np.random.RandomState(seed); o = np.zeros(int(n * R)); x = 0
    while x < n - .05: q = x / n; f = f0 + (f1 - f0) * q + 14 * np.sin(q * 21 + seed); i = int(x * R); g = T(.028); p = sum(np.sin(2 * np.pi * h * (1 + .03 * r.normal()) * g + r.rand() * 6) * np.exp(-g * v) for h, v in ((430, 150), (810, 180), (1370, 230), (2250, 320))); o[i:i + len(g)] += p * (.5 + .5 * np.sin(np.pi * q)) * (.7 + .5 * r.rand()); x += 1 / max(8, f) * (.85 + .3 * r.rand())
    return st(o)
for i, (n, a, b) in enumerate(((1.6, 26, 70), (1.1, 60, 24), (2.2, 18, 48))): wr(f'creak{i}', rev(crk(n, a, b, i + 3), .35), .6)
for i, (n, a, b) in enumerate(((.42, 40, 95), (.34, 85, 45), (.5, 30, 70))): wr(f'joint{i}', rev(crk(n, a, b, i + 13), .25), .6)
for i, (a, k) in enumerate((('writing-chalk-draw', .42), ('foley-glass-slide', .38), ('writing-chalk-write', .35))): q = ld(a, k); wr(f'scrape{i}', rev(env(bp(q, 250, 5200)[:int(3 * R)], .05, .3), .5, HALL), .6)
# voices: a pulse train through formants
def voc(f, vow, am, breath=.1, seed=1):
    r = np.random.RandomState(seed); n = len(f); ph = np.cumsum(f * (1 + .008 * lp(r.randn(n), 30) * 30)) / R; p = ((ph % 1) ** 3 - .25) ; src = p + r.randn(n) * breath; o = 0
    for (c, bw, g) in vow: o = o + bp(src, max(60, c - bw), c + bw) * g
    return o * am
AH, EH, OO = [(950, 130, 1), (1500, 160, .6), (3100, 260, .30), (4300, 300, .15)], [(620, 90, 1), (2350, 200, .55), (3300, 260, .3)], [(430, 70, 1), (1050, 110, .35), (2900, 200, .12)]
def laugh(f0, k, n, seed, slow=1.):
    r = np.random.RandomState(seed); o = np.zeros(int((n * .19 * slow + .8) * R)); x = .03
    for i in range(n): L = (.11 + .03 * r.rand()) * slow; t = T(L); q = t / L; f = f0 * (1.22 - .36 * q) * (1 - i * k) * (1 + .05 * r.normal()) * np.ones(len(t)); a = np.sin(np.pi * np.clip(q, 0, 1)) ** .6 * (1 - .5 * i / n); h = rn.randn(int(.05 * R)); s = voc(f, AH if i % 3 else EH, a, .12, seed + i); j = int(x * R); o[j:j + len(s)] += s; o[j - len(h) // 2 if j > len(h) else 0:][:len(h)] += bp(h, 900, 4200) * np.hanning(len(h)) * .035; x += (.165 + .04 * r.rand()) * slow * (1 + .03 * i)
    return st(o)
wr('laugh0', rev(laugh(430, .025, 8, 2), .34, HALL), .6); wr('laugh1', rev(laugh(500, .015, 11, 8, .82), .42, HALL), .6)
a = laugh(250, .05, 7, 5, 1.7); wr('laugh2', rev(a + np.roll(laugh(262, .05, 7, 5, 1.7), 900, 0) * .6, .45, HALL), .65)
def whis(seed, n=2.4):
    r = np.random.RandomState(seed); N = int(n * R); w = np.stack([r.randn(N), r.randn(N)], 1); o = np.zeros((N, 2)); x = 0
    while x < n - .3: L = .07 + r.rand() * .16; i = int(x * R); m = int(L * R); f = r.choice([700, 1100, 1700, 2300, 3300, 5200]); o[i:i + m] += (bp(w[i:i + m], f * .8, f * 1.25) + bp(w[i:i + m], f * 1.7, f * 2.2) * .5) * np.hanning(m)[:, None] * (.4 + r.rand()); x += L * (.6 + r.rand() * .8)
    return o
wr('whisper0', rev(whis(3) + np.roll(whis(4), 3000, 0) * .7, .4), .5); wr('whisper1', rev(whis(9, 1.6), .4), .5)
b = lambda n, seed: st(bp(np.random.RandomState(seed).randn(int(n * R)), 350, 1900) * np.sin(np.pi * T(n) / n) ** 1.5); wr('breath', rev(mix(3.0, (b(1.1, 1), 0, 1), (b(1.5, 2), 1.35, .8)), .15), .5)
# a music box out of tune: own tune, minor, slowing down
def note(f, L=2.2): t = T(L); return st(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * v) * g for h, v, g in ((1, 2.2, 1), (2.02, 3.6, .3), (5.42, 9, .22), (8.9, 16, .10))) * np.minimum(1, t * 900))
o, x = np.zeros((int(11 * R), 2)), .1
for i, m in enumerate((76, 72, 69, 76, 77, 76, 71, 68, 74, 72, 69, 64, 68, 71, 69)): q = note(440 * 2 ** ((m - 69 + [0, .12, -.08, .05][i % 4]) / 12)); j = int(x * R); e = min(len(q), len(o) - j); o[j:j + e] += q[:e] * (.7 + .3 * (i % 3 == 0)); x += .42 * (1 + i * .055)
wr('box', rev(o, .6, HALL), .5)
kn = ld('impact-medium-hard', .8); wr('knock', rev(mix(1.6, (lp(kn, 900), 0, .8), (lp(kn, 850), .42, .7), (lp(kn, 950), .80, 1)), .5, HALL), .7)
wr('slam', rev(mix(1.5, (lp(ld('cinematic-slam-big', .8), 1800), 0, 1), (ld('impact-heavy-hard', .7), .0, .5)), .5, HALL), .85)
wr('flick0', mix(.7, (hp(ld('digital-static'), 700)[:int(.25 * R)], 0, .5), (ld('click-snap-firm', .8), 0, .6), (ld('click-snap-firm', .7), .16, .5)), .5); wr('flick1', mix(.5, (hp(ld('digital-interference'), 700)[:int(.2 * R)], 0, .5), (ld('click-snap-medium', .7), .08, .7)), .5)
wr('key', rev(mix(1.6, (ld('money-coin-drop', .75), 0, .6), (ld('mechanical-latch-light', .8), .05, .5), (note(988, 1.5), .10, .10), (note(740, 1.5), .22, .10)), .3), .6); wr('blow', env(bp(rn.randn(int(.6 * R))[:, None] * np.ones((1, 2)), 200, 1500), .08, .45), .5)
wr('lock', rev(mix(1.3, (ld('mechanical-lock-heavy', .7), 0, .8), (ld('mechanical-ratchet-heavy', .8), .15, .5), (lp(ld('impact-heavy-firm', .8), 900), .5, .8)), .4, HALL), .75)
bt = lambda f, v: st(np.sin(2 * np.pi * (f * T(.28) + 9 * (1 - np.exp(-T(.28) * 30)) / 6)) * np.exp(-T(.28) * v)); wr('beat', mix(.7, (bt(46, 15), 0, 1), (bt(42, 17), .24, .75)), .9)
# the catch: glass strings, a slam, two voices sliding up
t = T(1.7); q = t / 1.7; scr = sum(voc(f * (1 + .55 * np.minimum(1, q * 3) - .25 * q) * (1 + .03 * np.sin(2 * np.pi * 31 * t)), AH, np.minimum(1, t * 40) * (1 - q) ** .7, .5, i) for i, f in enumerate((610, 655, 733, 415))); clu = sum(np.sin(2 * np.pi * f * (1 + .02 * np.sin(2 * np.pi * 7 * t)) * t) for f in (1244, 1318, 1397, 1865, 1975)) * np.minimum(1, t * 90) * (1 - q)
wr('scare', rev(np.tanh(mix(2.0, (st(scr / np.abs(scr).max()), 0, 1.3), (st(clu / 5), 0, .7), (ld('cinematic-slam-massive', .9), 0, 1.1), (ld('cinematic-metal-massive', 1.2), .02, .5)) * 1.6), .4, HALL), .95, '96k')
wr('sting', rev(mix(1.6, (st(clu / 5), 0, .7), (lp(ld('cinematic-drum-big', .8), 700), 0, 1)), .5, HALL), .75)
wr('win', rev(mix(4, (ld('cinematic-slam-big', .6), 0, .4), (note(440, 3), .6, .3), (note(554, 3), .75, .3), (note(659, 3), .9, .3), (note(880, 3), 1.3, .25)), .7, HALL), .6)
