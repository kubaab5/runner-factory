import numpy as np, json, base64, sys; from PIL import Image
EM = 6.0; F = [l.split() for l in open('data/hq/faces.txt')]; out = {}
for l in open('data/hq/sizes.txt'):
    z, w, h = map(int, l.split()); a = np.fromfile(f'data/hq/lm{z}.raw', np.float32).reshape(h, w, 3); print(z, 'p50 %.3f p99 %.2f' % (np.percentile(a[a > 0], 50), np.percentile(a, 99))); Image.fromarray((np.sqrt(np.clip(a / EM, 0, 1)) * 255 + .5).astype(np.uint8)).save(f'public/lm{z}.webp', quality=93, method=6)
json.dump(dict(em=EM, faces=[[int(f[0]), int(f[1]), int(f[2])] + [round(float(x), 5) for x in f[3:]] for f in F]), open('public/faces.json', 'w'), separators=(',', ':'))
P = []
for l in open('data/hq/probes.txt'):
    t = l.split(); v = np.array(t[7:], np.float32); P.append(dict(lo=[float(x) for x in t[1:4]], n=[int(x) for x in t[4:7]], d=base64.b64encode(np.where(v < 0, 255, np.minimum(254, np.sqrt(np.clip(v / EM, 0, 1)) * 255)).astype(np.uint8).tobytes()).decode()))
json.dump(P, open('public/probes.json', 'w'), separators=(',', ':'))
