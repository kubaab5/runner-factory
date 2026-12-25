# Walls (2.9 m high, one tile = 2.9 m), floors, ceiling, wood, cloth, cracks. X.webp = colour, X_b.webp = R height, G roughness. python3 tools/textures.py
import numpy as np, cv2, cairocffi as cairo, math, subprocess
from PIL import Image
S = 1024; rs = np.random.RandomState(5)
def fb(a, b=None, o=5, seed=0, n=S):
    """tileable cloud noise 0..1"""
    r = np.random.RandomState(seed); b = b or a; v = np.zeros((n, n), np.float32); w = 1; t = 0
    for i in range(o):
        fy, fx = b * 2 ** i, a * 2 ** i
        if max(fx, fy) > n: break
        g = r.rand(fy, fx).astype(np.float32); g = np.pad(g, 3, mode='wrap'); q = cv2.resize(g, None, fx=n / fx, fy=n / fy, interpolation=cv2.INTER_CUBIC); oy, ox = int(3 * n / fy), int(3 * n / fx); v += q[oy:oy + n, ox:ox + n] * w; t += w; w *= .52
    v /= t; return np.clip((v - v.min()) / (v.max() - v.min()), 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
Y, X = np.mgrid[0:S, 0:S].astype(np.float32) / S; H = 2.9
def draw(f, n=S):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s); f(c); return np.frombuffer(s.get_data(), np.uint8).reshape(n, n, 4)[..., 3].astype(np.float32) / 255
def tile(c, x, y, f):
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): c.save(); c.translate(x + i * S, y + j * S); f(); c.restore()
def save(n, col, h, ro, q=80):
    Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'public/{n}.webp', quality=q, method=6); b = np.stack([h, ro, h * 0], -1); Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).save(f'public/{n}_b.webp', quality=q - 6, method=6)
C = lambda *a: np.array(a, np.float32)
def mix(a, b, k): return a + (b - a) * k[..., None]
def cracks(seed, n, l=130, w=2.2):
    r = np.random.RandomState(seed)
    def f(c):
        c.set_source_rgba(1, 1, 1, 1); c.set_line_cap(1)
        def go(x, y, a, L, w):
            while L > 0 and w > .4:
                nx, ny = x + math.cos(a) * 9, y + math.sin(a) * 9; c.set_line_width(w); tile(c, 0, 0, lambda: (c.move_to(x, y), c.line_to(nx, ny), c.stroke())); x, y = nx, ny; a += r.normal() * .42; L -= 9; w *= .985
                if r.rand() < .06: go(x, y, a + r.choice([-1, 1]) * (.6 + r.rand() * .7), L * .6, w * .7)
        for _ in range(n): go(r.rand() * S, r.rand() * S, r.rand() * 6.28, l * (.5 + r.rand()), w)
    return draw(f)
def woodtex(seed, planks, vertical=False):
    k = fb(2, 64, 4, seed); g = fb(2, 256, 3, seed + 1); r = np.random.RandomState(seed); pid = np.floor(Y * planks).astype(int) % planks; tone = r.rand(planks)[pid]; f = np.abs(((Y * planks) % 1) - .5) * 2; gap = sm(.955, .985, f); ring = .5 + .5 * np.sin((k * 9 + tone * 40 + X * .0) * 6.283); v = np.clip(.45 * ring + .55 * g, 0, 1); return v, tone, gap
def flower(c, r, s):
    n = 5 + r.randint(3)
    for ring, R in ((0, 1.), (1, .62), (2, .3)):
        for i in range(n):
            a = 6.283 * (i + ring * .5) / n + r.rand() * .2; c.save(); c.rotate(a); c.move_to(0, 0); c.curve_to(s * R * .55, -s * R * .5, s * R * 1.1, -s * R * .45, s * R, 0); c.curve_to(s * R * 1.1, s * R * .45, s * R * .55, s * R * .5, 0, 0); c.set_source_rgba(1, 1, 1, .45 + .25 * ring); c.fill_preserve(); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_line_width(2.2); c.set_source_rgba(0, 0, 0, .8); c.stroke(); c.set_operator(cairo.OPERATOR_OVER); c.restore()
