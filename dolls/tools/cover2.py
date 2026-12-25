# list covers, made to be read at 315x250: python3 tools/cover2.py <doll still 1260x1000> <out dir>
import sys, os, cairocffi as cairo, numpy as np, cv2
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; src, out = sys.argv[1:3]
def text(im, items):
    h, w = im.shape[:2]; a = np.dstack([im[..., ::-1], np.full((h, w), 255, np.uint8)]).copy(); c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, w, h, a, w * 4))
    for t, x, y, s, f, col, ctr in items:
        c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(s); 
        if ctr: x = x - c.text_extents(t)[4] / 2
        for d, al in ((.12, .18), (.07, .35), (.03, .8)): c.move_to(x, y); c.text_path(t); c.set_source_rgba(0, 0, 0, al); c.set_line_width(s * d * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.move_to(x, y); c.set_source_rgb(*col); c.show_text(t)
    return a[..., 2::-1].copy()
def crop(p, x, y, w, W, H): im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); h = round(w * H / W); return cv2.resize(im[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_AREA if w > W else cv2.INTER_LANCZOS4)
def grade(im, g, gain, sat, tint=(1, 1, 1)):
    f = (im / 255.) ** g * gain; m = f.mean(2, keepdims=True); f = (m + (f - m) * sat) * np.array(tint); return (np.clip(f, 0, 1) * 255).astype(np.uint8)
def curve(im): f = np.clip((im / 255. - .035) * 2.7, 0, 9); return (f / (1 + f) * 1.45).clip(0, 1) * 255
S = 'Liberation Serif'; A = 'Anton'
def doll(W, H, x, y, w, s, name): im = grade(crop(src, x, y, w, W, H), .80, 1.06, 1.3); im = (im * np.clip((H * 1.0 - np.arange(H)) / (H * .22), .35, 1)[:, None, None]).astype(np.uint8); Image.fromarray(text(im, [('THEY STAND STILL', W / 2, H * .955, s, A, (1, .97, .90), 1)])).save(f'{out}/{name}')
def dry(W, H, x, y, w, s, name): im = grade(curve(crop(f'{R}/dry/store/y8/shot-1280x720-0330.jpg', x, y, w, W, H)), 1.0, 1.0, 1.5, (.90, 1.04, 1.08)); Image.fromarray(text(im, [('STAY DRY', W / 2, H * .955, s, A, (1, .86, .12), 1)])).save(f'{out}/{name}')
doll(630, 500, 0, 0, 1260, 90, 'doll-itch.png'); doll(800, 800, 200, 0, 1000, 114, 'doll-square.png'); dry(630, 500, 150, 0, 800, 128, 'dry-itch.png'); dry(800, 800, 200, 0, 700, 178, 'dry-square.png')
