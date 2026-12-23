"""Makes gains.json: python3 calibrate.py OUT kinds... Draws the whole tree and both sizes of cells, twice, and corrects body and light of the cells until they agree."""
import json, os, subprocess, sys
import numpy as np
from develop import load
here = os.path.dirname(os.path.abspath(__file__)); out, kinds = sys.argv[1], sys.argv[2:]; lum = np.array([.2126, .7152, .0722]); path = here + '/gains.json'
def draw(names): subprocess.run([here + '/drafts.sh', out, ' '.join(names), 'size=300x300', 'spp=10', 'clean=0'], check=True, stdout=subprocess.DEVNULL)
def see(n, l):
    a, _ = load(f'{out}/level-{n}-{l}.raw'); h = a.shape[0]; a = a[int(h * .04):int(h * .6)]; sky = np.clip(a[..., 3] / 1e6, 0, 1); edge = a[:, :8, :3].mean(1, keepdims=True); c = (1 - sky).sum(); return c, float(((a[..., :3] - edge * sky[..., None]).sum((0, 1)) @ lum) / c)
g = json.load(open(path)) if os.path.exists(path) else {}
for n in kinds: g.setdefault(n, [1, 1, 1, 1])
json.dump(g, open(path, 'w')); draw([f'level-{n}-0' for n in kinds]); ref = {n: see(n, 0) for n in kinds}
for turn in range(3):
    draw([f'level-{n}-{l}' for n in kinds for l in (4, 5)]); print('turn', turn, end=': ')
    for n in kinds:
        for l, i in ((4, 0), (5, 2)):
            c, b = see(n, l); rc, rb = c / ref[n][0], b / ref[n][1]; print(f'{n}{l} {rc:.2f}/{rb:.2f}', end='  ')
            if turn < 2: g[n][i] = round(float(np.clip(g[n][i] * rc ** -1.8, .2, 3)), 3); g[n][i + 1] = round(float(np.clip(g[n][i + 1] / rb, .3, 1.6)), 3)
    print(); json.dump(g, open(path, 'w'))
