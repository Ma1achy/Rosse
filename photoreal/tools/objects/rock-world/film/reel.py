"""Develops the frames of a clip as they come and joins them with their sound.
python3 reel.py light NAME COUNT key=value...   frames out/NAME.0000.f32 + .aov, light, one exposure for all
python3 reel.py sound NAME COUNT [note=...]     frames out/NAME.0000.f32, the sound view with its key
Each frame's floats are removed once its picture stands. Then: ffmpeg joins out/NAME.wav when it is there."""
import sys, os, time, subprocess, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import develop as D
def one(a):
    kind, name, i, kv, note = a; p = f'out/{name}.{i:04d}'; o = p + '.png'
    if os.path.exists(o): return
    while not os.path.exists(p + ('.aov' if kind == 'light' else '.f32')): time.sleep(.5)
    if kind == 'light': im = D.image(D.eye(p, **kv))
    else: im = D.key_sound(D.image(D.sound(p, **kv)), note, kv.get('span', 42.))
    im.save(o + '.tmp.png', compress_level=1); os.rename(o + '.tmp.png', o)
    if i:
        for e in ('.f32', '.aov'):
            if os.path.exists(p + e): os.remove(p + e)
if __name__ == '__main__':
    kind, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); kv = dict(x.split('=', 1) for x in sys.argv[4:]); note = kv.pop('note', ''); jobs = int(kv.pop('jobs', 2)); kv = {k: float(v) for k, v in kv.items()}
    with Pool(jobs) as p: p.map(one, [(kind, name, i, kv, note) for i in range(n)], 1)
    c = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'out/{name}.%04d.png'] + (['-i', f'out/{name}.wav', '-c:a', 'aac', '-b:a', '192k', '-shortest'] if os.path.exists(f'out/{name}.wav') else []) + ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'out/{name}.mp4']; subprocess.run(c, check=True); print('joined', name)
