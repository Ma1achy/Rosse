"""Prints a linear picture through the shared developing step (../cinematic-light/develop.py). develop.py IN.f32 OUT.png [key=value ...]
Extra keys: ev = stops from sunlit white (a facing white sheet in full sun, 133 klx, prints 1.2 stops over grey at ev 0); scale = width of the PNG."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../cinematic-light')
import develop as D
from PIL import Image
def read(p): b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[8:], '<f4').reshape(h, w, 3).astype(float)
def show(a, out, keys):
    k = dict(x.split('=') for x in keys); ev = k.pop('ev', None); w = int(k.pop('scale', 0)); f = D.options([f'{a}={b}' for a, b in k.items()]); f.setdefault('white', 'space'); f.setdefault('grain', .006); f.setdefault('glare', .010)
    if ev is not None: f['gain'] = .18 / (133 / np.pi * .8) * 2 ** (1.2 + float(ev))
    im = D.develop(a, D.Film(**f)); print(out.split('/')[-1], 'gain %.4g' % D.develop.gain, {a: round(b, 3) for a, b in D.spread(im).items()}); im = Image.fromarray(im)
    if w: im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
    im.save(out)
if __name__ == '__main__': show(read(sys.argv[1]), sys.argv[2], sys.argv[3:])
