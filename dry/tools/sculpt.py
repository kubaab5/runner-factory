# The Deep One (head, jaw, claw, body tube) and the player, as distance fields turned into meshes. Writes public/bodies.json
import numpy as np, json, base64, sys
from skimage.measure import marching_cubes
def ln(p, a, b, r0, r1):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
def el(p, c, r): q = (p - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)
def noise(p, f, s=3):
    r = np.random.RandomState(s); v = 0
    for i in range(6): d = r.normal(size=3); d /= np.linalg.norm(d); v = v + np.sin((p @ d) * f * (1 + i * .37) + r.rand() * 9)
    return v / 6
def hsh(i): return (np.sin(i * 12.9898 + 4.1) * 43758.5453) % 1
# ---- head: a long wedge skull, looks along +z. Eyes are listed so the game can light them
from scipy.interpolate import PchipInterpolator as PI
EYES = [(.262, .178, .235, .062), (.372, .150, .03, .036), (.415, .10, -.10, .026)]
Zs = [-1.05, -.62, -.25, .05, .35, .7, 1.05, 1.25, 1.38]
W_, H_, Y_ = PI(Zs, [.36, .47, .46, .35, .245, .19, .18, .155, .05]), PI(Zs, [.34, .33, .27, .20, .14, .105, .10, .085, .03]), PI(Zs, [.08, .12, .13, .10, .06, .035, .03, .0, -.03])
def wedge(p, w, h, y, z0, z1, e=2.7):
    z = np.clip(p[..., 2], z0, z1); a, b = w(z), h(z); k = (np.abs(p[..., 0] / a) ** e + np.abs((p[..., 1] - y(z)) / b) ** e) ** (1 / e); return (k - 1) * np.minimum(a, b) * .85 + np.abs(p[..., 2] - z)
def teeth(p, up):
    d = np.full(p.shape[:-1], 9.)
    for s in (-1, 1):
        for i in range(17):
            t = i / 16; z = 1.31 - t * 1.32; h = hsh(i * 3 + up * 7 + s * 5); l = (.10 + .20 * h * h) * (1.15 - .55 * t)
            if up:
                if i in (1, 5): l = .33 - i * .012
                x = float(W_(z)) * .86; a, b = (s * x, -.02, z), (s * (x + .015), -.06 - l, z - .05 * h - .02)
            else:
                z -= .035; big = i in (2, 4); l = (.40 - i * .02) if big else l * .85; x = float(W_(z)) * (1.04 if big else .74); a, b = (s * x, -.17, z), (s * (x + (.05 if big else .01)), -.13 + l, z - (.10 if big else .03))
            m = tuple((np.array(a) + b) / 2 + [s * .006, 0, .022]); r = .021 + .05 * l * .5; d = np.minimum(d, np.minimum(ln(p, a, m, r, r * .62), ln(p, m, b, r * .62, .002)))
    return d
