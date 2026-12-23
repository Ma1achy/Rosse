"""Operations per pixel, counted: LOOK_COUNT=1 OMP_NUM_THREADS=1 python count.py name...  One sub-ray per pixel, background pixels included."""
import sys
import scenes as Z
from look import LIB
import ctypes as ct, os, numpy as np
LIB.quality(ct.c_float(float(os.environ.get('LOOK_Q', 1)))); Z.TH.SHARE = .35 if float(os.environ.get('LOOK_Q', 1)) < 1 else 1.

old = Z.Camera.__init__
def one(self, *a, **k): k['ss'] = 1; old(self, *a, **k); Camera.n = self.w * self.h; tally()
def tally(): o = (ct.c_longlong * 6)(); LIB.tally(o); return np.array(o[:], float)
Camera = Z.Camera; Camera.__init__ = one
bake = Z.Look.bake
def baked(self, *a, **k): bake(self, *a, **k); b = tally(); print(f'   baking: {b[2] / 1e6:.0f} million field sums')
Z.Look.bake = baked
print('view            noise   cells   field   boxes    dabs  writes   about operations a pixel (noise 120, cell set 1200, field sum 60 with a baked map or 12 a pole, box read 90, dab 80, write 12)')
for n in sys.argv[1:]: tally(); getattr(Z, 'v_' + n)(float(os.environ.get('COUNT_Z', .07))); c = tally() / Camera.n; print(f'{n:12s} {c[0]:8.0f} {c[1]:7.1f} {c[2]:7.0f} {c[3]:7.0f} {c[4]:7.1f} {c[5]:7.0f}   {(c[0] * 120 + c[1] * 1200 + c[2] * 60 + c[3] * 90 + c[4] * 80 + c[5] * 12) / 1e3:8.0f} thousand', flush=True)
