"""photo.py DIR name...: develops shots of the coast: exposure a photographer would choose, daylight film (the colour of the hour stays)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from develop import *
EV = dict(storm=-.25, stack=-.25, strand=-.35, shingle=-.3, cove=-.15, pool=-.1)
if sys.argv[1] == '--clip':   # frames DIR/NAME-0000.lin ...: every frame exposed like the first
    import glob; r = np.random.default_rng(0)
    for n in sys.argv[3:]:
        keep = {}
        for f in sorted(glob.glob(f'{sys.argv[2]}/{n}-????.lin')): L, card, px = load(f); im = develop(L, card, px, ev=EV.get(n, 0.), wb=.3, fixed=keep); Image.fromarray(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1')).save(f[:-4] + '.png')
    sys.exit()
for n in sys.argv[2:]:
    p = f'{sys.argv[1]}/{n}.lin'
    if not os.path.exists(p): continue
    L, card, px = load(p); im = develop(L, card, px, ev=EV.get(n.replace('-old', ''), 0.), wb=.3); r = np.random.default_rng(0); Image.fromarray(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1')).save(f'{sys.argv[1]}/{n}.png')