def head(p):
    d = wedge(p, W_, H_, Y_, -1.05, 1.38)
    for s in (-1, 1):
        d = su(d, ln(p, (s * .085, .185, .56), (s * .30, .285, .10), .040, .072), .05); d = su(d, ln(p, (s * .30, .285, .10), (s * .46, .33, -.35), .072, .06), .05) # brow: low in the middle, angry
        d = su(d, ln(p, (s * .19, .01, .62), (s * .43, .0, .02), .035, .075), .05); d = su(d, ln(p, (s * .43, .0, .02), (s * .54, -.10, -.42), .075, .09), .06) # cheek
        for (a, b, c, r) in (((.27, .38, -.30), (.42, .60, -.72), (.40, .74, -1.18), .075), ((.42, .27, -.42), (.66, .36, -.82), (.72, .42, -1.20), .06), ((.52, .0, -.42), (.74, -.04, -.74), (.80, -.10, -1.02), .05), ((.50, -.16, -.40), (.66, -.30, -.66), (.70, -.42, -.88), .042)):
            a, b, c = [np.array(v) * [s, 1, 1] for v in (a, b, c)]; d = su(d, ln(p, a, b, r, r * .62), .06); d = su(d, ln(p, b, c, r * .62, .004), .02)
        for (x, y, z, r) in EYES: d = ss(d, el(p, (s * (x + .03), y, z + .03), (r * 1.35, r * 1.0, r * 1.45)), .025)
        for g in range(4): z = -.55 - g * .11; d = ss(d, ln(p, (s * .50, .20, z), (s * .47, -.14, z + .07), .018, .010), .03)
        d = ss(d, ln(p, (s * .055, .105, 1.18), (s * .10, .10, 1.09), .016, .010), .015)
        for i in range(7): z = 1.1 - i * .11; d = su(d, el(p, (s * (float(W_(z)) * .55), float(Y_(z) + H_(z)) * .95, z), (.022, .018, .035)), .03)
    for i in range(10): z = .62 - i * .17; y = float(Y_(z) + H_(z)); d = su(d, ln(p, (0, y - .02, z), (0, y + .05 + .012 * i, z - .11), .030, .005), .04)
    d = ss(d, el(p, (0, -.17, .42), (.185, .14, .92)), .04);
    d = d + noise(p, 9) * .010 + noise(p, 26, 5) * .008 + noise(p, 62, 6) * .0035 + np.abs(noise(p, 40, 9)) * .010; return np.minimum(d, teeth(p, 1))
Wj, Hj, Yj = PI(Zs, [.40, .44, .42, .32, .22, .165, .155, .135, .04]), PI(Zs, [.10, .12, .12, .10, .075, .06, .062, .06, .02]), PI(Zs, [-.10, -.13, -.18, -.20, -.205, -.20, -.195, -.18, -.16])
def jaw(p):
    # hinge at (0,-.10,-.35)
    d = wedge(p, Wj, Hj, Yj, -.55, 1.33)
    for s in (-1, 1):
        d = su(d, ln(p, (s * .44, -.10, -.42), (s * .20, -.21, .62), .085, .05), .05)
        for i in range(6): z = .95 - i * .24; x = float(Wj(z)); d = su(d, ln(p, (s * x * .7, -.24, z), (s * x * 1.0, -.36 - .02 * i, z - .16), .028, .003), .04)
    d = ss(d, el(p, (0, -.11, .40), (.15, .085, .88)), .03); d = su(d, ln(p, (0, -.20, .1), (0, -.165, .85), .055, .03), .03) # tongue
    d = d + noise(p, 11, 8) * .008 + noise(p, 30, 5) * .007 + noise(p, 62, 6) * .003; return np.minimum(d, teeth(p, 0))
SK = np.array([.030, .040, .038]); BE = np.array([.13, .125, .095])
def skin(p, tf):
    m = .5 + .5 * noise(p, 6, 11); n = .5 + .5 * noise(p, 24, 12); under = np.clip((-p[:, 1] - .10) * 5, 0, 1); c = SK[None] * (.45 + 1.1 * m)[:, None]; c = c * (1 - under[:, None] * .7) + BE * (.5 + .5 * n)[:, None] * under[:, None] * .7
    v = np.clip((noise(p, 34, 21) - .42) * 5, 0, 1)[:, None]; c = c * (1 - v * .5) + np.array([.13, .12, .09]) * v * .5; t = np.clip((.010 - tf) / .008, 0, 1)[:, None]; return c * (1 - t) + np.array([.42, .36, .21]) * t
def hcol(p):
    c = skin(p, teeth(p, 1)); inn = np.clip(1.2 - np.linalg.norm((p - [0, -.17, .42]) / [.215, .17, .95], axis=1), 0, .2)[:, None] * 5; tt = teeth(p, 1) < .012; c = np.where((inn > 0) & ~tt[:, None], c * (1 - inn) + np.array([.17, .012, .014]) * inn, c)
    for s in (-1, 1):
        for (x, y, z, r) in EYES: e = np.clip(1.5 - np.linalg.norm(p - [s * (x + .02), y, z], axis=1) / (r * 1.5), 0, 1)[:, None]; c = c * (1 - e * .9)
    return c