def leaf(c, a, s): c.save(); c.rotate(a); c.move_to(0, 0); c.curve_to(s * .3, -s * .34, s * .8, -s * .2, s, 0); c.curve_to(s * .8, s * .2, s * .3, s * .34, 0, 0); c.set_source_rgba(1, 1, 1, .8); c.fill(); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_line_width(1.6); c.set_source_rgba(0, 0, 0, .9); c.move_to(0, 0); c.line_to(s * .85, 0); c.stroke(); c.restore()
def roses(seed):
    def f(c):
        r = np.random.RandomState(seed); K = 8
        for i in range(K):
            for j in range(K):
                x = (i + .5 + (j % 2) * .5) * S / K; y = (j + .5) * S / K + r.rand() * 6; q = r.randint(1 << 30)
                def one():
                    rr = np.random.RandomState(q); c.scale(4.2 / K, 4.2 / K); c.set_line_width(4); c.set_source_rgba(1, 1, 1, .7); c.move_to(0, 0); c.curve_to(40, 60, -50, 110, 10, 175); c.stroke()
                    for a, d in ((.5, 60), (2.4, 58), (3.7, 55), (5.6, 62), (1.5, 74)): c.save(); c.translate(math.cos(a) * 34, math.sin(a) * 34); leaf(c, a + rr.rand() * .3, d); c.restore()
                    flower(c, rr, 50); c.translate(8, 128); leaf(c, .4, 46); leaf(c, 2.6, 44); flower(c, rr, 22)
                tile(c, x, y, one)
    return draw(f)
