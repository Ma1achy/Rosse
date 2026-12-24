"""film.py DIR gain [out.mp4 fps | sheet.png columns]: develops every frame with one exposure."""
import sys, glob, subprocess, importlib.util as U, os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); q = U.spec_from_file_location('dev', here + '/../cinematic-light/develop.py'); dev = U.module_from_spec(q); sys.modules['dev'] = dev; q.loader.exec_module(dev)
def one(a): f, g = a; x, m = dev.load(f); Image.fromarray(dev.develop(x, dev.Film(white=m['white'], gain=g, grain=.004))).save(f[:-4] + '.png')
if __name__ == '__main__':
    d, g, out, n = sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]); fs = sorted(glob.glob(d + '/*.raw'))
    with ProcessPoolExecutor(4) as p: list(p.map(one, [(f, g) for f in fs]))
    if out.endswith('.mp4'): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(n), '-i', d + '/%04d.png', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', out], check=True)
    else:
        a = [Image.open(f[:-4] + '.png') for f in fs]; w, h = a[0].size; s = Image.new('RGB', (n * w, (len(a) + n - 1) // n * h))
        for i, x in enumerate(a): s.paste(x, (i % n * w, i // n * h))
        s.save(out)
