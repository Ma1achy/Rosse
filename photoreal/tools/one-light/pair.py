"""Truth, two rivals, and the light turned twice: pair.py SCENE CLOCK EXPOSURE A B -> out/r.png (a look for ourselves)"""
import sys
import numpy as np
from PIL import Image
from show import develop
n, t, ex, a, b = sys.argv[1:6]
w = 320
spp = {"lightning": 192, "dusk": 48}.get(n, 96)
p = sum(np.fromfile(f"out/truth-{n}-{t}-{w}-{spp}-{k}.f32", np.float32).reshape(-1, w, 4, 3) for k in (0, 1)) / 2
r = lambda h: np.fromfile(f"out/pic-{n}-{t}-{w}-{h}.f32", np.float32).reshape(-1, w, 3)
ims = [develop(x, float(ex)) for x in (p.sum(2), r(a), r(b), p[:, :, 3] * 3)]
Image.fromarray((np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])]).clip(0, 1) * 255).astype(np.uint8)).resize((1280, 720)).save("out/r.png")
