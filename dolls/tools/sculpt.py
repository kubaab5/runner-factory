# The doll (rigid parts on bones, two heads) and the player, as distance fields turned into meshes → public/bodies.json. python3 tools/sculpt.py [doll|man]
import numpy as np, json, base64, sys, os
from skimage.measure import marching_cubes
from fast_simplification import simplify # pip install fast-simplification
def ln(p, a, b, r0, r1):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
def el(p, c, r): q = (p - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)
def bx(p, c, h, r): q = np.abs(p - np.array(c)) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def noise(p, f, s=3):
    r = np.random.RandomState(s); v = 0
    for i in range(6): d = r.normal(size=3); d /= np.linalg.norm(d); v = v + np.sin((p @ d) * f * (1 + i * .37) + r.rand() * 9)
    return v / 6
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def raw(f, col, lo, hi, st, aos=(.008, .02, .05), cut=.70):
    lo, hi = np.array(lo, float), np.array(hi, float); g = [np.arange(lo[i], hi[i], st) for i in range(3)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1); V, F, _, _ = marching_cubes(f(P), 0, spacing=(st,) * 3); V = V + lo; e = st * .5
    V, F = simplify(V.astype(np.float32), F.astype(np.int32), cut); V = V.astype(float)
    G = np.stack([f(V + np.eye(3)[i] * e) - f(V - np.eye(3)[i] * e) for i in range(3)], -1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); ao = sum(np.clip(f(V + G * h) / h, 0, 1) for h in aos) / len(aos)
    return V, F, G, np.clip(col(V) * (.25 + .75 * ao[:, None]), 0, 1)
def pack(V, F, G, C, j=None, w=None):
    lo, hi = V.min(0) - .001, V.max(0) + .001; q = np.round((V - lo) / (hi - lo) * 65535).clip(0, 65535).astype(np.uint16); r = dict(lo=lo.tolist(), hi=hi.tolist(), p=b64(q), n=b64((G * 127).astype(np.int8)), c=b64((C ** .5 * 255).astype(np.uint8)), i=b64(F.astype(np.uint16) if len(V) < 65535 else F.astype(np.uint32))); print(len(V), len(F))
    if j is not None: r.update(j=b64(j.astype(np.uint8)), w=b64(w.astype(np.uint8)))
    return r
# ---------------- the doll: porcelain over wood, arms at the sides, looks along +z, 1.80 m
DB = dict(hips=(None, (0, .97, 0)), chest=('hips', (0, 1.115, 0)), head=('chest', (0, 1.475, -.005)))
for s, k in ((1, 'L'), (-1, 'R')):
    DB['ua' + k] = ('chest', (s * .185, 1.395, 0)); DB['fa' + k] = ('ua' + k, (s * .205, 1.105, 0)); DB['ha' + k] = ('fa' + k, (s * .215, .845, .012))
    DB['th' + k] = ('hips', (s * .092, .915, 0)); DB['sh' + k] = ('th' + k, (s * .098, .505, .004)); DB['ft' + k] = ('sh' + k, (s * .10, .095, -.006))
POR, WOOD, BLK = np.array([.54, .47, .37]), np.array([.17, .085, .035]), np.array([.012, .010, .010])
def crack(p, f, s, w): return np.clip(1 - np.abs(noise(p + .02 * np.stack([noise(p, 40, 91), noise(p, 40, 92), noise(p, 40, 93)], -1), f, s)) / w, 0, 1) * np.clip(noise(p, 6, s + 50) * 5 + .2, 0, 1)
def porc(p):
    a = .5 + .5 * noise(p, 9, 11); b = .5 + .5 * noise(p, 28, 12); c = POR * (.80 + .30 * b)[:, None]; g = np.clip((a - .50) * 3.2, 0, 1)[:, None] * .60; c = c * (1 - g) + np.array([.15, .095, .05]) * g
    k = crack(p, 16, 21, .05)[:, None]; c = c * (1 - k * .93) + BLK * k * .93; ch = np.clip((noise(p, 21, 33) - .52) * 14, 0, 1)[:, None]; return c * (1 - ch) + WOOD * (.6 + .7 * b[:, None]) * ch