def damask():
    def f(c):
        for i in range(6):
            for j in range(6):
                for o in (0, .5):
                    def one():
                        c.scale(.5, .5)
                        c.set_source_rgba(1, 1, 1, .9)
                        for s in (-1, 1):
                            c.save(); c.scale(s, 1); c.move_to(0, -150); c.curve_to(40, -110, 90, -80, 60, -30); c.curve_to(50, -5, 20, -20, 30, -45); c.curve_to(10, -20, 10, 10, 0, 20); c.close_path(); c.fill(); c.move_to(0, 30); c.curve_to(60, 20, 120, 40, 100, 90); c.curve_to(90, 120, 55, 100, 70, 78); c.curve_to(40, 70, 20, 100, 0, 150); c.close_path(); c.fill(); c.restore()
                        c.set_operator(cairo.OPERATOR_DEST_OUT); c.arc(0, -70, 12, 0, 7); c.fill(); c.arc(0, 62, 14, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
                    c.save(); c.scale(1, 1); tile(c, (i + o) * S / 6, (j + o) * S / 6, one); c.restore()
    return draw(f)
def grime(col, seed, k=1.):
    a, b, d, e = fb(5, 5, 7, seed), fb(2, 2, 7, seed + 1), fb(150, 150, 2, seed + 2), fb(70, 3, 5, seed + 3); v = (.62 + .55 * a) * (.70 + .45 * b) * (.86 + .28 * d) * (1 - .45 * sm(.60, .9, e)); g = col.mean(-1, keepdims=True); col = g + (col - g) * (1 - .30 * k); return col * (1 - k + k * v)[..., None] * (1 - .35 * sm(.7, 1, Y) - .30 * sm(.8, 1, 1 - Y))[..., None]
def age(col, h, ro, seed, peel=True, pl=C(.30, .28, .235)):
    """damp from below and above, stains running down, paper torn off the plaster"""
    a, b, d = fb(3, 3, 6, seed), fb(9, 9, 5, seed + 1), fb(48, 2, 4, seed + 2); damp = sm(.55, 1.0, Y + (a - .5) * .5) * .75 + sm(.72, 1., 1 - Y + (a - .5) * .5) * .8; col = col * (1 - .55 * np.clip(damp, 0, 1))[..., None] * (.70 + .55 * b)[..., None]
    run = sm(.62, .85, d) * sm(.25, .7, a) * (1 - Y * .4); col = mix(col, col * C(.42, .36, .26), run * .8); mold = sm(.62, .78, a * .6 + fb(26, 26, 4, seed + 3) * .4) * sm(.35, .9, damp + .2); col = mix(col, C(.030, .036, .026), mold * .75)
    if peel:
        t = fb(4, 3, 6, seed + 4) + .10 * (fb(40, 40, 3, seed + 5) - .5); k = sm(.735, .745, t); e = sm(.700, .735, t) * (1 - k); q = cracks(seed + 6, 16, 160); pc = pl * (.62 + .5 * fb(20, 20, 5, seed + 7))[..., None] * (1 - q * .7)[..., None]; col = mix(col, pc, k); col = mix(col, col * 1.7 + .03, e * .5); h = h * (1 - k) + k * (.20 + .15 * fb(30, 30, 4, seed + 8) - q * .15) + e * .3; ro = ro * (1 - k) + .95 * k
    return col, h, ro
def base(col, h, ro, tone, lo=1.02):
    """wooden panels to the height lo (metres), a rail, a skirting board"""
    y = (1 - Y) * H; x = (X * 4) % 1; v, _, _ = woodtex(61, 1); v = v.T; g = fb(6, 6, 5, 62); w = tone * (.50 + .60 * v)[..., None] * (.65 + .5 * g)[..., None]; px = np.minimum(x, 1 - x); py = np.minimum(y - .20, lo - .10 - y); d = np.minimum(px * H / 4 - .07, py - .06); hh = .55 + .25 * sm(0, .022, d) * 0 - .35 * (sm(-.004, .012, d) - sm(.020, .055, d) * .8); hh = hh + v * .05
    rail = sm(lo - .085, lo - .075, y) * (1 - sm(lo - .004, lo, y)); sk = 1 - sm(.165, .185, y); hh = np.where(rail > .5, .75 + .25 * np.sin((y - lo + .085) / .085 * 3.14), hh); hh = np.where(sk > .5, .85 - .2 * sm(.12, .17, y), hh); occ = 1 - .55 * np.exp(-((d - .006) / .010) ** 2) - .5 * np.exp(-((y - lo + .09) / .012) ** 2) - .5 * np.exp(-((y - .19) / .012) ** 2); w = w * np.clip(occ, .2, 1)[..., None]
    sc = fb(90, 5, 3, 63); w = mix(w, w * 1.9 + .02, sm(.78, .9, sc) * .5); k = (y < lo).astype(np.float32); return mix(col, w, k), h * (1 - k) * .6 + hh * k + (1 - k) * .1, ro * (1 - k) + (.42 + .3 * g) * k
def crown(col, h, ro):
    y = Y * H; k = 1 - sm(.150, .155, y); p = .6 + .35 * np.sin(y * 70); pl = C(.42, .40, .34) * (.45 + .6 * fb(8, 8, 5, 71))[..., None] * (.55 + .45 * np.clip(p, 0, 1))[..., None]; return mix(col, pl, k), h * (1 - k) + p * k, ro * (1 - k) + .8 * k
p = roses(3); cl = fb(120, 120, 2, 8); c = mix(np.broadcast_to(C(.235, .205, .135), (S, S, 3)), C(.130, .125, .080), p * .62); c = c * (.92 + .16 * cl)[..., None]; c, h, r = age(c, .5 + .25 * p, .85 - .1 * p, 10); c, h, r = base(c, h, r, C(.115, .066, .038)); c, h, r = crown(c, h, r); save('w0', grime(c, 2007), h, r)
p = damask(); c = mix(np.broadcast_to(C(.150, .036, .030), (S, S, 3)), C(.080, .018, .016), p * .75); c = c * (.92 + .16 * cl)[..., None]; c, h, r = age(c, .5 + .3 * p, .75 - .25 * p, 30); c, h, r = base(c, h, r, C(.070, .040, .025)); c, h, r = crown(c, h, r); save('w1', grime(c, 2017), h, r)
st = .5 + .5 * np.sign(np.sin(X * 6.283 * 14)) * sm(.0, .12, np.abs(np.sin(X * 6.283 * 14))); c = mix(np.broadcast_to(C(.230, .270, .250), (S, S, 3)), C(.150, .195, .185), st); c, h, r = age(c, .5 + .1 * st, .85 + 0 * X, 50); c, h, r = base(c, h, r, C(.200, .195, .165), .72); c, h, r = crown(c, h, r); save('w2', grime(c, 2027), h, r)
# tiles to 1.6 m, plaster above
y = (1 - Y) * H; n = 20; ty, tx = (y / .145) % 1, (X * n) % 1; d = np.minimum(np.minimum(tx, 1 - tx), np.minimum(ty, 1 - ty)); tid = (np.floor(X * n) * 7 + np.floor(y / .145) * 131).astype(int) % 997; tn = rs.rand(997)[tid]; gr = sm(.02, .06, d); br = sm(.955, .96, rs.rand(997)[(tid * 3) % 997]); tc = mix(np.broadcast_to(C(.060, .052, .042), (S, S, 3)), C(.44, .45, .40) * (.78 + .25 * tn)[..., None], gr * (1 - br)); q = cracks(80, 12, 200, 1.6); tc = tc * (1 - .8 * q)[..., None]
c = C(.36, .35, .30) * (.8 + .3 * fb(12, 12, 5, 81))[..., None]; c, h, r = age(c, .4 + .1 * cl, .9 + 0 * X, 82); tc2, _, _ = age(tc, h, r, 84, False); k = (y < 1.6).astype(np.float32); c = mix(c, tc2, k); h = h * (1 - k) * .5 + k * (.45 * gr * (1 - br) + .3); r = r * (1 - k) + k * (.9 - .68 * gr * (1 - br) + .2 * fb(10, 10, 4, 85)); c, h, r = crown(c, h, r); save('w3', grime(c, 2037), h, r)
# parquet: herringbone
def parquet():
    n = 8; u, v = (X + Y) * n, (X - Y) * n; L = 4; a = np.floor(u); b = np.floor(v); k = (a - b) % (2 * L) ; hor = k < L; iu = np.where(hor, np.floor((u - np.floor(v)) / L), a); return u, v, hor
bw, bl = 1 / 16, 1 / 4; # boards along x with staggered ends
rw = np.floor(Y / bw).astype(int); off = np.random.RandomState(9).rand(16)[rw % 16]; bx_ = (X + off) / (bl * 2); bi = np.floor(bx_).astype(int) % 2; tid = rw * 2 + bi; tn = np.random.RandomState(10).rand(64)[tid]; fy, fx = (Y / bw) % 1, bx_ % 1; e = np.minimum(np.minimum(fy, 1 - fy) * bw, np.minimum(fx, 1 - fx) * bl * 2); gap = 1 - sm(.0008, .0028, e); v, _, _ = woodtex(90, 1); v = np.take_along_axis(np.roll(v, 0, 0), (np.arange(S)[None] + (off * 999).astype(int)) % S, 1); wear = fb(4, 4, 6, 91)
c = C(.150, .080, .042) * (.55 + .5 * v)[..., None] * (.62 + .65 * tn)[..., None] * (.55 + .7 * wear)[..., None]; c = mix(c, C(.10, .092, .078), sm(.55, .8, fb(6, 6, 6, 92)) * .55); c = c * (1 - .85 * gap)[..., None]; save('f0', c, .6 + .15 * v - .5 * gap + .15 * tn, .38 + .5 * sm(.35, .8, 1 - wear) + .1 * v)
n = 4; tx, ty = (X * n) % 1, (Y * n) % 1; d = np.minimum(np.minimum(tx, 1 - tx), np.minimum(ty, 1 - ty)); ch = ((np.floor(X * n) + np.floor(Y * n)) % 2); q = cracks(95, 22, 190, 2); g = sm(.010, .022, d); dm = fb(7, 7, 6, 96); mb = fb(5, 5, 6, 97); c = mix(np.broadcast_to(C(.040, .040, .042), (S, S, 3)), C(.36, .35, .31), ch) * (.75 + .4 * mb)[..., None]; c = c * (.45 + .75 * dm)[..., None] * (1 - .7 * q)[..., None]; c = mix(np.broadcast_to(C(.03, .027, .022), (S, S, 3)), c, g); save('f1', c, .35 + .3 * g - .25 * q, .85 - .6 * g * sm(.25, .7, dm) + .15 * q)
# ceiling
q = cracks(100, 26, 240, 2.4); a = fb(3, 3, 6, 101); st = sm(.52, .56, a) * (1 - sm(.56, .75, a)); c = C(.30, .285, .245) * (.65 + .4 * fb(14, 14, 5, 102))[..., None]; c = mix(c, C(.13, .085, .045), st * .7 + sm(.56, .9, a) * .35); t = sm(.80, .81, fb(5, 5, 6, 103)); c = mix(c, C(.10, .075, .05) * (.6 + .5 * np.abs(np.sin(Y * 6.283 * 40)))[..., None], t); c = c * (1 - .75 * q)[..., None]; save('c0', c, .5 - .3 * q - .35 * t + .1 * fb(60, 60, 3, 104), .92 + 0 * X, 72)
# plain wood for furniture (white-ish: tinted by the mesh colour), cloth, crazed glaze for the dolls
v, _, _ = woodtex(110, 1); g = fb(5, 40, 5, 111); sc = fb(6, 160, 3, 112); c = np.repeat((.42 + .50 * v * .7 + .18 * g)[..., None], 3, 2) * C(1, .94, .86); c = c * (1 - .5 * sm(.60, .85, fb(4, 4, 6, 113)))[..., None]; c = mix(c, c * 1.5, sm(.80, .92, sc) * .4); save('wood', c, .5 + .3 * v, .40 + .35 * g + .15 * v)
wv = .5 + .25 * np.sin(X * 6.283 * 128) + .25 * np.sin(Y * 6.283 * 128); c = (.62 + .25 * wv) * (.55 + .6 * fb(4, 4, 6, 120)); c = np.repeat(c[..., None], 3, 2); c = mix(c, C(.16, .10, .06), sm(.62, .8, fb(5, 5, 5, 121)) * .7); save('cloth', c, wv, .95 + 0 * X)
q = np.maximum(cracks(130, 34, 260, 1.7), cracks(131, 90, 70, 1.0) * .7); g = fb(6, 6, 6, 132); c = np.repeat((.70 + .32 * fb(16, 16, 4, 133))[..., None], 3, 2) * C(1, .96, .88); c = mix(c, C(.26, .18, .11), sm(.42, .80, g) * .85); c = mix(c, C(.10, .02, .015), sm(.66, .72, fb(5, 9, 6, 137)) * .7); ch = sm(.79, .80, fb(7, 7, 5, 134)); c = mix(c, C(.16, .085, .04), ch); c = c * (1 - .92 * q)[..., None]; save('doll', c, .6 - .5 * q - .3 * ch, .26 + .45 * sm(.4, .8, g) + .4 * ch)
# a carpet, 2:3 stretched when used
def rug(c):
    c.set_source_rgba(1, 1, 1, 1); 
    for m, w in ((30, 10), (60, 4), (150, 8)): c.set_line_width(w); c.rectangle(m, m, S - 2 * m, S - 2 * m); c.stroke()
    for i in range(14):
        for a, b in (((i + .5) * S / 14, 105), ((i + .5) * S / 14, S - 105), (105, (i + .5) * S / 14), (S - 105, (i + .5) * S / 14)): c.save(); c.translate(a, b); c.rotate(.785); c.rectangle(-17, -17, 34, 34); c.fill(); c.restore()
    for R in (290, 220, 140, 70):
        c.set_line_width(9); c.move_to(S / 2 + R, S / 2)
        for i in range(1, 17): a = i * 6.283 / 16; k = R * (1 if i % 2 == 0 else .82); c.line_to(S / 2 + k * math.cos(a), S / 2 + k * math.sin(a))
        c.stroke()
    for i in range(8): c.save(); c.translate(S / 2, S / 2); c.rotate(i * .7854); c.translate(100, 0); leaf(c, 0, 110); c.restore()
p = draw(rug); w = fb(5, 5, 6, 140); nap = fb(200, 200, 2, 141); c = mix(np.broadcast_to(C(.110, .026, .022), (S, S, 3)), C(.215, .165, .095), p * .8); c = c * (.40 + .75 * w)[..., None] * (.75 + .4 * nap)[..., None]; hole = sm(.80, .82, fb(6, 6, 6, 142)); c = mix(c, C(.05, .04, .03), hole); save('rug', c, nap, .97 + 0 * X, 74)
# scratches and drawings for the walls (alpha), 4 cells
def marks(c):
    r = np.random.RandomState(7); c.set_source_rgba(1, 1, 1, .9); c.set_line_cap(1)
    def eye(x, y, s):
        for k in range(26): c.set_line_width(1 + r.rand() * 2); a = r.rand() * 6.28; c.save(); c.translate(x + r.normal() * 4, y + r.normal() * 4); c.scale(1, .52 + r.rand() * .12); c.arc(0, 0, s * (.9 + r.rand() * .15), a, a + 3 + r.rand() * 3); c.restore(); c.stroke()
        for k in range(40): c.set_line_width(2); a, b = r.rand(2) * 6.28; c.move_to(x + math.cos(a) * s * .3, y + math.sin(a) * s * .3); c.line_to(x + math.cos(b) * s * .3, y + math.sin(b) * s * .3); c.stroke()
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (.5, .5)): eye(140 + i * 230, 140 + j * 230, 80 - 20 * (i == .5))
    x = 560 # tallies
    for row in range(5):
        for g in range(4):
            for k in range(4): c.set_line_width(3 + r.rand() * 3); q = x + g * 110 + k * 18; c.move_to(q + r.normal() * 3, 40 + row * 92); c.line_to(q + r.normal() * 5, 105 + row * 92 + r.normal() * 6); c.stroke()
            c.set_line_width(4); c.move_to(x + g * 110 - 12, 95 + row * 92); c.line_to(x + g * 110 + 68, 52 + row * 92); c.stroke()
    for i in range(5): # hand marks dragged down
        c.set_line_width(9); y = 560; qx = 90 + i * 62; c.move_to(qx, y + abs(i - 2) * 26); c.curve_to(qx + 12, y + 140, qx - 14, y + 260, qx + r.normal() * 20, y + 380 + r.rand() * 60); c.stroke()
    for i, s in enumerate((1, .8, 1.15)): # stick figures without faces, one far too tall
        bx, by, h = 610 + i * 140, 960, 190 * s if i < 2 else 380
        for k in range(5): c.set_line_width(3); o = lambda: r.normal() * 4; c.arc(bx + o(), by - h - 26 + o(), 26, 0, 6.28); c.stroke(); c.move_to(bx + o(), by - h); c.line_to(bx + o(), by - h * .4); c.line_to(bx - 26 + o(), by); c.stroke(); c.move_to(bx + o(), by - h * .4); c.line_to(bx + 26 + o(), by); c.stroke(); c.move_to(bx - 44 + o(), by - h * .5 + o()); c.line_to(bx + o(), by - h * .85); c.line_to(bx + 44 + o(), by - h * .5 + o()); c.stroke()
