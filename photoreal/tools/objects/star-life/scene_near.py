"""python scene_near.py width [name]: the bloom close to the surface."""
import sys, time; from arc import *; import scenes as SC
def near(w, h, ss=2, cover=.36, n=2600, t=0., tilt=.80, steps=72, days=0.):
    L = sun(t=t); M = Mat(L, cover, days=days); m0, ax, s = SC.region(L, 0); m = unit(m0 + .10 * np.cross(m0, ax)); cam = SC.over_view(m, ax, .26, 44, w, h, tilt=tilt, ss=ss); C = Close(M, m, .19, n=n, hi=1.55, deep=1.25); ph = L.photosphere(cam, .2)[..., :3]; v = C.view(cam, steps); return L, cam, (ph * v[..., :1] + L.white * v[..., 2:3])
if __name__ == '__main__':
    w = int(sys.argv[1]); name = sys.argv[2] if len(sys.argv) > 2 else 'near'; L, cam, im = near(w, w * 5 // 8); np.save(OUT + f'/{name}.npy', im.astype(np.float32)); D.save(OUT + f'/{name}.png', D.develop(im, 1.55, L.white.max(), cam.deg * .5, .8, 1.2, fill=True))
