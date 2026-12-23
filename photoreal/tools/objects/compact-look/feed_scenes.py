"""Feeding binary scenes: `python feed_scenes.py OUT [names]`, W = width, SPP = rays per pixel side."""
import time
from feed import *

W_ = int(os.environ.get('W', 1600)); SPP = int(os.environ.get('SPP', 2)); EYE = eye_table(); _sky = []


def sky():
    if not _sky: _sky.append(Sky())
    return _sky[0]


def view(r, inc, lon, fov, target=(.4, 0, 0)):
    a, b = np.radians(inc), np.radians(lon); return Camera(np.array(target) + r * np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)]), target, fov, W_, W_ * 9 // 16)


def shot(s, c, white, gain=6e-5): w = light(EYE, white)[1]; return s.render(c, SPP, sky().turned(s.t), w * gain), w


def nova(t=0.): return System(.8, .32, 4., 2.5e17, kind='wd', t=t, hr=.035, shock=1., wind=.03, twd=30000., spray=5., mdot_tr=2e16)
def quiet(t=0.): return System(.8, .32, 4., 3e15, kind='wd', t=t, hr=.022, tau=2.2, shock=.25, flat=4300., rdisc=.8, spot=11500., spray=3., bulge=.7, over=.2, twd=15000.)
def hole(t=0.): return System(8., .7, 8., 2e18, lx=2.5e38 * .3, kind='bh', t=t, hr=.055, shock=.7, bulge=.8, warp=.035, wind=.25, spray=4., tex=.6, mdot_tr=2e17)
def hole_quiet(t=0.): return System(8., .7, 8., 1e15, lx=2e32, kind='bh', t=t, hr=.03, tau=3., flat=3900., rin=.03, rdisc=.8, shock=.2, spot=9500., spray=3., bulge=.7)
def nstar(t=0.): return System(1.4, .5, 5., 1e17, lx=1.2e37, kind='ns', t=t, hr=.06, shock=.6, bulge=1.1, warp=.05, wind=.12, spray=5.)


def nova_mid(): return *shot(nova(), view(3.0, 66, -62, 38), 7500), 'Dwarf nova in outburst, by eye: white dwarf 0.8, companion 0.32 solar masses, 4 hour orbit.'
def nova_near(): return *shot(nova(), view(1.05, 68, 62, 52, (.12, .06, 0)), 9500), 'The same disc from above the rim, where the stream lands.'
def quiet_mid(): return *shot(quiet(), view(3.3, 66, -62, 38), 5200), 'The same system between outbursts, 5 times longer exposure.'
def hole_mid(): return *shot(hole(), view(3.4, 66, -118, 36), 23000), 'Black hole (8 solar masses) feeding on a 0.7 solar mass star, in outburst, by eye.'
def hole_near(): return *shot(hole(), view(1.25, 74, 35, 50, (.1, .05, 0)), 23000), 'Low over the rim: irradiated outer disc, bulge and wind.'
def hole_far(): return *shot(hole(), view(13, 66, -118, 30), 21000), 'From five times farther.'
def hole_dim(): return *shot(hole_quiet(), view(3.4, 68, -118, 38), 5000), 'The same black hole system in quiescence: star and disc are about equally bright. Exposure 90 times longer.'
def nstar_mid(): return *shot(nstar(), view(3.0, 78, 142, 36), 21000), 'Neutron star binary seen near its disc plane: thick rim, bulge and warp.'


ALL = 'nova_mid nova_near quiet_mid hole_mid hole_near hole_far hole_dim nstar_mid'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or ALL:
        s = time.time(); im, w, note = globals()[n](); save('%s/%s.png' % (o, n), develop(im, w, scale=W_ / 1600), im / w if W_ > 1500 else None, note); print(n, '%.1fs' % (time.time() - s), 'max/white %.3g median %.3g' % (im.max() / w, np.median(im) / w), flush=True)
