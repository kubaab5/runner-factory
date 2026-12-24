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
# ---- the Drowned: a human face, far too large, screaming. Looks along +z. `w` says how much of a point moves with the jaw, hinge at (0,-.12,-.05)
EYES = [(.150, .030, .225, .055)]
def arc(t, a, b, z0): return np.array([a * np.sin(t), z0 + b * np.cos(t)])
def bite(p, up):
    """teeth of a corpse: thin, broken, crooked"""
    d = np.full(p.shape[:-1], 9.); n = 9
    for s in (-1, 1):
        for i in range(n):
            h, g = hsh(i * 3 + up * 7 + s * 5), hsh(i * 11 + up * 3 + s)
            if (i, s, up) in ((2, 1, 1), (6, -1, 1), (4, -1, 0), (7, 1, 0), (1, -1, 0)): continue
            t = s * (.085 + i * .165); x, z = arc(t, .142 if up else .122, .20 if up else .185, .152); l = (.092 if up else .080) * (.45 + .85 * h) * (1.15 if i < 3 else .85); w = .0205 if i == 0 and up else .0165
            c, sn = np.cos(t), np.sin(t); y0 = -.200 - .010 * i * .3 if up else -.590 + .012 * i * .4; dy = -1 if up else 1; q = p - np.array([x, y0, z]); u = q[..., 0] * c - q[..., 2] * sn; v = q[..., 0] * sn + q[..., 2] * c; y = q[..., 1] * dy; u = u - y * (g - .5) * .5; v = v - y * (h - .5) * .4; tp = 1 - .5 * np.clip(y / l, 0, 1) ** 2
            b = np.stack([np.abs(u) / tp - (w - .009), np.abs(y - l * .5) - (l * .5 - .009), np.abs(v) - .007], -1); d = np.minimum(d, (np.linalg.norm(np.maximum(b, 0), axis=-1) + np.minimum(b.max(-1), 0) - .009) * .8)
    return d
def rot(p): return np.clip((noise(p * [1, .7, 1], 7, 31) - .30) * 6, 0, 1) # where the skin is gone
def warp(p): # nothing on this face is level
    q = p.copy(); f = np.clip(p[..., 2] * 3 + .3, 0, 1); q[..., 0] = p[..., 0] * (1.10 + .05 * p[..., 1]) + .028 * f * np.sin(p[..., 1] * 3.1); q[..., 1] = p[..., 1] + .06 * p[..., 0] * f; return q