def wood(p): return WOOD * (.55 + .7 * (.5 + .5 * noise(p * [1, .15, 1], 120, 5)))[:, None]
def grin(p): x = p[..., 0]; y = p[..., 1] - 1.560 - x * x * 8.0; return np.maximum(np.maximum(np.abs(y) - .0135 * np.sqrt(np.clip(1 - (x / .062) ** 2, 0, 1)), np.abs(x) - .061), -p[..., 2] + .02)
def headf(p, two=False):
    d = su(el(p, (0, 1.650, -.012), (.080, .098, .100)), el(p, (0, 1.590, .022), (.060, .088, .066)), .05); d = su(d, el(p, (0, 1.525, .050), (.026, .022, .026)), .03)
    for s in (-1, 1):
        d = su(d, el(p, (s * .040, 1.592, .054), (.026, .022, .024)), .03); d = su(d, ln(p, (s * .014, 1.672, .078), (s * .052, 1.668, .058), .012, .010), .02); d = ss(d, el(p, (s * .032, 1.637, .098), (.0205, .0165, .030)), .010)
        d = su(d, ss(el(p, (s * .082, 1.625, -.012), (.010, .030, .020)), el(p, (s * .092, 1.625, -.006), (.007, .020, .012)), .006), .008)
    d = su(d, ln(p, (0, 1.655, .082), (0, 1.603, .102), .008, .012), .014)
    if two: # the face is broken in: nothing inside
        hole = el(p, (.030, 1.665, .095), (.062, .066, .080)) + noise(p, 70, 8) * .007 + noise(p, 28, 9) * .010; shell = np.maximum(d, -(d + .007)); d = np.maximum(shell, -hole)
    else: d = np.maximum(d, -np.maximum(grin(p), -(d + .012)))
    d = np.minimum(d, ln(p, (0, 1.47, -.012), (0, 1.555, -.008), .040, .036)); d = np.minimum(d, ln(p, (-.0, 1.473, -.008), (0, 1.477, -.008), .047, .047)); return d + noise(p, 60, 4) * .0006
def headc(two):
    def f(p):
        c = porc(p); y = p[:, 1]; hair = np.clip((el(p, (0, 1.700, -.045), (.098, .090, .105)) * -60) + noise(p * [1, .25, 1], 160, 6) * .7, 0, 1)[:, None]*0; c = c * (1 - hair) + BLK * hair
        for s in (-1, 1): q = np.linalg.norm((p - [s * .032, 1.637, .075]) / [.025, .021, .03], axis=1); e = np.clip((1.25 - q) * 4, 0, 1)[:, None]; c = c * (1 - e) + BLK * .5 * e; t = (np.clip(1 - np.abs(p[:, 0] - s * .033 - .004 * np.sin(y * 90)) / .0055, 0, 1) * np.clip((1.632 - y) * 60, 0, 1) * np.clip((y - 1.545) * 14, 0, 1) * (p[:, 2] > .03))[:, None] * .85; c = c * (1 - t) + BLK * t
        if two: h = np.clip(-(el(p, (.030, 1.665, .095), (.066, .070, .084)) + noise(p, 70, 8) * .007 + noise(p, 28, 9) * .010) * 220, 0, 1)[:, None]; ins = (el(p, (0, 1.65, -.012), (.077, .095, .095)) < 0)[:, None]; c = np.where(ins & (y > 1.56)[:, None], BLK * .6, c)
        else:
            g = grin(p); m = np.clip(1 - g / .003, 0, 1)[:, None] * (p[:, 2] > .02)[:, None]; tooth = (np.abs(np.sin(np.arcsin(np.clip(p[:, 0] / .066, -1, 1)) * 13)) > .30)[:, None]; c = c * (1 - m) + np.where(tooth, np.array([.50, .43, .28]), BLK) * m * .8; r = np.clip(1 - g / .010, 0, 1)[:, None] * (p[:, 2] > .02)[:, None] * (1 - m) * .6; c = c * (1 - r) + np.array([.13, .012, .010]) * r
        n = (y < 1.525)[:, None]; return np.where(n, wood(p), c)
    return f
