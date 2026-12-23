"""Light to picture with planet-air's camera (glare, film), exposed by the light that falls on the camera (terrain/exposure.ts's rule, worked out by the march).
python3 develop.py IN.lin OUT.png [ev=0] [glare=1] [wb=5500] [fov=60] [stars=0] [key=0] [eye=0] [grad=TOP:BOTTOM:STOPS] [tele=0]
tele: share of light in the sharp inner blur of a long lens (0.3 for a sun filling the view)
grad: a graduated grey filter before the lens, as landscape photographers use: STOPS darker above TOP, clear below BOTTOM (shares of the picture's height)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'planet-air'))
import importlib.util, numpy as np
_s = importlib.util.spec_from_file_location('airdev', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'planet-air', 'develop.py')); D = importlib.util.module_from_spec(_s); _s.loader.exec_module(D)
def key_of(p): return 1 / float(open(p + '.key').readline())
def picture(p, ev=0., glare=1., wb=5500., fov=60., stars=0., key=None, eye=False, grad=None, tele=0.):
    I = D.load(p)
    if grad: a, b, k = map(float, grad.split(':')); t = np.clip(((np.arange(I.shape[0]) + .5) / I.shape[0] - a) / (b - a), 0, 1); I = I * (2. ** (-k * (1 - t * t * (3 - 2 * t))))[:, None, None]
    return D.develop(I, fov=fov, ev=ev, glare=glare, wb=wb, star=stars, key=key or key_of(p), eye=eye, tele=tele)
if __name__ == '__main__':
    kv = dict(a.split('=') for a in sys.argv[3:]); g = lambda k, d: float(kv.get(k, d)); D.save(picture(sys.argv[1], g('ev', 0), g('glare', 1), g('wb', 5500), g('fov', 60), g('stars', 0), g('key', 0) or None, g('eye', 0) > 0, kv.get('grad'), g('tele', 0)), sys.argv[2])
