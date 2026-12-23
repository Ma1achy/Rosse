"""Work a pixel, counted: LOOK_COUNT=1 OMP_NUM_THREADS=1 python count.py [-f] name...   One ray a pixel over the whole frame, background included; baking is listed apart.

Weights in operations: computed noise 120, cell set 1200, field sum 500 (about 12 a pole), box read 90, thread dab 80, thread write 12, tile read 50 (one 3D fetch), map read 25 (one cube fetch), and 80 for the ray, the
sphere, limb darkening and the final add of every pixel. Arithmetic of the march steps themselves is not counted: add about a third for the marched kinds.
Milliseconds are DERIVED, not measured: an M3 laptop's ten-core GPU has 4.1 million million operations a second on paper (from memory) and shaders of this sort reach about a third, so 2 ms over
3024 x 1890 pixels is about 470 operations a pixel, and 0.1 ms over 300 x 300 is about 1500."""
import sys, os, ctypes as ct, numpy as np
import scenes as Z
from look import LIB
FAST = '-f' in sys.argv; names = [n for n in sys.argv[1:] if n != '-f']; RATE = 1.35e12
if FAST: Z.fast_mode(size=512)
elif 'LOOK_Q' in os.environ: q = float(os.environ['LOOK_Q']); LIB.quality(ct.c_float(q)); Z.TH.SHARE = .35 if q < 1 else 1.
W = np.array([120, 1200, 500, 90, 80, 12, 50, 25.]); old = Z.Camera.__init__
def tally(): o = (ct.c_longlong * 9)(); LIB.tally(o); return np.array(o[:], float)
def one(self, *a, **k):
    k['ss'] = 1; old(self, *a, **k); one.n = max(one.n, self.w * self.h)
Z.Camera.__init__ = one; bake = Z.Look.bake
def baked(self, *a, **k): c = tally(); one.keep = getattr(one, 'keep', 0) + c; bake(self, *a, **k); tally()
Z.Look.bake = baked
if __name__ == '__main__':
    print('view          noise  cells  field  boxes   dabs writes  tiles   maps    operations a pixel   ms full screen (derived)   maps to bake, million operations')
    for n in names:
        tally(); one.n = 0; one.keep = 0; s = float(os.environ.get('COUNT_Z', .14)); getattr(Z, 'v_' + n)(s); c = tally() + one.keep; t = c[:8] / one.n; ops = float(t @ W) + 80; print(f'{n:12s}' + ''.join(f'{x:7.1f}' for x in t) + f'   {ops:12,.0f}   {ops * 3024 * 1890 / RATE * 1e3:12.1f}   {c[8] / 1e6:10,.0f}', flush=True)