def chestf(p):
    d = su(ln(p * [1, 1, 1.32], (0, 1.17, 0), (0, 1.30, 0), .100, .138), ln(p * [1, 1, 1.25], (-.105, 1.375, -.004), (.105, 1.375, -.004), .062, .062), .06); 
    for s in (-1, 1): d = su(d, el(p, (s * .062, 1.300, .070), (.056, .052, .045)), .03)
    d = np.maximum(d, -(p[..., 1] - 1.135)); return np.minimum(d, el(p, (0, 1.118, 0), (.085, .060, .070)))
def chestc(p):
    c = porc(p); y = p[:, 1]; cor = (y > 1.13) & (y < 1.335 + .02 * np.cos(p[:, 0] * 30)); b = .5 + .5 * noise(p, 60, 7); c[cor] = (np.array([.030, .026, .026]) * (.6 + b[:, None]))[cor]; rib = cor & (np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2]) * 7)) > .985); c[rib] = [.07, .06, .05]
    lace = cor & (np.abs(p[:, 0]) < .030) & (np.abs(np.abs(p[:, 0]) - np.abs(((y * 26) % 1) - .5) * .056) < .0045); c[lace] = [.34, .012, .010]; w = y < 1.13; c[w] = wood(p)[w]; return c
def hipf(p):
    d = su(el(p, (0, .985, -.005), (.138, .095, .098)), el(p, (0, .935, -.015), (.140, .070, .098)), .04)
    for s in (-1, 1): d = su(d, el(p, (s * .058, .925, -.050), (.070, .068, .062)), .03); d = np.maximum(d, -el(p, (s * .096, .878, .0), (.080, .046, .09)))
    return d
def limb(a, b, r0, r1, belly=0, by=.35, bz=0, ball=.0):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); A, B = a + u * ball * .75, b - u * ball * .55; m = a + (b - a) * by + [0, 0, bz]
    def f(p):
        d = ln(p, A, B, r0, r1)
        if belly: d = su(d, el(p, m, (belly, L * .28, belly)), .03)
        t = (p - a) @ u; d = np.maximum(d, np.maximum(ball * .55 - t, t - (L - ball * .45))); return np.minimum(d, np.linalg.norm(p - a, axis=-1) - ball)
    return f
def limbc(a, ball):
    def f(p): c = porc(p); w = np.linalg.norm(p - np.array(a), axis=1) < ball + .0012; c[w] = wood(p)[w]; return c
    return f
def handf(s):
    x = s * .215; W = np.array([x, .845, .012])
    def f(p):
        d = np.linalg.norm(p - W, axis=-1) - .024; d = np.minimum(d, su(el(p, (x + s * .002, .775, .018), (.017, .052, .036)), ln(p, (x, .82, .012), (x, .80, .014), .018, .020), .02))
        for i, (z, l) in enumerate(((.046, .085), (.026, .100), (.004, .096), (-.015, .078))):
            a = np.array([x + s * .003, .735 - (.004 if i in (0, 3) else 0), z]); m = a + [-s * .004, -l * .48, (z - .015) * .25]; e = m + [-s * .020, -l * .50, (z - .015) * .15]; n = e + [-s * .010, -.020, 0]
            d = np.minimum(d, np.minimum(np.minimum(ln(p, a, m, .0088, .0075), ln(p, m, e, .0078, .0052)), ln(p, e, n, .0048, .0015))); d = np.minimum(d, np.linalg.norm(p - m, axis=-1) - .0092)
        a = np.array([x, .795, .045]); m = a + [-s * .010, -.034, .028]; e = m + [-s * .010, -.036, .006]; return np.minimum(d, np.minimum(ln(p, a, m, .010, .0085), ln(p, m, e, .0085, .0045)))
    return f