def gape(p): return su(el(p, (0, -.392, .40), (.128, .232, .36)), np.minimum(ln(p, (.08, -.37, .42), (.262, -.255, .20), .024, .008), ln(p, (-.08, -.35, .42), (-.250, -.225, .22), .024, .008)), .03)
def head(p):
    T_ = np.minimum(bite(p, 1), bite(p, 0)); p = warp(p)
    d = su(el(p, (0, .235, -.12), (.405, .455, .52)), el(p, (0, -.06, .09), (.330, .46, .365)), .16); d = su(d, el(p, (0, -.40, .07), (.262, .38, .30)), .10); d = su(d, el(p, (0, -.655, .275), (.105, .085, .095)), .10)
    for s in (-1, 1):
        d = ss(d, el(p, (s * .455, .14, .20), (.095, .20, .20)), .10); d = su(d, ln(p, (s * .045, .195, .415), (s * .27, .115, .330), .036, .034), .07)
        d = su(d, ln(p, (s * .19, -.095, .375), (s * .36, -.05, .06), .046, .036), .06); d = ss(d, el(p, (s * .335, -.33, .215), (.105, .20, .20)), .10); d = su(d, ln(p, (s * .285, -.15, -.02), (s * .215, -.56, .12), .040, .050), .07)
        d = ss(d, el(p, (s * .165, .030, .400), (.105, .125, .22)), .055); d = ss(d, el(p, (s * .185, -.015, .375), (.075, .085, .14)), .05) # empty sockets that sag outwards
        d = su(d, ss(el(p, (s * .415, .02, -.12), (.040, .13, .085)), el(p, (s * .452, .02, -.10), (.030, .085, .055)), .02), .03)
    d = su(d, ln(p, (0, .15, .405), (0, -.085, .475), .026, .036), .05); d = su(d, el(p, (0, -.105, .458), (.066, .032, .048)), .035)
    for s in (-1, 1): d = ss(d, ln(p, (s * .031, -.130, .480), (s * .036, -.080, .440), .021, .015), .014)
    g = gape(p); fold = np.sin(np.arctan2(p[..., 0], -(p[..., 1] + .39)) * 17 + noise(p, 6, 2) * 3) * np.exp(-((g - .055) / .05) ** 2) * (p[..., 2] > 0); d = d + fold * .007 # skin pulled tight round the mouth
    d = ss(d, g, .022); d = ss(d, el(p, (0, -.40, .13), (.150, .215, .27)), .02)
    neck = su(ln(p, (0, -.02, -.24), (0, -.62, -.30), .225, .195), ln(p, (0, -.62, -.30), (0, -1.15, -.55), .195, .30), .08)
    for s in (-1, 1): neck = su(neck, ln(p, (s * .25, -.05, -.22), (s * .10, -1.02, -.24), .046, .040), .06); neck = su(neck, ln(p, (s * .20, -.1, -.40), (s * .22, -.95, -.55), .05, .06), .05)
    for i in range(7): neck = su(neck, ln(p, (-.06, -.58 - i * .08, -.125 - i * .022), (.06, -.58 - i * .08, -.125 - i * .022), .020, .020), .03) # windpipe
    d = su(d, neck, .07); tg = su(ln(p, (0, -.60, .10), (0, -.565, .28), .070, .068), ln(p, (0, -.565, .22), (.015, -.580, .285), .062, .045), .04); d = np.minimum(d, tg + noise(p, 34, 5) * .006)
    fw = np.clip((p[..., 1] - .24) * 5, 0, 1) * np.clip(p[..., 2] * 4, 0, 1); d = d + np.sin(p[..., 1] * 95 + noise(p, 9, 3) * 6) * .0035 * fw
    d = d + noise(p, 8, 12) * .010 + np.abs(noise(p * [1, .6, 1], 30, 5)) * .007 + noise(p, 70, 6) * .0022 + rot(p) * .010; v = np.abs(noise(p, 11, 19)); d = d - np.clip(1 - v / .06, 0, 1) * .0035
    return np.minimum(d, T_)
def jawW(V): p = warp(V); w = np.clip((-.17 - p[:, 1]) / .36, 0, 1); w = w * w * (3 - 2 * w) * np.clip((p[:, 2] + .13) * 5, 0, 1); w = np.where(bite(V, 1) < .008, 0, np.where(bite(V, 0) < .008, 1, w)); q = (np.stack([w] * 4, 1) * 255).astype(np.uint8); return np.zeros_like(q), q
PALE, BRU, GRN = np.array([.185, .190, .165]), np.array([.075, .055, .066]), np.array([.085, .098, .070])
def dead(p):
    """drowned skin: pale, mottled, veined"""
    a, b, c = .5 + .5 * noise(p, 5, 11), .5 + .5 * noise(p, 13, 12), .5 + .5 * noise(p, 40, 13); k = PALE * (.72 + .45 * c)[:, None]; m = np.clip((b - .52) * 3.4, 0, 1)[:, None]; k = k * (1 - m * .65) + BRU * m * .65; g = np.clip((a - .55) * 4, 0, 1)[:, None]; k = k * (1 - g * .55) + GRN * g * .55
    v = np.clip(1 - np.abs(noise(p, 11, 19)) / .07, 0, 1)[:, None] * .28; k = k * (1 - v) + np.array([.050, .055, .080]) * v; r = rot(p)[:, None]; return k * (1 - r * .8) + np.array([.038, .020, .018]) * (.5 + c[:, None]) * r * .8