a = draw(marks) * (.45 + .75 * fb(30, 30, 4, 150)); Image.fromarray((np.stack([a * 0 + .02, a * 0 + .012, a * 0 + .01, np.clip(a, 0, 1)], -1) * 255).astype(np.uint8)).save('public/marks.webp', quality=70, method=4)

# fine grain laid over everything seen close: R colour, G roughness, B height
g1, g2, g3 = fb(256, 256, 1, 160, 512), fb(64, 64, 4, 161, 512), fb(12, 12, 6, 162, 512); sc = np.zeros((512, 512), np.float32); r = np.random.RandomState(163)
for i in range(120): x, y, a, l = r.rand() * 512, r.rand() * 512, r.rand() * 6.28, 8 + r.rand() * 60; cv2.line(sc, (int(x), int(y)), (int(x + math.cos(a) * l), int(y + math.sin(a) * l)), float(.3 + r.rand() * .7), 1, cv2.LINE_AA)
sp = (fb(128, 128, 2, 164, 512) > .80).astype(np.float32); v = .5 + (g1 - g1.mean()) * .35 + (g2 - g2.mean()) * .75 + (g3 - g3.mean()) * .45 - sp * .22 + sc * .16; Image.fromarray((np.clip(np.stack([v, .5 + (g2 - g2.mean()) * .8 + sc * .2, .5 + (g1 - .5) * .3 + (g2 - .5) * .7 - sc * .35 - sp * .3], -1), 0, 1) * 255).astype(np.uint8)).save('public/det.webp', quality=82, method=6)
# cobweb, blood, a smear, a pattern sheet of the tailor
def web(c):
    r = np.random.RandomState(3); c.set_source_rgba(1, 1, 1, .5); A = [i * 1.571 / 9 + r.normal() * .03 for i in range(10)]
    for a in A: c.set_line_width(1.3); c.move_to(0, 0); c.line_to(math.cos(a) * 500, math.sin(a) * 500); c.stroke()
    for k in range(3, 26):
        R = k * 18 + r.normal() * 3
        for a, b in zip(A, A[1:]):
            if r.rand() < .16: continue
            c.set_line_width(.9); m = (a + b) / 2; c.move_to(math.cos(a) * R, math.sin(a) * R); c.curve_to(math.cos(m) * R * .86, math.sin(m) * R * .86, math.cos(m) * R * .86, math.sin(m) * R * .86, math.cos(b) * R, math.sin(b) * R); c.stroke()
