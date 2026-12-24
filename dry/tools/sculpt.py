# The Lifeguard, sculpted as distance fields and turned into meshes. Writes public/guard.json
import numpy as np, json, base64
from skimage.measure import marching_cubes
def ln(p, a, b, r0, r1):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
def el(p, c, r): q = (p - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)  # a minus b
def noise(p, f, s=3):
    r = np.random.RandomState(s); v = 0
    for i in range(5): d = r.normal(size=3); d /= np.linalg.norm(d); v = v + np.sin((p @ d) * f * (1 + i * .37) + r.rand() * 9)
    return v / 5
def head(p, op):
    # long drowned face looking along +z; op = how far the mouth is open
    d = el(p, (0, .05, 0), (.105, .15, .12)); d = su(d, el(p, (0, -.07 - op * .05, .022), (.078, .13 + op * .06, .085)), .05); d = su(d, el(p, (0, .055, .075), (.075, .025, .03)), .03)
    for s in (-1, 1): d = su(d, el(p, (s * .062, -.03, .07), (.022, .03, .025)), .035); d = su(d, el(p, (s * .108, .0, -.005), (.012, .04, .024)), .014)
    d = su(d, ln(p, (0, .035, .095), (0, -.03, .118), .010, .017), .018)
    for s in (-1, 1): d = ss(d, el(p, (s * .043, .017, .108), (.028, .022, .036)), .012)
    for s in (-1, 1): d = ss(d, el(p, (s * .008, -.045, .125), (.005, .006, .012)), .004)
    if op:
        d = ss(d, el(p, (0, -.13, .085), (.046, .078, .075)), .012)
        for i in range(9): x = (i - 4) * .0088; d = su(d, ln(p, (x, -.062 - abs(x) * .55, .092 - abs(x) * .5), (x, -.088 - abs(x) * .6 + (i % 2) * .006, .096 - abs(x) * .5), .0046, .0022), .003)
    else: d = ss(d, ln(p, (-.05, -.088, .098), (.05, -.088, .098), .004, .004), .010); d = ss(d, ln(p, (-.068, -.078, .075), (-.045, -.089, .1), .003, .003), .008); d = ss(d, ln(p, (.068, -.078, .075), (.045, -.089, .1), .003, .003), .008)
    d = su(d, ln(p, (0, -.1, -.035), (0, -.3, -.05), .052, .058), .04)
    for s in (-1, 1): d = su(d, ln(p, (s * .05, -.12, -.02), (s * .014, -.29, .0), .010, .010), .02)
    d = d + noise(p, 45) * .0014 + noise(p, 120, 5) * .0006
    # swimming cap
    return d
def hcol(p, op):
    skin = np.array([.62, .68, .66]); c = np.tile(skin, (len(p), 1)); m = .5 + .5 * noise(p, 30, 9); c *= (.86 + .2 * m)[:, None]
    for s in (-1, 1): e = np.clip(1 - np.linalg.norm((p - [s * .043, .017, .1]) / [.05, .042, .06], axis=1), 0, 1); c *= (1 - .93 * np.clip(e * 2.2, 0, 1))[:, None]; 
    v = np.clip((noise(p * [1, .5, 1], 85, 21) - .45) * 3, 0, 1); c = c * (1 - .35 * v[:, None]) + np.array([.2, .3, .45]) * .35 * v[:, None]
    mo = np.clip(1 - np.abs(p[:, 1] + .088) / .012, 0, 1) * (p[:, 2] > .05) * (np.abs(p[:, 0]) < .072) if not op else np.clip((1.0 - np.linalg.norm((p[:, :2] - [0, -.132]) / [.050, .083], axis=1)) * 7, 0, 1) * (p[:, 2] > -.02); c = c * (1 - .9 * np.clip(mo, 0, 1)[:, None]) + np.array([.10, .0, .01]) * np.clip(mo, 0, 1)[:, None]
    if op: th = np.zeros(len(p))
    if op:
        for i in range(9): x = (i - 4) * .0088; th = np.maximum(th, np.clip((.0062 - ln(p, (x, -.062 - abs(x) * .55, .092 - abs(x) * .5), (x, -.09 - abs(x) * .6 + (i % 2) * .006, .096 - abs(x) * .5), 0, 0)) / .0014, 0, 1) * (p[:, 2] > .055))
        c = c * (1 - th[:, None]) + np.array([.62, .58, .40]) * th[:, None]
    cap = p[:, 1] - .092 + .28 * np.maximum(0, -p[:, 2]) * -1 - .02 * np.sin(p[:, 0] * 18) * 0; k = np.clip(cap / .004, 0, 1)[:, None]; stripe = (np.abs(p[:, 0]) < .012)[:, None]; return c * (1 - k) + np.where(stripe, [.85, .85, .8], [.62, .035, .03]) * k
