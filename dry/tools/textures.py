# Tiling surface maps for the hall: public/concrete.webp, tile.webp, rust.webp. RG slope, B height, and *_c.webp colour with wear in it
import numpy as np, cv2
from PIL import Image
N = 1024; R = np.random.RandomState(6)
def fbm(o0, o1, g=.55, seed=0, sx=1, sy=1):
    r = np.random.RandomState(seed); h = np.zeros((N, N), np.float32); a = 1.; o = o0
    while o <= o1:
        k = r.rand(max(1, int(o * sy)), max(1, int(o * sx))).astype(np.float32); k = np.pad(k, 2, mode='wrap'); f = (N / (k.shape[1] - 4), N / (k.shape[0] - 4)); b = cv2.resize(k, None, fx=f[0], fy=f[1], interpolation=cv2.INTER_CUBIC); ox, oy = int(round(2 * f[0])), int(round(2 * f[1])); h += a * b[oy:oy + N, ox:ox + N]; a *= g; o *= 2
    return (h - h.min()) / (h.max() - h.min())
def blur(h, s): return cv2.GaussianBlur(np.pad(h, 64, mode='wrap'), (0, 0), s)[64:-64, 64:-64]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dots(n, r0, r1, seed, soft=.6):
    r = np.random.RandomState(seed); h = np.zeros((N, N), np.float32)
    for _ in range(n):
        x, y, q, e = r.rand() * N, r.rand() * N, r0 + (r1 - r0) * r.rand() ** 3, .7 + .6 * r.rand(); m = int(q * 2 + 3); X, Y = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1)); g = 1 - ss(q * soft, q, np.hypot(X * e, Y / e) * (1 + .15 * np.sin(np.arctan2(Y, X) * 3 + x))); ix, iy = (int(x) + X) % N, (int(y) + Y) % N; h[iy, ix] = np.maximum(h[iy, ix], g)
    return h
def cracks(n, seed, w=1):
    r = np.random.RandomState(seed); im = np.zeros((N * 3, N * 3), np.uint8)
    for _ in range(n):
        x, y, a = N + r.rand() * N, N + r.rand() * N, r.rand() * 6.28
        for k in range(r.randint(40, 170)): a += r.normal() * .34; u, v = x + np.cos(a) * 7, y + np.sin(a) * 7; cv2.line(im, (int(x * 1), int(y)), (int(u), int(v)), 255, w, cv2.LINE_AA); x, y = u, v
    o = np.zeros((N, N), np.float32)
    for i in range(3):
        for j in range(3): o = np.maximum(o, im[i * N:(i + 1) * N, j * N:(j + 1) * N] / 255.)
    return o