A = np.zeros((S, S, 4), np.float32); h = S // 2; yy, xx = np.mgrid[0:h, 0:h].astype(np.float32) / h
w = np.clip(draw(web, h) + sm(.55, .95, fb(5, 5, 6, 170, h)) * .22 * np.clip(1.1 - np.hypot(xx, yy), 0, 1) ** 1.5, 0, 1); A[:h, :h] = np.stack([w * 0 + .55, w * 0 + .55, w * 0 + .52, w], -1)
n = fb(4, 4, 6, 171, h); d = np.hypot(xx - .5, yy - .5) + (n - .5) * .34; b = 1 - sm(.30, .315, d); r = np.random.RandomState(172)
for i in range(60): a, q = r.rand() * 6.28, .30 + abs(r.normal()) * .11; b = np.maximum(b, 1 - sm(.7, 1, np.hypot(xx - .5 - math.cos(a) * q, yy - .5 - math.sin(a) * q) / (.004 + .018 * r.rand() ** 3)))
A[:h, h:] = np.stack([.085 + .05 * n, .010 + 0 * n, .007 + 0 * n, b * (.80 + .2 * n)], -1)
st = fb(40, 2, 5, 173, h); e = 1 - np.abs(xx - .5 + (fb(3, 3, 4, 174, h) - .5) * .2) * 2; m = np.clip(sm(.30, .75, e) * sm(.25, .75, st * .75 + e * .35) * sm(0, .06, yy) * (1 - sm(.55, 1, yy + (st - .5) * .5)), 0, 1); A[h:, :h] = np.stack([.075 + 0 * m, .010 + 0 * m, .007 + 0 * m, m * .92], -1)
def sheet(c):
    r = np.random.RandomState(9); c.set_source_rgba(1, 1, 1, .8); c.set_line_width(2); c.move_to(150, 60); c.curve_to(130, 180, 190, 220, 170, 430); c.line_to(350, 430); c.curve_to(330, 220, 380, 180, 360, 60); c.curve_to(300, 110, 210, 110, 150, 60); c.stroke(); c.set_dash([8, 6]); c.move_to(256, 90); c.line_to(256, 430); c.stroke(); c.set_dash([])
    for i in range(9): c.set_line_width(1.6); y = 80 + i * 40; c.move_to(60, y); [c.line_to(60 + k * 6, y + r.normal() * 4) for k in range(9)]; c.stroke()
p = draw(sheet, h); f = fb(6, 6, 6, 175, h); ed = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) + (fb(14, 14, 4, 176, h) - .5) * .04; col = C(.44, .39, .28) * (.55 + .6 * f)[..., None]; col = mix(col, C(.05, .045, .05), p * .8); A[h:, h:] = np.concatenate([col, sm(.045, .05, ed)[..., None]], -1)
A[..., :3] = np.clip(A[..., :3], 0, 1) ** (1 / 2.2); Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).save('public/gore.webp', quality=78, method=5)