def body(p):
    # sits with the hands on the knees, far too long
    d = su(ln(p, (0, 0, 0), (0, .3, .0), .105, .078), ln(p, (0, .3, .0), (0, .56, -.02), .088, .135), .09); d = su(d, ln(p, (-.2, .62, -.03), (.2, .62, -.03), .062, .062), .09); d = su(d, ln(p, (0, .6, -.03), (0, .8, .02), .055, .05), .05)
    for s in (-1, 1):
        for i in range(5): d = su(d, ln(p, (s * .03, .52 - i * .055, .11 - i * .004), (s * .125, .47 - i * .055, .03), .010, .008), .014)
        d = su(d, ln(p, (s * .09, .0, .02), (s * .15, .06, .56), .082, .052), .05); d = su(d, ln(p, (s * .15, .06, .56), (s * .15, -.5, .5), .05, .034), .03); d = su(d, ln(p, (s * .15, -.52, .48), (s * .17, -.545, .68), .03, .022), .02)
        d = su(d, ln(p, (s * .23, .62, -.03), (s * .33, .3, .13), .042, .032), .04); d = su(d, ln(p, (s * .33, .3, .13), (s * .18, .14, .5), .032, .022), .02)
        for i in range(4): d = su(d, ln(p, (s * (.2 - i * .022), .135, .49), (s * (.21 - i * .03), .07 - .01 * i, .66), .011, .006), .010)
    return d + noise(p, 26) * .002
def swim(p):
    # hangs in the water under the head, arms open, legs far below
    d = su(ln(p, (0, -.24, -.03), (0, -.5, -.05), .06, .14), ln(p, (0, -.5, -.05), (0, -.95, -.12), .135, .09), .09); d = su(d, ln(p, (-.24, -.36, -.05), (.24, -.36, -.05), .055, .055), .09)
    for s in (-1, 1):
        for i in range(5): d = su(d, ln(p, (s * .03, -.46 - i * .055, .075 - i * .012), (s * .12, -.5 - i * .055, .0 - i * .01), .010, .008), .014)
        d = su(d, ln(p, (s * .26, -.37, -.05), (s * .52, -.62, .12), .042, .032), .04); d = su(d, ln(p, (s * .52, -.62, .12), (s * .44, -.72, .55), .032, .02), .02)
        for i in range(4): d = su(d, ln(p, (s * (.46 - i * .022), -.725, .54), (s * (.49 - i * .042), -.76 - .012 * i, .76), .011, .005), .010)
        d = su(d, ln(p, (s * .08, -1.0, -.13), (s * .12, -1.5, -.2), .075, .05), .06); d = su(d, ln(p, (s * .12, -1.5, -.2), (s * .1, -2.02, -.42), .048, .03), .03); d = su(d, ln(p, (s * .1, -2.02, -.42), (s * .12, -2.2, -.36), .03, .018), .02)
    return d + noise(p, 26) * .002
def scol(p):
    c = np.tile([.60, .66, .64], (len(p), 1)) * (.85 + .15 * noise(p, 18, 4))[:, None]; sh = (p[:, 1] < -.88) & (p[:, 1] > -1.24); c[sh] = [.60, .03, .03]; return c