def footf(s):
    c = s * .10
    def f(p): d = np.linalg.norm(p - np.array([c, .095, -.006]), axis=-1) - .034; g = su(ln(p, (c, .046, -.035), (c + s * .004, .030, .105), .036, .026), ln(p, (c, .06, -.02), (c, .085, -.008), .032, .030), .03); g = su(g, el(p, (c + s * .006, .020, .135), (.038, .017, .035)), .02); return np.maximum(np.minimum(d, g), -(p[..., 1] - .001))
    return f
def doll():
    BN = list(DB); out = []
    def part(k, f, col, r, st=.0062): c = np.array(DB[k][1]); out.append((k, raw(f, col, c + r[0], c + r[1], st)))
    part('hips', hipf, porc, ((-.17, -.16, -.15), (.17, .13, .13)), .0085); part('chest', chestf, chestc, ((-.20, -.08, -.14), (.20, .35, .15)), .0068)
    for s, k in ((1, 'L'), (-1, 'R')):
        P = {q: np.array(v[1]) for q, v in DB.items()}
        for a, b, r0, r1, bl, by, bz, ba in (('ua', 'fa', .037, .031, .040, .35, 0, .041), ('fa', 'ha', .031, .021, .035, .28, 0, .031), ('th', 'sh', .064, .042, .070, .30, .006, .060), ('sh', 'ft', .044, .025, .052, .28, -.014, .043)):
            A, B = P[a + k], P[b + k]; f = limb(A, B, r0, r1, bl, by, bz, ba); lo = np.minimum(A, B) - .085; hi = np.maximum(A, B) + .085; out.append((a + k, raw(f, limbc(A, ba), lo, hi, .0085 if a in ('th', 'sh') else .0068)))
        part('ha' + k, handf(s), limbc(P['ha' + k], .024), ((-.06, -.25, -.06), (.06, .035, .09)), .0036); part('ft' + k, footf(s), limbc(P['ft' + k], .034), ((-.06, -.1, -.09), (.06, .05, .19)), .0065)
    def join(L):
        V, F, G, C, J, n = [], [], [], [], [], 0
        for k, (v, f, g, c) in L: V.append(v); F.append(f + n); G.append(g); C.append(c); J.append(np.full(len(v), BN.index(k))); n += len(v)
        J = np.concatenate(J); j = np.zeros((n, 4)); j[:, 0] = J; w = np.zeros((n, 4)); w[:, 0] = 255; return pack(np.concatenate(V), np.concatenate(F), np.concatenate(G), np.concatenate(C), j, w)
    H = [raw(lambda p, t=t: headf(p, t), headc(t), (-.11, 1.41, -.13), (.11, 1.77, .14), .0034, (.004, .012, .03), .45) for t in (False, True)]
    return dict(doll=join(out + [('head', H[0])]), doll2=join(out + [('head', H[1])]), dbones=[[k, v[0], v[1]] for k, v in DB.items()])
# ---------------- the player: A-pose, parka with a fur hood down, a hat, a torch in the right hand
BO = dict(hips=(0, .98, 0), spine=(0, 1.12, 0), chest=(0, 1.30, 0), head=(0, 1.52, .01), uaL=(.19, 1.42, 0), faL=(.40, 1.20, 0), haL=(.57, 1.01, .02), uaR=(-.19, 1.42, 0), faR=(-.40, 1.20, 0), haR=(-.57, 1.01, .02), thL=(.10, .93, 0), shL=(.115, .51, .01), ftL=(.12, .09, -.01), thR=(-.10, .93, 0), shR=(-.115, .51, .01), ftR=(-.12, .09, -.01))
BN = list(BO); PAR = dict(hips=None, spine='hips', chest='spine', head='chest', uaL='chest', faL='uaL', haL='faL', uaR='chest', faR='uaR', haR='faR', thL='hips', shL='thL', ftL='shL', thR='hips', shR='thR', ftR='shR')
def ring(p, c, R, r, tilt):
    q = p - np.array(c); cs, sn = np.cos(tilt), np.sin(tilt); y = q[..., 1] * cs - q[..., 2] * sn; z = q[..., 1] * sn + q[..., 2] * cs; a = np.sqrt((q[..., 0] / R[0]) ** 2 + (z / R[1]) ** 2); return np.sqrt(((a - 1) * min(R)) ** 2 + y ** 2) - r