def tooth(c, p, up): t = np.clip((.010 - bite(p, up)) / .008, 0, 1)[:, None]; y = np.clip((np.abs(p[:, 1] - (-.265 if up else -.385)) / .10), 0, 1)[:, None]; tc = np.array([.085, .040, .018]) * (1 - y) + np.array([.30, .245, .145]) * y; return c * (1 - t) + tc * (.75 + .5 * (.5 + .5 * noise(p, 45, 3)))[:, None] * t
def hcol(V):
    p = warp(V); c = dead(p); drip = .5 + .5 * noise(p * [1, .10, 1], 46, 23)
    for s in (-1, 1):
        q = np.linalg.norm((p - [s * .168, .015, .33]) / [.150, .165, .24], axis=1); e = np.clip((1.30 - q) * 2.2, 0, 1)[:, None]; c = c * (1 - e * .97) + np.array([.006, .003, .004]) * e
        r = np.clip(1 - np.abs(p[:, 0] - s * .185) / .075, 0, 1) * np.clip((.03 - p[:, 1]) * 9, 0, 1) * np.clip((p[:, 1] + .62) * 3, 0, 1) * (p[:, 2] > .10) * np.clip((drip - .45) * 5, 0, 1); c = c * (1 - r[:, None] * .85) + np.array([.014, .010, .010]) * r[:, None] * .85
    g = gape(p); m = np.clip(1 - g / .030, 0, 1)[:, None] * (p[:, 2] > .05)[:, None]; c = c * (1 - m * .9) + np.array([.034, .012, .014]) * m * .9; i = np.clip(1.12 - np.linalg.norm((p - [0, -.40, .13]) / [.165, .235, .29], axis=1), 0, .2)[:, None] * 5; i = np.maximum(i, np.clip((.004 - g) / .012, 0, 1)[:, None]); c = c * (1 - i) + np.array([.012, .0025, .003]) * i
    dr = np.clip((.5 + .5 * noise(p * [1, .1, 1], 46, 24) - .5) * 5, 0, 1) * np.clip((-.56 - p[:, 1]) * 9, 0, 1) * (p[:, 2] > .05) * np.clip((p[:, 1] + 1.0) * 4, 0, 1); c = c * (1 - dr[:, None] * .7) + np.array([.018, .008, .008]) * dr[:, None] * .7
    for up in (1, 0): t = np.clip((.009 - bite(V, up)) / .007, 0, 1)[:, None]; y = np.clip(np.abs(V[:, 1] - (-.20 if up else -.59)) / .08, 0, 1)[:, None]; c = c * (1 - t) + (np.array([.060, .028, .014]) * (1 - y) + np.array([.24, .20, .125]) * y) * (.7 + .5 * (.5 + .5 * noise(p, 45, 3)))[:, None] * t
    return c
# starved arms: shoulder or elbow at 0, the bone runs along +z for 1. Palm looks down
def arm(p):
    d = ln(p, (0, 0, 0), (0, 0, 1), .070, .046); d = su(d, el(p, (.0, .012, .40), (.074, .066, .27)), .05); d = su(d, el(p, (0, 0, .0), (.098, .098, .11)), .05); d = su(d, el(p, (0, .018, 1.0), (.066, .070, .070)), .04); d = su(d, ln(p, (.03, .045, .2), (.02, .05, .95), .013, .013), .03); return d + noise(p * [1, 1, .5], 24, 4) * .006 + np.abs(noise(p, 50, 5)) * .004
