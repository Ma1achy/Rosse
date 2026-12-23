"""Neutron star scenes. Each returns (linear picture, white level, caption). `python ns_scenes.py OUT [names]`, W = width."""
import time
from ns import *

W_ = int(os.environ.get('W', 1600)); SPP = int(os.environ.get('SPP', 2)); KEV = U.KEV / U.KB
SOFT = xray_table([(.2, .5), (.5, 1.), (1., 2.5)], .13)          # isolated stars
MID = xray_table([(.5, 2.), (2., 5.), (5., 12.)], 1.7)           # accreting stars and bursts
HARD = xray_table([(2., 10.), (10., 30.), (30., 100.)], 9.)      # magnetar flares
EYE = eye_table(); _sky = []


def sky():
    if not _sky: _sky.append(Sky())
    return _sky[0]


def cam(eye, fov, target=(0, 0, 0), up=(0, 0, 1)): return Camera(eye, target, fov, W_, W_ * 9 // 16, up)
def polar(r, colat, lon): a, b = np.radians(colat), np.radians(lon); return r * np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])


# The hot regions follow the published shape of PSR J0030+0451: a small spot and a long crescent, both in the far hemisphere.
CAPS = [cap(2.23, .45, .14, 1.9e6, toward=1.2, squash=1.25), cap(2.45, 2.75, .60, 1.75e6, toward=.35, shift=.17, inner=.54)]


def star(c, tab, white_T, sky_gain, caps=CAPS, **k):
    p = params(**k); w = light(tab, white_T)[1]; p[IX['sky']] = w * sky_gain
    return render(c, p, caps, tab, SPP, 0., 7, sky()), w


def crust_near(): im, w = star(cam(polar(2.1, 118, 8), 62, target=(.25, -.1, -.35)), SOFT, 1.15e6, 4e-4, spin=.1, t=.3); return im, w, 'Neutron star from 13 km up. Soft X-rays: 0.2-0.5, 0.5-1, 1-2.5 keV as red, green, blue.'
def crust_mid(): im, w = star(cam(polar(6.2, 108, 22), 50), SOFT, 1.15e6, 4e-4, spin=.1, t=.3); return im, w, 'The same star from 60 km. 75% of its surface is in view; stars behind are bent round it (sky exposed longer).'
def crust_far(): im, w = star(cam(polar(34, 100, 30), 26, target=(0, 4, 0)), SOFT, 1.2e6, 6e-5, spin=.1, t=.3); return im, w, 'From 400 km.'
def crust_eye(): im, w = star(cam(polar(6.2, 108, 22), 50), EYE, 1.15e6, 4e-4, spin=.1, t=.3); return im, w, 'By eye: every part is blue-white and light follows T, so the pattern is mild.'


def burst(t, c=None, spin=300., white=1.35e7):
    """A type I burst at t seconds: front at about 1 radius per second from an ignition point near 35 degrees north."""
    c = c or cam(polar(6.4, 76, 28), 40); p = params(t=t, spin=0., fl_on=1, fl_ang=.12 + 1.25 * t, fl_lon=.35, fl_lat=.62, fl_T=2.35e7, fl_cool=5., fl_vort=1., Tp=6e6, Tq=.85, kq=.2, small=.3, tilt=.1,
                                          d_on=1, rin=2.3, rout=14., hr=.035, Td=6.5e6, tex=.6)
    w = light(MID, white)[1]; p[IX['sky']] = w * 6e-5; return render(c, p, (), MID, SPP, 19., 5, sky()), w


def burst_1(): return *burst(.55), 'X-ray burst, 0.55 s after ignition: the burning front crosses the ocean of fuel. 0.5-2, 2-5, 5-12 keV.'
def burst_2(): return *burst(1.35), 'The same burst at 1.35 s. Ash cools behind the front.'


def swell():
    c = cam(polar(52, 66, 28), 42); p = params(t=2.4, env_on=1, env_r=5.5, env_T=8e6, Tp=2e7, Tq=.95, kq=0, small=.1, d_on=1, rin=9., rout=32., hr=.03, Td=3.6e6, tex=.6)
    w = light(MID, 7e6)[1]; p[IX['sky']] = w * 6e-5; return render(c, p, (), MID, SPP, 45., 5, sky()), w, 'Radius expansion: radiation lifts the photosphere to about 65 km. A real, soft-edged atmosphere for a few seconds.'


def flare():
    c = cam(polar(9., 70, -62), 40, target=(-.5, -.3, 0)); p = params(t=.4, tilt=.5, Tp=7e6, Tq=.6, small=1., fb_on=1, fb_L=2.5, fb_phi=-2.3, fb_w=.62, fb_T=1.15e8, crack=1., crack_T=6e7, j_closed=0)
    w = light(HARD, 9e7)[1]; p[IX['sky']] = w * 6e-5; return render(c, p, (), HARD, SPP, 5.5, 6, sky()), w, 'Magnetar giant flare: a fireball of pairs held by closed field lines. 2-10, 10-30, 30-100 keV.'


def accrete(t=0., c=None):
    c = c or cam(polar(13, 66, -38), 42); p = params(t=t, spin=0., tilt=.42, d_on=1, rin=4.4, rout=15., hr=.045, Td=5e6, tex=.6, fun_on=1, fun_w=.15, fun_a=2.2, fun_e=1.05e7, Tp=5e6, Tq=.8, small=.4, kq=.2)
    hot = [cap(.42, .0, .52, 2.9e7, toward=-np.pi / 2, shift=.13, inner=.40, ragged=.3), cap(np.pi - .42, np.pi, .52, 2.9e7, toward=np.pi / 2, shift=.13, inner=.40, ragged=.3)]
    w = light(MID, 9e6)[1]; p[IX['sky']] = w * 6e-5; return render(c, p, hot, MID, SPP, 20., 5, sky()), w


def feeding(): return *accrete(), 'Accreting pulsar: field lines cut the disc off and guide its gas to arcs near the poles.'


def magneto():
    c = cam(polar(9, 74, -35), 44); p = params(spin=30., t=0., tilt=.8, Tp=1.6e6, Tq=.6, Rlc=131., j_open=1., j_closed=.04, strands=1.1); w = light(SOFT, 1.5e6)[1]
    p[IX['j_open']] = w * .7; p[IX['j_closed']] = w * .10; p[IX['sky']] = w * 6e-5
    return render(c, p, CAPS, SOFT, SPP, 14., 6, sky()), w, 'Young pulsar: light of pairs on the last open field lines, drawn as sent in all directions.'


def pulsar_wind(t=0., c=None, lift=1.):
    import wind
    c = c or cam(polar(7.5, 62, -35), 42); w = 1.; im = wind.render(c, t, 1.05, SPP, sky(), 6e-5 * lift)
    return im, w


def pulsar_far(): return *pulsar_wind(c=cam(polar(24, 66, -35), 42)), 'The striped wind from 24 light cylinders.'
def pulsar_mid(): return *pulsar_wind(), 'A 33 ms pulsar out to its light cylinder (1600 km) and beyond: the folded current sheet. X- and gamma-ray light of pairs.'


ALL = 'pulsar_mid pulsar_far crust_near crust_mid crust_far crust_eye burst_1 burst_2 swell flare feeding magneto'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or ALL:
        s = time.time(); im, w, note = globals()[n](); save('%s/%s.png' % (o, n), develop(im, w, scale=W_ / 1600), im / w if W_ > 1500 else None, note); print(n, '%.1fs' % (time.time() - s), 'max/white %.3g median %.3g' % (im.max() / w, np.median(im) / w), flush=True)