def hood(p): return su(el(p, (0, 1.440, -.135), (.125, .085, .062)), ring(p, (0, 1.495, -.045), (.118, .100), .034, -.42), .04)
def fur(p): return ring(p, (0, 1.508, -.040), (.122, .106), .030, -.42) + noise(p, 95, 41) * .007 + noise(p, 190, 42) * .004
def hat(p): d = np.maximum(el(p, (0, 1.675, -.008), (.106, .118, .118)), -(p[..., 1] - 1.655 - p[..., 2] * .12)); d = su(d, np.maximum(el(p, (0, 1.672, -.008), (.113, .124, .125)), np.abs(p[..., 1] - 1.678 - p[..., 2] * .12) - .024), .006); return d
def hair(p): return su(el(p, (0, 1.605, -.045), (.098, .090, .080)), ln(p, (.0, 1.60, -.10), (.045, 1.50, -.105), .040, .026), .03) + noise(p * [1, .2, 1], 130, 45) * .004
def parts(p):
    P = {}; P['hips'] = su(np.maximum(ln(p * [1, 1, 1.15], (0, .84, 0), (0, 1.02, 0), .205, .172), .845 - p[..., 1]), su(ln(p * [1, 1, 1.2], (0, 1.0, 0), (0, 1.05, 0), .182, .168), el(p, (0, .97, 0), (.165, .13, .13)), .03), .01); P['spine'] = ln(p * [1, 1, 1.12], (0, 1.05, 0), (0, 1.18, .0), .166, .170); P['chest'] = su(el(p, (0, 1.30, .0), (.198, .170, .142)), ln(p, (-.14, 1.41, 0), (.14, 1.41, 0), .084, .084), .05); P['chest'] = np.minimum(su(P['chest'], hood(p), .02), fur(p))
    for s in (-1, 1): P['spine'] = np.minimum(P['spine'], bx(p, (s * .105, 1.02, .128), (.052, .058, .020), .012))
    h = su(el(p, (0, 1.635, .015), (.080, .108, .094)), ln(p, (0, 1.46, -.005), (0, 1.58, .0), .055, .055), .03); h = su(h, el(p, (0, 1.60, .104), (.013, .019, .018)), .012); P['head'] = np.minimum(np.minimum(h, hair(p)), hat(p))
    for s, k in ((1, 'L'), (-1, 'R')):
        P['ua' + k] = ln(p, (s * .18, 1.42, 0), (s * .40, 1.20, 0), .082, .068); P['fa' + k] = su(ln(p, (s * .40, 1.20, 0), (s * .56, 1.03, .015), .068, .054), ln(p, (s * .54, 1.055, .013), (s * .565, 1.025, .016), .058, .054), .01); g = el(p, (s * .605, .965, .03), (.037, .054, .044)); g = su(g, ln(p, (s * .60, .985, .06), (s * .59, .955, .095), .015, .012), .015); P['ha' + k] = su(g, ln(p, (s * .615, .94, .03), (s * .635, .885, .035), .029, .018), .02)
        P['th' + k] = ln(p, (s * .095, .93, 0), (s * .115, .51, .01), .096, .066); P['sh' + k] = ln(p, (s * .115, .51, .01), (s * .12, .16, -.01), .064, .058); f = su(ln(p, (s * .12, .075, -.03), (s * .125, .055, .155), .060, .052), ln(p, (s * .12, .09, -.01), (s * .12, .25, -.01), .066, .072), .02); f = np.minimum(f, bx(p, (s * .1225, .018, .06), (.060, .020, .155), .015)); P['ft' + k] = np.maximum(f, -(p[..., 1] - .002))
    return P