def save(name, h, col, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; q = np.stack([gx, gy, h * 2 - 1], -1); Image.fromarray(np.clip(q * 127 + 128, 0, 255).astype(np.uint8)).save(f'public/{name}.webp', quality=86, method=6)
    Image.fromarray(np.clip(col ** (1 / 2.) * 255, 0, 255).astype(np.uint8)).save(f'public/{name}_c.webp', quality=82, method=6)
def C(*v): return np.array(v, np.float32)
def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
# --- cast concrete, 2.4 m a side
big, mid, fine, grit = fbm(3, 24, .6, 1), fbm(12, 128, .6, 2), fbm(64, 512, .75, 3), R.rand(N, N).astype(np.float32); holes, small, cr = dots(230, 2, 11, 4), dots(1500, 1, 3.4, 6), cracks(7, 8)
spall = ss(.62, .70, fbm(4, 64, .62, 21)); h = .55 + .16 * (big - .5) + .13 * (mid - .5) + .07 * (fine - .5) + .035 * (blur(grit, .8) - .5) * 3 - .16 * holes - .07 * small - .16 * blur(cr, .7) - spall * (.13 + .22 * (fbm(24, 256, .7, 22) - .5))
c = mix(C(.150, .150, .138), C(.255, .250, .228), ss(.25, .8, .5 * big + .5 * mid)); c *= (.80 + .40 * fine)[..., None]; c = mix(c, C(.075, .080, .070), ss(.50, .78, fbm(3, 48, .62, 31)) * .75); c = mix(c, C(.21, .19, .155), spall * .7); c = mix(c, C(.40, .40, .37), ss(.68, .86, fbm(6, 96, .6, 33)) * .35); c = mix(c, C(.03, .03, .028), np.clip(holes * .8 + small * .6 + blur(cr, .8) * 1.3, 0, 1)); save('concrete', h, c, 9)
# --- old pool tiles, 8 by 8, 15 cm each
T = 8; S = N // T; X, Y = np.meshgrid(np.arange(N), np.arange(N)); wob = (fbm(8, 32, .5, 41) - .5) * 5; ex = np.minimum((X + wob) % S, S - (X + wob) % S); ey = np.minimum((Y + wob) % S, S - (Y + wob) % S); e = np.minimum(ex, ey); ix, iy = (X // S), (Y // S); ti = R.rand(T, T, 4)[iy, ix]; gone = (ti[..., 0] > .985).astype(np.float32); chip = ss(.60, .66, fbm(10, 128, .6, 42)) * ss(26, 4, e); g = 1 - ss(3.2, 6.5, e); base = np.maximum(g, np.maximum(gone, chip))
h = .60 + (ti[..., 1] - .5) * .035 + ((X % S) / S - .5) * (ti[..., 2] - .5) * .10 + ((Y % S) / S - .5) * (ti[..., 3] - .5) * .10 + (blur(mid, 3) - .5) * .05; h = h * (1 - base) + base * (.44 + .10 * (fine - .5) + .05 * (grit - .5)); tcr = cracks(16, 44) * (1 - base); h -= tcr * .07
c = mix(C(.205, .225, .205), C(.300, .310, .285), ti[..., 1]); c = mix(c, C(.170, .200, .180), (ti[..., 2] > .8) * .6); c *= (.86 + .28 * fbm(5, 96, .6, 45))[..., None]; c = mix(c, C(.090, .082, .062), ss(.46, .85, fbm(3, 64, .62, 46)) * .75); c = mix(c, C(.050, .045, .034) * 1, base); c = mix(c, C(.02, .018, .015), np.clip(tcr * 1.1 + ss(8.5, 5, e) * (1 - base) * .5, 0, 1)); save('tile', blur(h, .7), c, 9)
# --- steel under old paint, 1.6 m
r = fbm(4, 256, .66, 51); p = ss(.50, .56, r); pit = fbm(32, 512, .8, 52); h = .5 + (1 - p) * .10 + p * .22 * (pit - .5) + ss(.47, .50, r) * (1 - p) * .05; c = mix(C(.060, .072, .070), C(.095, .105, .098), mid); rust = mix(C(.060, .026, .012), C(.200, .085, .032), pit); c = mix(c, rust, p); c = mix(c, C(.10, .055, .028), ss(.42, .50, r) * (1 - p) * .6); save('rust', blur(h, .6), c, 8)
# --- foam: R lace of the thin film, G bubbles, B clumps
from scipy.spatial import cKDTree
def worley(n, seed):
    r = np.random.RandomState(seed); p = r.rand(n, 2) * N; q = np.concatenate([p + [i * N, j * N] for i in (-1, 0, 1) for j in (-1, 0, 1)]); w1, w2 = (fbm(6, 64, .6, seed) - .5) * 60, (fbm(6, 64, .6, seed + 1) - .5) * 60; d, _ = cKDTree(q).query(np.stack([X + w1, Y + w2], -1).reshape(-1, 2), k=2); d = d.reshape(N, N, 2); return d[..., 0], d[..., 1]
a1, a2 = worley(170, 61); b1, b2 = worley(1500, 63); c1, c2 = worley(9000, 65); lace = np.maximum(np.maximum(1 - ss(0, 13, a2 - a1), (1 - ss(0, 5.5, b2 - b1)) * .8), (1 - ss(0, 2.6, c2 - c1)) * .55); lace = np.clip(lace * (.55 + .8 * fbm(6, 96, .6, 67)), 0, 1); bub = np.clip((1 - ss(0, 2.8, c2 - c1)) * .8 + .35 * fine, 0, 1); cl = fbm(4, 256, .66, 69)
Image.fromarray(np.clip(np.stack([lace, bub, cl], -1) * 255, 0, 255).astype(np.uint8)).save('public/foam.webp', quality=84, method=6)