def jcol(p): c = skin(p, teeth(p, 0)); inn = np.clip(1.25 - np.linalg.norm((p - [0, -.12, .40]) / [.185, .11, .92], axis=1), 0, .2)[:, None] * 5; tt = (teeth(p, 0) < .012)[:, None]; return np.where(tt, c, c * (1 - inn) + np.array([.16, .012, .014]) * inn)
def claw(p):
    d = su(ln(p, (0, 0, 0), (.95, .10, .25), .20, .13), ln(p, (.95, .10, .25), (1.35, -.35, 1.15), .13, .09), .12); d = su(d, el(p, (1.38, -.40, 1.25), (.15, .10, .20)), .08)
    for i, a in enumerate((-.6, -.2, .2, .55)): k = np.array([1.38 + np.sin(a) * .12, -.42, 1.35]); m = k + np.array([np.sin(a) * .34, .06, np.cos(a) * .36]); e = m + np.array([np.sin(a) * .20, -.32, np.cos(a) * .22]); d = su(d, ln(p, k, m, .055, .04), .05); d = su(d, ln(p, m, e, .04, .006), .03)
    for i in range(5): d = su(d, ln(p, (.2 + i * .17, .14, .06 + i * .04), (.12 + i * .17, .42 - i * .03, -.06 + i * .04), .035, .004), .05)
    return d + noise(p, 9) * .012 + noise(p, 28, 5) * .005
def ccol(p): return skin(p + [0, .25, 0], np.full(len(p), 1.))
# ---- the player: A-pose, feet at 0, looks along +z
BO = dict(hips=(0, .98, 0), spine=(0, 1.12, 0), chest=(0, 1.30, 0), head=(0, 1.52, .01), uaL=(.19, 1.42, 0), faL=(.40, 1.20, 0), haL=(.57, 1.01, .02), uaR=(-.19, 1.42, 0), faR=(-.40, 1.20, 0), haR=(-.57, 1.01, .02), thL=(.10, .93, 0), shL=(.115, .51, .01), ftL=(.12, .09, -.01), thR=(-.10, .93, 0), shR=(-.115, .51, .01), ftR=(-.12, .09, -.01))
BN = list(BO); PAR = dict(hips=None, spine='hips', chest='spine', head='chest', uaL='chest', faL='uaL', haL='faL', uaR='chest', faR='uaR', haR='faR', thL='hips', shL='thL', ftL='shL', thR='hips', shR='thR', ftR='shR')
def bx(p, c, h, r): q = np.abs(p - np.array(c)) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def pack(p): d = su(bx(p, (0, 1.265, -.185), (.135, .175, .072), .035), bx(p, (0, 1.20, -.262), (.095, .085, .03), .02), .012); d = np.minimum(d, ln(p, (-.155, 1.475, -.18), (.155, 1.475, -.18), .052, .052)); return np.minimum(d, np.minimum(ln(p, (.145, 1.13, -.18), (.165, 1.27, -.17), .035, .035), ln(p, (-.07, 1.385, -.262), (-.07, 1.13, -.292), .010, .010)))
def mask(p):
    d = el(p, (0, 1.612, .078), (.064, .088, .062)); d = su(d, ln(p, (0, 1.578, .12), (0, 1.560, .165), .032, .030), .012); d = np.minimum(d, ln(p, (0, 1.556, .163), (0, 1.548, .192), .038, .038))
    for s in (-1, 1): d = su(d, ln(p, (s * .034, 1.648, .115), (s * .040, 1.650, .140), .029, .027), .006)
    return d