def bcol(p):
    c = np.tile([.60, .66, .64], (len(p), 1)) * (.85 + .15 * noise(p, 18, 4))[:, None]; sh = (p[:, 1] < .10) & (p[:, 2] < .30) & (p[:, 1] > -.2); c[sh] = [.60, .03, .03]; st = sh & (np.abs(np.abs(p[:, 0]) - .165) < .018); c[st] = [.8, .8, .76]
    cord = (np.abs(np.abs(p[:, 0]) - (p[:, 1] - .42) * .28) < .007) & (p[:, 1] > .42) & (p[:, 1] < .68) & (p[:, 2] > 0); c[cord] = [.75, .7, .1]; w = np.linalg.norm(p - [0, .41, .125], axis=1) < .03; c[w] = [.9, .75, .1]; return c
def hand(p):
    d = su(el(p, (0, 0, 0), (.042, .014, .05)), ln(p, (0, 0, -.04), (0, .01, -.42), .026, .034), .03)
    for i, (x, l, a) in enumerate([(-.034, .13, -.22), (-.012, .165, -.05), (.012, .16, .06), (.034, .13, .2)]):
        k = np.array([x * 1.05, .0, .04]); m = k + np.array([np.sin(a), .025, np.cos(a)]) * l * .55; e = m + np.array([np.sin(a), -.38, np.cos(a) * .8]) * l * .6; d = su(d, ln(p, k, m, .0105, .0085), .012); d = su(d, ln(p, m, e, .0085, .0048), .008)
    d = su(d, ln(p, (-.038, 0, -.01), (-.085, -.01, .05), .012, .008), .014); d = su(d, ln(p, (-.085, -.01, .05), (-.09, -.05, .095), .008, .003), .008); return d + noise(p, 70) * .0008
def ncol(p): c = np.tile([.6, .66, .64], (len(p), 1)) * (.85 + .15 * noise(p, 40, 4))[:, None]; t = np.clip((p[:, 2] - .12) * 9, 0, 1)[:, None]; return c * (1 - t * .8) + np.array([.07, .08, .1]) * t * .8
def mesh(f, col, lo, hi, n):
    lo, hi = np.array(lo, float), np.array(hi, float); st = (hi - lo).max() / n; g = [np.arange(lo[i], hi[i], st) for i in range(3)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = f(P); V, F, _, _ = marching_cubes(D, 0, spacing=(st,) * 3); V = V + lo; e = st * .5
    G = np.stack([f(V + np.eye(3)[i] * e) - f(V - np.eye(3)[i] * e) for i in range(3)], -1); G /= np.linalg.norm(G, axis=1, keepdims=True); ao = 0
    for k, h in enumerate((.01, .025, .055)): ao = ao + np.clip(f(V + G * h) / h, 0, 1) / 3
    # merge very small triangles by snapping
    q = np.round((V - lo) / (hi - lo) * 65535).clip(0, 65535).astype(np.uint16); C = np.clip(col(V) * (.25 + .75 * ao[:, None]), 0, 1); b = lambda a: base64.b64encode(a.tobytes()).decode(); print(len(V), len(F)); return dict(lo=lo.tolist(), hi=hi.tolist(), p=b(q), n=b((G * 127).astype(np.int8)), c=b((C ** .5 * 255).astype(np.uint8)), i=b(F.astype(np.uint16) if len(V) < 65535 else F.astype(np.uint32)))
R = dict(head=mesh(lambda p: head(p, 0), lambda p: hcol(p, 0), (-.16, -.32, -.18), (.16, .24, .18), 100), scream=mesh(lambda p: head(p, 1), lambda p: hcol(p, 1), (-.16, -.36, -.18), (.16, .24, .18), 105), body=mesh(body, bcol, (-.45, -.62, -.22), (.45, .86, .78), 120), swim=mesh(swim, scol, (-.62, -2.28, -.5), (.62, -.2, .82), 150), hand=mesh(hand, ncol, (-.16, -.2, -.45), (.16, .08, .36), 150))
json.dump(R, open('public/guard.json', 'w'))
