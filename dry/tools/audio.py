# Sound design from the CC0 "SFX Kit" (npm @fastmotion/sfx, LICENSE-SOUNDS: CC0 1.0): cut, slowed, layered, put into a stone hall. python3 tools/audio.py <pack>/sounds → public/snd/*.mp3
import numpy as np, subprocess, sys, os, glob
from scipy.signal import butter, sosfilt, fftconvolve
P = sys.argv[1]; R = 44100; rn = np.random.RandomState(4)
def ld(n, sp=1.0):
    f = glob.glob(f'{P}/*/{n}.flac')[0]; b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'aresample={R},asetrate={int(R * sp)},aresample={R}', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-'], capture_output=True).stdout; a = np.frombuffer(b, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() + 1e-9)
def bp(a, lo, hi): return sosfilt(butter(2, [lo / (R / 2), min(hi, 20000) / (R / 2)], 'band', output='sos'), a, axis=0)
def lp(a, f): return sosfilt(butter(2, f / (R / 2), output='sos'), a, axis=0)
def hp(a, f): return sosfilt(butter(2, f / (R / 2), 'high', output='sos'), a, axis=0)
def mix(n, *L):
    o = np.zeros((int(n * R), 2), np.float64)
    for a, t, v in L: i = int(t * R); m = min(len(a), len(o) - i); o[i:i + m] += a[:m] * v
    return o
_t = np.arange(int(3.2 * R)) / R; IR = np.stack([lp(rn.randn(len(_t)), 3800) * np.exp(-_t * 2.0) * np.minimum(1, _t / .02) for _ in (0, 1)], 1); IR /= np.sqrt((IR ** 2).sum(0))
def hall(a, w, tail=2.6): d = np.concatenate([a, np.zeros((int(tail * R), 2))]); r = np.stack([fftconvolve(d[:, i], IR[:, i])[:len(d)] for i in (0, 1)], 1); return d + r * w
def form(a, F): return sum(bp(a, f / 1.22, f * 1.22) * v for f, v in F)
def stretch(a, k, w=1 << 15):
    a = np.concatenate([a, np.zeros((w, 2))]); h = w // 2; W = np.hanning(w)[:, None]; n = int(len(a) * k / h); o = np.zeros((n * h + w, 2))
    for i in range(n): j = int(i * h / k); s = a[j:j + w]; s = np.pad(s, ((0, w - len(s)), (0, 0))); X = np.fft.rfft(s * W, axis=0); X = np.abs(X) * np.exp(2j * np.pi * rn.rand(*X.shape)); o[i * h:i * h + w] += np.fft.irfft(X, axis=0) * W
    return o / np.abs(o).max()
def env(a, i, o): n = len(a); e = np.ones(n); i, o = int(i * R), int(o * R); e[:i] = np.linspace(0, 1, i) ** 1.5; e[n - o:] *= np.linspace(1, 0, o) ** 1.5; return a * e[:, None]
def loop(a, x): n = int(x * R); b = a[:-n].copy(); k = np.linspace(0, 1, n)[:, None]; b[:n] = a[:n] * np.sqrt(k) + a[-n:] * np.sqrt(1 - k); return b
def wr(n, a, pk=.8, br='96k', mono=False):
    a = a / (np.abs(a).max() + 1e-9) * pk; e = np.where(np.abs(a).max(1) > .003)[0]; a = a if n in ('amb', 'fear') else a[:min(len(a), e[-1] + 800)]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-ac', '1' if mono else '2', '-b:a', br, f'public/snd/{n}.mp3'], input=a.astype(np.float32).tobytes()); print(n, round(len(a) / R, 2), 's rms', round(float(np.sqrt((a ** 2).mean())), 3), 'centre', int((np.abs(np.fft.rfft(a[:, 0])) * np.fft.rfftfreq(len(a), 1 / R)).sum() / np.abs(np.fft.rfft(a[:, 0])).sum()))
# the hall: a drone of stretched metal and low strings, far water
d = 48; low = stretch(ld('sting-warm-long', .35), 9); met = stretch(ld('cinematic-metal-massive', .5), 12); air = stretch(ld('sting-airy-long', .5), 9); wat = stretch(ld('props-splash', .55), 26)
tl = lambda a, s: np.resize(np.tile(a, (int(s * R / len(a)) + 2, 1)), (int(s * R), 2)); sl = lambda f, ph: (.55 + .45 * np.sin(2 * np.pi * f * np.arange(int((d + 6) * R)) / R + ph))[:, None]
bed = lp(tl(low, d + 6), 420) * .8 * sl(1 / 27, 0) + bp(tl(met, d + 6), 60, 900) * .5 * sl(1 / 18, 2) + bp(tl(air, d + 6), 300, 2200) * .13 * sl(1 / 13.5, 4) + bp(tl(wat, d + 6), 140, 1500) * .22 * sl(1 / 9, 1); wr('amb', loop(bed, 6), .55, '80k')
f = tl(stretch(ld('bass-rumble-long', .7), 5), 26) * .8 + bp(tl(stretch(ld('foley-glass-slide', .3), 14), 26), 180, 2600) * .30 + bp(tl(stretch(ld('riser-4s-soft', .5), 5), 26), 200, 1800) * .28; wr('fear', loop(f, 4), .6, '80k')
for i, k in enumerate((1, .82, 1.2)): wr(f'drip{i}', hall(mix(.6, (ld('props-drip', k), 0, 1)), 1.6), .5, '64k')
fl = ['foley-plastic-touch', 'impact-light-soft', 'foley-fabric-touch', 'foley-card-touch']
for i in range(4):
    a = mix(.35, (lp(ld('impact-light-soft', .72 + i * .06), 1800), 0, .8), (bp(ld(fl[i], .8), 300, 5000), .012, .5)); wr(f'step{i}', hall(a, .22, .6), .5, '64k', True); s = ld('props-splash', 1.5 + i * .12)[int(.02 * R):int(.24 * R)]; wr(f'wet{i}', hall(mix(.4, (a, 0, .6), (hp(env(s, .004, .14), 500), .01, .55)), .3, .7), .5, '64k', True)
