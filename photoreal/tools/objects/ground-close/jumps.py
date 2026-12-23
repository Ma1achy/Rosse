"""Develops a clip's frames and looks for jumps: python3 jumps.py FOLDER. Each frame is enlarged to the scale of the next and compared, coarse shapes only."""
import sys, glob, numpy as np
from multiprocessing import Pool
from PIL import Image
from develop import load, film
def one(p): a, m = load(p); i = film(a, m); Image.fromarray(i).save(p[:-3] + 'png'); return i
if __name__ == '__main__':
    f = sorted(glob.glob(sys.argv[1] + '/*.raw')); n = len(f)
    with Pool(3) as q: fr = q.map(one, f)
    t = np.arange(n) / (n - 1); t = t + .03 * np.sin(2 * np.pi * t) / (2 * np.pi); d = 1500 * (.1 / 1500) ** t; out = []; light = [x.mean() for x in fr]
    for k in range(n - 1):
        h, w, _ = fr[k].shape; r = d[k + 1] / d[k]; a = Image.fromarray(fr[k]).crop((int(w * (1 - r) / 2), int(h * (1 - r) / 2), int(w * (1 + r) / 2), int(h * (1 + r) / 2))).resize((48, 30), Image.BOX); b = Image.fromarray(fr[k + 1]).resize((48, 30), Image.BOX); out.append(np.abs(np.asarray(a, float) - np.asarray(b, float)).mean())
    o = np.array(out); m = np.median(o); l = np.abs(np.diff(light)); print(f'{n} frames; change between neighbours (0..255): median {m:.1f}, 95 % {np.percentile(o, 95):.1f}, worst {o.max():.1f} at {d[o.argmax()]:.2f} m; mean light: worst step {l.max():.1f} at {d[l.argmax()]:.2f} m'); w = [(round(d[k], 2), round(o[k], 1)) for k in np.argsort(-o)[:6]]; print('largest:', w)