def parts(p):
    P = {}; P['hips'] = su(el(p, (0, .97, 0), (.165, .13, .13)), ln(p * [1, 1, 1.25], (0, .90, 0), (0, 1.05, 0), .172, .150), .03); P['spine'] = ln(p * [1, 1, 1.15], (0, 1.05, 0), (0, 1.18, .005), .150, .155); P['chest'] = su(el(p, (0, 1.30, .0), (.19, .165, .13)), ln(p, (-.14, 1.41, 0), (.14, 1.41, 0), .078, .078), .05)
    for s in (-1, 1): P['chest'] = np.minimum(P['chest'], bx(p, (s * .072, 1.285, .118), (.060, .125, .034), .024)) # float panels of the vest
    P['chest'] = np.minimum(P['chest'], pack(p)); neck = ln(p, (0, 1.46, -.005), (0, 1.55, .0), .075, .07)
    h = su(el(p, (0, 1.635, .015), (.080, .108, .094)), ln(p, (0, 1.48, -.005), (0, 1.58, .0), .055, .055), .03); sh = su(el(p, (0, 1.645, -.012), (.106, .132, .120)), ln(p, (0, 1.72, -.03), (0, 1.70, -.135), .055, .020), .05); hood = ss(sh, el(p, (0, 1.625, .115), (.070, .100, .10)), .015); hood = su(hood, ln(p, (-.075, 1.70, .062), (.075, 1.70, .062), .016, .016), .02); lamp = np.minimum(bx(p, (0, 1.722, .098), (.026, .018, .016), .008), np.abs(el(p, (0, 1.70, -.012), (.112, .140, .126))) + np.abs(p[..., 1] - 1.70 - p[..., 2] * .1) * .9 - .010)
    P['head'] = np.minimum(np.minimum(su(h, el(p, (0, 1.60, .104), (.013, .019, .018)), .012), su(hood, neck, .04)), np.minimum(lamp, mask(p)))
    for s, k in ((1, 'L'), (-1, 'R')):
        w = .006 * np.sin((p[..., 1] + s * p[..., 0]) * 95) ; P['ua' + k] = ln(p, (s * .18, 1.42, 0), (s * .40, 1.20, 0), .074, .060); P['fa' + k] = su(ln(p, (s * .40, 1.20, 0), (s * .56, 1.03, .015), .060, .046), ln(p, (s * .54, 1.055, .013), (s * .565, 1.025, .016), .052, .050), .01); g = el(p, (s * .605, .965, .03), (.037, .054, .044)); g = su(g, ln(p, (s * .60, .985, .06), (s * .59, .955, .095), .015, .012), .015); P['ha' + k] = su(g, ln(p, (s * .615, .94, .03), (s * .635, .885, .035), .029, .018), .02)
        P['th' + k] = su(ln(p, (s * .095, .93, 0), (s * .115, .51, .01), .098, .070), bx(p, (s * .185, .72, .0), (.022, .075, .055), .015), .012); P['sh' + k] = ln(p, (s * .115, .51, .01), (s * .12, .16, -.01), .070, .066); f = su(ln(p, (s * .12, .075, -.03), (s * .125, .055, .155), .062, .054), ln(p, (s * .12, .09, -.01), (s * .12, .25, -.01), .066, .072), .02); f = np.minimum(f, bx(p, (s * .1225, .018, .06), (.062, .020, .155), .015)); P['ft' + k] = np.maximum(f, -(p[..., 1] - .002))
    return P
def man(p):
    P = parts(p); d = P['hips']
    for k in BN[1:]: d = su(d, P[k], .035 if k not in ('head',) else .02)
    fold = noise(p * [.7, 1.6, .7], 30, 14); hd = np.clip((p[..., 1] - 1.52) * 20, 0, 1); return d + (np.abs(fold) * .009 - .003) * (1 - hd * .8) + noise(p, 80, 5) * .0012