wr('jump', hall(mix(.4, (ld('foley-fabric-slide', 1.1), 0, .7), (ld('swish-soft', .7), 0, .3)), .15, .4), .45, '64k', True); wr('land', hall(mix(.6, (lp(ld('impact-medium-soft', .85), 1500), 0, 1), (ld('foley-fabric-touch', .8), .02, .5)), .35, .8), .7, '64k', True)
sp = ld('props-splash'); sd = ld('props-splash', .62)
for i, k in enumerate((1, .8)): wr(f'splash{i}', hall(mix(2.4, (ld('props-splash', k), 0, 1), (sd, .03, .8), (lp(ld('impact-heavy-soft', .7), 300), 0, .6)), .6), .85, '80k')
for i in range(3): s = ld('props-splash', .8 + i * .13)[int(.05 * R):int(.6 * R)]; wr(f'stroke{i}', hall(bp(env(s, .09, .3), 200, 4200), .3, .8), .45, '64k', True)
# its voice
for i, (k, F) in enumerate(((.26, ((330, 1.5), (720, 1), (1900, .25))), (.33, ((420, 1.4), (900, 1), (2300, .3))), (.21, ((280, 1.5), (640, 1.1), (1500, .3))))):
    a = env(form(ld('foley-glass-slide', k), F), .5, .9)[:int(4 * R)]; b = env(form(ld('foley-wood-slide', k * .9), F), .4, .9)[:int(4 * R)]; c = env(form(ld('faller-4s-strong', .55), F), .4, 1.2)[:int(4.2 * R)]; wr(f'moan{i}', hall(mix(4.6, (a / np.abs(a).max(), 0, .8), (b / np.abs(b).max(), .2, .8), (c / np.abs(c).max(), .1, .7)), 1.5, 3), .8, '80k')
for i, k in enumerate((.62, .74)):
    F = ((900, 1.2), (1600, 1.1), (3100, .8)); a = env(form(np.tanh(ld('foley-glass-slide', k) * 6), F), .05, .5); b = form(np.tanh(ld('zip-in-hard', .35 + i * .05) * 5), F); c = form(np.tanh(ld('riser-1s-strong', .8) * 4), F); wr(f'shriek{i}', hall(mix(2.4, (a / np.abs(a).max(), 0, 1), (b / np.abs(b).max(), 0, .7), (c / np.abs(c).max(), 0, .8)), .9, 2.4), .85, '80k')
wr('roar', hall(mix(3.2, (np.tanh(ld('cinematic-thunder-big', .7) * 3), 0, .8), (form(np.tanh(ld('foley-wood-slide', .3) * 5), ((180, 1.5), (420, 1), (950, .5))), 0, 1.2), (ld('boom-drop-strong', .8), 0, .7)), .7), .9, '80k')
wr('horn', hall(mix(6.5, (lp(env(stretch(ld('cinematic-metal-big', .45), 3), 1.2, 2), 700), 0, 1), (env(stretch(ld('bass-rumble-long', .8), 2), 1.5, 2), .3, 1), (lp(ld('reverse-whoosh-long-strong', .4), 900), 1, .6)), 1.1), .85, '80k')
wr('wave', hall(mix(4.5, (lp(ld('whoosh-slow-hard', .42), 1800), 0, 1), (sd, .5, .9), (ld('props-splash', .45), .9, .9), (sp, 1.3, .6), (lp(ld('cinematic-thunder-big', .8), 500), .3, .7)), .6), .95, '80k')
for i, k in enumerate((.55, .62, .5)): wr(f'squeak{i}', hall(mix(.9, (bp(ld('mechanical-ratchet-heavy', k), 200, 4000), 0, .6), (bp(ld('foley-glass-slide', .9 + i * .1), 700, 3200), 0, .30)), .7, 1.4), .5, '64k')
wr('gate', hall(mix(6, (ld('mechanical-slider-heavy', .35), 0, .8), (ld('cinematic-metal-massive', .7), .1, 1), (lp(ld('foley-wood-slide', .2), 700), .5, .8), (ld('impact-deep-hard', .7), 4.2, .9)), 1), .9, '80k'); wr('crunch', hall(mix(1.6, (ld('impact-heavy-hard', .8), 0, 1), (ld('writing-chalk-tick', .5), .05, .7), (ld('foley-wood-touch', .5), .11, .9), (ld('foley-card-touch', .45), .2, .8), (sd, .1, .6)), .4), .9, '80k')
wr('ok', hall(mix(1.6, (ld('mechanical-lock-heavy', .7), 0, 1), (ld('cinematic-metal-big', .9), .1, .5)), .8), .7, '64k'); wr('pick', hall(mix(.5, (ld('mechanical-latch-light', .9), 0, 1)), .3, .6), .5, '64k', True); wr('creak', hall(mix(1.6, (bp(ld('foley-wood-slide', .45), 100, 2400), 0, 1)), .5, 1), .5, '64k', True); wr('beat', mix(.7, (lp(ld('cinematic-drum-big', .8), 160), 0, 1), (lp(ld('cinematic-drum-big', .7), 140), .2, .7)), .8, '64k', True)
