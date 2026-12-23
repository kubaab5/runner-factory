# lays the game's own sounds under a filmed clip: python3 mix.py <name> <out.mp4>
import json, subprocess, sys
n, out = sys.argv[1:3]; d = json.load(open(f'/tmp/film/{n}_sfx.json')); A = 'public/audio/'
inp = ['-i', f'/tmp/film/{n}_v.mp4', '-stream_loop', '-1', '-i', A + 'music.ogg']; f = [f'[1:a]atrim=0:{d["dur"]},volume=0.42,afade=t=out:st={d["dur"]-1.2}:d=1.2[m]']; labs = '[m]'
ev, last = [], {}
for t, k, v, r in d['sfx']:
    if t - last.get(k, -9) < 0.12: continue
    last[k] = t; ev.append((t, k, v, r))
for i, (t, k, v, r) in enumerate(ev):
    inp += ['-i', f'{A}{k}.ogg']; f.append(f'[{i+2}:a]aresample=44100,asetrate={int(44100*r)},aresample=44100,volume={v},adelay={int(t*1000)}:all=1[s{i}]'); labs += f'[s{i}]'
f.append(f'{labs}amix=inputs={len(ev)+1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(d['dur']), '-movflags', '+faststart', out], check=True)