def mcol(p):
    P = parts(p); a = np.stack([P[k] for k in BN], -1); b = np.argmin(a, -1); c = np.tile([.034, .044, .050], (len(p), 1)); nm = np.array(BN)[b]; sk = ((nm == 'head') & (p[:, 2] > .035) & (np.abs(p[:, 0]) < .075) & (np.abs(p[:, 1] - 1.635) < .10) & (el(p, (0, 1.64, .015), (.088, .115, .10)) < .012)); c[sk] = [.42, .30, .23]
    mk = mask(p) < .006; c[mk] = [.022, .024, .022]; gg = mk & (p[:, 1] > 1.62) & (p[:, 2] > .137); c[gg] = [.16, .20, .19]
    leg = np.isin(nm, ['thL', 'thR', 'shL', 'shR', 'hips']); c[leg] = [.050, .046, .038]; bt = np.isin(nm, ['ftL', 'ftR']); c[bt] = [.03, .028, .026]; hd = np.isin(nm, ['haL', 'haR']); c[hd] = [.05, .045, .04]
    vest = np.isin(nm, ['chest', 'spine']) & (p[:, 1] > 1.12) & (p[:, 1] < 1.44) & (np.abs(p[:, 0]) < .20); c[vest] = [.42, .10, .016]; st = vest & (np.abs(p[:, 1] - 1.20) < .017); c[st] = [.62, .64, .60]; zp = vest & (np.abs(p[:, 0]) < .010) & (p[:, 2] > 0); c[zp] = [.06, .06, .06]; pk = vest & (p[:, 2] < -.105); c[pk] = [.055, .060, .038]; pd = pack(p) < .012; c[pd] = [.060, .064, .040]; ro = pd & (p[:, 1] > 1.42); c[ro] = [.10, .075, .05]; sr = pd & (np.abs(np.abs(p[:, 0]) - .07) < .012) & (p[:, 2] < -.2); c[sr] = [.02, .02, .02]; lm = (np.linalg.norm(p - [0, 1.722, .115], axis=1) < .022); c[lm] = [.9, .9, .8]
    for s in (-1, 1): pass
    return c * (.8 + .25 * noise(p, 22, 7))[:, None]
def mw(V):
    P = parts(V); D = np.stack([P[k] for k in BN], -1); w = np.exp(-np.maximum(D, -.02) / .028); 
    # neighbours only: an arm must not pull the hip
    b = np.argmin(D, -1); ok = np.zeros_like(w, bool)
    for i, k in enumerate(BN):
        nb = [i] + [j for j, q in enumerate(BN) if PAR[q] == k or PAR[k] == q]; ok[np.ix_(b == i, nb)] = True
    w = np.where(ok, w, 0); o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); return o.astype(np.uint8), (ww * 255).astype(np.uint8)
def mesh(f, col, lo, hi, n, extra=None, aos=(.02, .05, .11)):
    lo, hi = np.array(lo, float), np.array(hi, float); st = (hi - lo).max() / n; g = [np.arange(lo[i], hi[i], st) for i in range(3)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = f(P); V, F, _, _ = marching_cubes(D, 0, spacing=(st,) * 3); V = V + lo; e = st * .5
    G = np.stack([f(V + np.eye(3)[i] * e) - f(V - np.eye(3)[i] * e) for i in range(3)], -1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); ao = 0
    for h in aos: ao = ao + np.clip(f(V + G * h) / h, 0, 1) / len(aos)
    q = np.round((V - lo) / (hi - lo) * 65535).clip(0, 65535).astype(np.uint16); C = np.clip(col(V) * (.22 + .78 * ao[:, None]), 0, 1); b = lambda a: base64.b64encode(a.tobytes()).decode(); print(len(V), len(F)); r = dict(lo=lo.tolist(), hi=hi.tolist(), p=b(q), n=b((G * 127).astype(np.int8)), c=b((C ** .5 * 255).astype(np.uint8)), i=b(F.astype(np.uint16) if len(V) < 65535 else F.astype(np.uint32)))
    if extra: j, w = extra(V); r.update(j=b(j), w=b(w))
    return r
R = dict(head=mesh(head, hcol, (-.86, -.50, -1.3), (.86, .82, 1.45), 132), jaw=mesh(jaw, jcol, (-.6, -.56, -.65), (.6, .34, 1.42), 112), claw=mesh(claw, ccol, (-.3, -.85, -.35), (2.0, .6, 2.05), 110), man=mesh(man, mcol, (-.72, -.02, -.33), (.72, 1.82, .25), 170, mw, (.012, .03, .06)), bones=[[k, PAR[k], BO[k]] for k in BN], eyes=EYES)
json.dump(R, open('public/bodies.json', 'w'))