def man(p):
    P = parts(p); d = P['hips']
    for k in BN[1:]: d = su(d, P[k], .035 if k != 'head' else .012)
    q = np.clip((p[..., 1] - .93) * 12, 0, 1) * np.clip((1.40 - p[..., 1]) * 14, 0, 1) * (np.abs(p[..., 0]) < .24); quilt = np.abs(np.sin((p[..., 1] - .02) * 44)) ** .5 * .008 * q; fold = noise(p * [.7, 1.6, .7], 30, 14); hd = np.clip((p[..., 1] - 1.47) * 20, 0, 1); return d - quilt + (np.abs(fold) * .009 - .003) * (1 - hd) + noise(p, 80, 5) * .0012
def mcol(p):
    P = parts(p); a = np.stack([P[k] for k in BN], -1); b = np.argmin(a, -1); nm = np.array(BN)[b]; c = np.tile([.070, .085, .060], (len(p), 1)); y = p[:, 1]
    leg = np.isin(nm, ['thL', 'thR', 'shL', 'shR', 'hips']) & (y < .845 + .01 * np.sin(p[:, 0] * 40)); c[leg] = [.040, .048, .070]; bt = np.isin(nm, ['ftL', 'ftR']); c[bt] = [.075, .045, .025]; hd = np.isin(nm, ['haL', 'haR']); c[hd] = [.40, .27, .20]
    h = nm == 'head'; c[h] = [.40, .27, .20]; hh = h & (hair(p) < .006); c[hh] = [.060, .026, .012]; ht = h & (hat(p) < .008); c[ht] = np.where((np.sin(np.arctan2(p[:, 0], p[:, 2]) * 34) > 0)[:, None], [.30, .060, .030], [.22, .040, .022])[ht]
    fu = fur(p) < .010; c[fu] = [.34, .27, .18]; st = np.isin(nm, ['chest', 'spine', 'uaL', 'uaR']) & (np.abs(y - 1.235) < .018) & (np.abs(p[:, 0]) < .23) & ~fu; c[st] = [.62, .62, .55]; zp = np.isin(nm, ['chest', 'spine', 'hips']) & (np.abs(p[:, 0]) < .009) & (p[:, 2] > 0); c[zp] = [.25, .2, .1]
    return c * (.8 + .25 * noise(p, 22, 7))[:, None]
def mw(V):
    P = parts(V); D = np.stack([P[k] for k in BN], -1); w = np.exp(-np.maximum(D, -.02) / .028); b = np.argmin(D, -1); ok = np.zeros_like(w, bool)
    for i, k in enumerate(BN): nb = [i] + [j for j, q in enumerate(BN) if PAR[q] == k or PAR[k] == q]; ok[np.ix_(b == i, nb)] = True
    w = np.where(ok, w, 0); f = (fur(V) < .012) | (hood(V) < .004); w[f] = 0; w[f, BN.index('chest')] = 1; o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); return o, ww * 255
R = json.load(open('public/bodies.json')) if os.path.exists('public/bodies.json') else {}
if 'man' not in sys.argv: R.update(doll())
if 'doll' not in sys.argv: V, F, G, C = raw(man, mcol, (-.72, -.02, -.33), (.72, 1.83, .25), .0085, (.012, .03, .06), .5); j, w = mw(V); R.update(man=pack(V, F, G, C, j, w), bones=[[k, PAR[k], BO[k]] for k in BN])
json.dump(R, open('public/bodies.json', 'w'), separators=(',', ':'))
