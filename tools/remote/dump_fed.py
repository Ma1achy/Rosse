import sys; sys.path.insert(0, '.')
import star3 as S, star2 as S2, scenes2 as SC, numpy as np, os
from star3 import *
o = sys.argv[1]; os.makedirs(o, exist_ok=True); got = {}
def render(self, cam, tab, gain, spp=None):
    s = self.sys; self.N.disc = 0.; s.set(tau=0., st_tau=0., spray=0., bulge=0., wind=0.); c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, 1); im = np.zeros((cam.h, cam.w, 3), np.float32); see = np.zeros((cam.h, cam.w), np.float32); n = np.zeros(2); m = s.maps(0., None, tab); t = arr(self.tmap); sm = S2.CMap(t[1], *self.tmap.shape)
    S2.SLIB.star(ct.byref(self.N), ct.byref(s.P), ct.byref(m), ct.byref(sm), ct.byref(c), im.ctypes.data_as(fp), see.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); self.steps = (n[0], 0)
    T = 500 * 2e7**(np.arange(2701) / 2700); lt = np.clip((np.log10(np.maximum(T, 502.)) - LT0) * ((NT - 1) / (LT1 - LT0)), 0, NT - 1.0001); i = lt.astype(int); f = (lt - i)[:, None]; row = np.asarray(tab)[i] * (1 - f) + np.asarray(tab)[i + 1] * f
    got.update(im=im, light=np.concatenate([row, 0 * f], 1).astype(np.float32)); return im
S2.Pulsar.render = render
for n, v in {'x-ray-pulsar': 'column_mid', 'x-ray-pulsar-column': 'column_near'}.items():
    getattr(S, v)(); np.save(f'{o}/{n}.npy', got['im']); got['light'].tofile(f'{o}/{n}.light'); print(n, got['im'].shape, got['im'].max((0, 1)), flush=True)