def fore(p):
    d = np.minimum(ln(p, (-.016, .012, 0), (-.028, .0, 1), .040, .026), ln(p, (.016, 0, 0), (.028, .0, 1), .040, .026)); d = su(d, el(p, (0, -.006, .27), (.066, .058, .27)), .045); d = su(d, el(p, (0, .02, 0), (.062, .066, .066)), .04)
    for x in (-.022, .0, .022): d = su(d, ln(p, (x * .6, -.034, .35), (x, -.026, 1.0), .009, .008), .018)
    return d + noise(p * [1, 1, .5], 24, 6) * .005 + np.abs(noise(p, 50, 5)) * .004
FG = [(-.078, .20, .215, -.30), (-.032, .225, .260, -.10), (.014, .22, .245, .07), (.058, .195, .200, .25)]
def digits(p, nail=False):
    d = np.full(p.shape[:-1], 9.); nl = d.copy()
    for (x, z, l, a) in FG:
        s, c = np.sin(a), np.cos(a); k = np.array([x, .012, z]); m = k + [s * l * .50, .030, c * l * .50]; n = m + [s * l * .34, -.060, c * l * .36]; e = n + [s * l * .14, -.115, c * l * .12]; w = np.array([x * .25, .0, .02])
        for q in (su(ln(p, w, k, .020, .024), el(p, k, (.029, .028, .029)), .015), su(ln(p, k, m, .021, .017), el(p, m, (.024, .024, .024)), .012), su(ln(p, m, n, .017, .014), el(p, n, (.019, .019, .019)), .01), ln(p, n, e, .014, .010)): d = su(d, q, .012)
        f = e + (e - n) * .30 + np.array([0, .004, .008]); nl = np.minimum(nl, ln(p, e - (e - n) * .25 + np.array([s, .5, c]) * .006, f, .010, .0035))
    k = np.array([.055, -.012, .075]); m = k + [.085, -.022, .085]; e = m + [.035, -.060, .085]; d = su(d, su(ln(p, k, m, .028, .021), ln(p, m, e, .020, .012), .01), .02); nl = np.minimum(nl, ln(p, e, e + [.010, -.030, .024], .011, .004)); return (d, nl)
def hand(p):
    d, n = digits(p); d = su(d, el(p, (-.010, -.006, .115), (.078, .026, .115)), .03); d = su(d, ln(p, (-.02, 0, -.02), (.02, 0, -.02), .030, .030), .03); return np.minimum(d + noise(p, 40, 5) * .003 + np.abs(noise(p, 75, 8)) * .003, n)
def acol(p): c = dead(p * .9 + 3); k = np.clip(p[:, 2] - .5, 0, .5)[:, None]; return c * (1 - k * .5)
def handcol(p): c = dead(p + 5) * .8; n = np.clip((.006 - digits(p)[1]) / .005, 0, 1)[:, None]; t = np.clip((p[:, 2] - .22) * 4, 0, .75)[:, None]; c = c * (1 - t) + np.array([.055, .045, .050]) * t; return c * (1 - n) + np.array([.10, .085, .055]) * n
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
import os
B = lambda: dict(head=mesh(head, hcol, (-.56, -1.42, -.92), (.56, .76, .62), 172, jawW), arm=mesh(arm, acol, (-.16, -.16, -.16), (.16, .16, 1.12), 100), fore=mesh(fore, acol, (-.13, -.13, -.12), (.13, .13, 1.08), 100), hand=mesh(hand, handcol, (-.24, -.26, -.10), (.26, .10, .56), 105, None, (.01, .025, .05)), eyes=EYES)
M = lambda: dict(man=mesh(man, mcol, (-.72, -.02, -.33), (.72, 1.82, .25), 170, mw, (.012, .03, .06)), bones=[[k, PAR[k], BO[k]] for k in BN])
R = json.load(open('public/bodies.json')) if os.path.exists('public/bodies.json') else {}
if 'man' not in sys.argv: R.update(B()); R.pop('claw', None); R.pop('jaw', None)
if 'beast' not in sys.argv: R.update(M())
json.dump(R, open('public/bodies.json', 'w'), separators=(',', ':'))
