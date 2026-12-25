# covers from real stills: python3 tools/cover.py
import cairocffi as cairo, numpy as np
from PIL import Image, ImageEnhance
def base(f, w, h, cx=.5, cy=.5, z=1., gam=.80):
    im = Image.open(f).convert('RGB'); W, H = im.size; k = max(w / W, h / H) * z; im = im.resize((round(W * k), round(H * k)), Image.LANCZOS); x = int((im.width - w) * cx); y = int((im.height - h) * cy); im = im.crop((x, y, x + w, y + h)); return Image.fromarray(((np.asarray(im) / 255.) ** gam * 255).astype(np.uint8))
def title(im, lines, x, y, s, lh=.92):
    w, h = im.size; a = np.zeros((h, w, 4), np.uint8); a[..., :3] = np.asarray(im)[..., ::-1]; a[..., 3] = 255; a = np.ascontiguousarray(a); c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, w, h, a, w * 4)); c.select_font_face('Liberation Serif'); c.set_font_size(s)
    for i, t in enumerate(lines):
        for d, al in ((s * .10, .10), (s * .05, .25), (s * .02, .5)): c.move_to(x, y + i * s * lh); c.text_path(t); c.set_source_rgba(0, 0, 0, al); c.set_line_width(d * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.move_to(x, y + i * s * lh); c.set_source_rgb(.93, .90, .82); c.show_text(t)
    return Image.fromarray(a[..., 2::-1].copy())
L, P, T = '/tmp/d/land.jpg', '/tmp/d/port.jpg', ['They', 'Stand', 'Still']
title(base(L, 1920, 1080), T, 120, 420, 210).save('store/y8/promo-1920x1080.jpg', quality=90)
title(base(L, 760, 570, .62, .5), T, 34, 150, 96).save('store/y8/promo-760x570.jpg', quality=92)
title(base(L, 630, 500, .62, .5), T, 28, 128, 84).save('store/itch-cover.png')
title(base(P, 1080, 1920), T, 80, 270, 215).save('store/y8/promo-1080x1920.jpg', quality=90)
base(P, 512, 512, .5, .30, 1.7).save('store/y8/logo.png')
title(base(P, 800, 800, .5, .30, 1.0), T, 44, 170, 138).save('store/playgama-square.png')
