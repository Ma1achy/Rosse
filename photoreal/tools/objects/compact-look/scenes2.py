"""Second-pass binary scenes: `python scenes2.py OUT [names]`; W = width, SPP = rays per pixel side."""
import time
from feed2 import *
import develop as D  # stars-look's eye glare and film

W_ = int(os.environ.get('W', 1920)); SPP = int(os.environ.get('SPP', 2)); _sky = []


def sky():
    if not _sky: _sky.append(Sky())
    return _sky[0]


def view(r, inc, lon, fov, target=(.4, 0, 0)): a, b = np.radians(inc), np.radians(lon); return Camera(np.array(target) + r * np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)]), target, fov, W_, W_ * 9 // 16)


def nova(**k): return System(.81, .55, 6.6, 1.7e17, **{**dict(kind='wd', t2=4500., hr=.035, shock=.8, wind=.03, Twd=30000., spray=5., mdot_tr=2e16), **k})
def quiet(**k): return System(.81, .55, 6.6, 3e15, **{**dict(kind='wd', t2=4500., hr=.022, tau=2.2, shock=.25, flat=4100., rdisc=.8, spot=11500., spray=3., bulge=.7, over=.2, Twd=15000., tex=.7, line=.3), **k})
def hole(**k): return System(8., .7, 8., 2e18, **{**dict(lx=7.5e37, kind='bh', hr=.055, shock=.6, bulge=.8, warp=.035, wind=.20, spray=4., mdot_tr=2e17, line=.02), **k})
def wide(**k): return System(7., 2.3, 62., 1.2e18, **{**dict(lx=1.5e37, kind='bh', hr=.05, shock=.6, bulge=.8, warp=.03, wind=.10, spray=4., mdot_tr=3e17, t2=6300., line=.05), **k})
def nstar(**k): return System(1.4, .5, 5., 1e17, **{**dict(lx=1.2e37, kind='ns', hr=.06, shock=.6, bulge=1.1, warp=.05, wind=.12, spray=5.), **k})


def polar_wd(**k): b = LK.unit(np.array([.42, .30, 1.])); return System(.75, .25, 3.1, 1e15, **{**dict(kind='wd', t2=3300., hr=.02, tau=0., wind=0., spray=0., Twd=22000., mag=.30, mag_x=b[0], mag_y=b[1], mag_z=b[2], st_T=6500., st_tau=.5, line=.22, over=0., shock=0., bulge=0.), **k})
XB = xray_table([(.3, 1.2), (1.2, 4.), (4., 12.)], .50)                                # soft, middle and hard X-rays as red, green, blue
def near_hole(**k): return System(8., .7, 8., 4e17, **{**dict(lx=0., kind='bh', hr=.055, shock=0., bulge=0., wind=0., spray=0., st_tau=0., levels=3, tex=.75, heat=.13, dtex=1.2, tau=60., line=0.), **k})


def hole_view(name, spp=None, t=0., cam=None, shutter=0.):
    """Close to the hole: lengths in GM/c2 for the camera, light paths bent, gas at orbital speed. `t` in GM/c3."""
    from ns import lens_images
    r, inc, fov, wt, stops, band, up = dict(hole_near=(46., 80, 50, 4.6e6, 2.0, XB, 0), hole_skim=(24., 81.5, 70, 4.6e6, 1.9, XB, 1.), hole_eye=(46., 80, 50, None, .7, None, 0), hole_ring=(70., 62, 40, 4.6e6, 2.2, XB, 0))[name] if cam is None else cam
    s = near_hole(hr=.055, shutter=shutter); M = s.P.M; s.set(t=t * M**1.5 / s.P.gm + 0., levels=3); s.set(hr=.07)   # H / r at the rim scales as r^(1/8): about 0.02 at 10 GM/c2
    a = np.radians(inc); c = Camera(np.array([-r * np.sin(a) * np.cos(.5), -r * np.sin(a) * np.sin(.5), r * np.cos(a)]) * M, (0, 0, up * M), fov, W_, W_ * 9 // 16)
    tab = EYE if band is None else band; wt = wt or float(np.interp(0, [0, 1], [3e6, 1])); w = light(tab, wt)[1]; im = s.render(c, spp or SPP, sky(), w * 6e-6, tab=tab, lens=lens_images(.5, r / 2.)); s.cam = c; return s, c, im, w, stops


#        system, camera, white temperature, stops, white balance, sky, caption
VIEWS = dict(
    nova_mid=(nova, lambda: view(3.0, 66, -62, 38), 9000, 3.5, 9500, 'Dwarf nova late in outburst, by eye: white dwarf 0.8, companion 0.55 solar masses, 6.6 hour orbit'),
    nova_near=(nova, lambda: view(1.05, 68, 62, 52, (.12, .06, 0)), 9000, 3.0, 8800, 'The same disc from above the rim, where the stream lands'),
    quiet_mid=(quiet, lambda: view(3.0, 66, -62, 38), 5200, 1.9, 6200, 'The same system between outbursts'),
    wide_mid=(wide, lambda: view(3.0, 66, -118, 38), 12000, 2.7, 10000, 'Black hole (7 solar masses) feeding on a subgiant (2.3 solar masses), 2.6 day orbit'),
    nova_star=(nova, lambda: view(1.45, 80, -78, 50, (.62, 0, .0)), 5200, 1.5, 6000, 'The same system with the spotted companion near: K dwarf, 4500 K, spun up to a 6.6 hour turn'),
    polar_mid=(polar_wd, lambda: view(2.1, 72, -70, 42, (.42, 0, 0)), 4300, 1.9, 6000, 'Magnetic white dwarf with no disc: the field catches the stream and leads it to the poles'),
    polar_near=(polar_wd, lambda: view(.62, 74, -50, 52, (.07, 0, .03)), 5200, 1.7, 7500, 'The curtain of falling gas'),
    hole_mid=(hole, lambda: view(3.2, 66, -118, 36), 17000, 1.0, 9000, 'Black hole (8 solar masses) feeding on a 0.7 solar mass star, in outburst'),
)


HOLE = dict(hole_near='Round the hole, from 46 GM/c2: X-rays 0.3-1.2, 1.2-4, 4-12 keV as red, green, blue. The far side of the disc is bent up over the hole; the left side comes toward us.', hole_eye='The same by eye: blue-white, and the one-sidedness is milder', hole_ring='From farther and higher', hole_skim='Skimming the disc')


def shot(name, **k):
    if name in HOLE: s, c, im, w, stops = hole_view(name, **k); return s, c, im, w, stops, None, HOLE[name]
    s, c, wt, stops, wb, note = VIEWS[name]; s = s(**k); c = c(); w = light(EYE, wt)[1]; im = s.render(c, SPP, sky(), w * 2e-4); return s, c, im, w, stops, wb, note


_UN2 = np.linalg.inv(D.MIX * .6 + np.eye(3) * .4)      # the dye set these views were finished with; stars-look has since moved to a stronger one
def _film(x, contrast):
    was = D.UN; D.UN = _UN2
    try: return D.film(x, contrast)
    finally: D.UN = was


def film2(x, keep=.75, contrast=1.05, vivid=1.):
    """Film curve with the eye's colour kept: part of each colour follows its own dye layer (highlights bleach), part keeps the ratio of the
    linear light, so a 5000 K surface prints as orange beside a 12000 K one as it is, not as beige. Bleaching wins above three stops over grey."""
    y = x @ D.LUM; x = np.maximum(y[..., None] + vivid * (x - y[..., None]), .02 * y[..., None] + 1e-9)      # 1: print the light's own colour ratios (within 7 %, tested); more would flatter
    y = x @ D.LUM; lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055)**2.4); srgb = lambda v: np.where(v <= .0031308, 12.92 * v, 1.055 * np.maximum(v, 1e-9)**(1 / 2.4) - .055)
    a = lin(_film(x, contrast)); g = lin(_film(np.repeat(y[..., None], 3, -1), contrast)); r = x / y[..., None]; b = g * r; top = b.max(-1, keepdims=True); over = np.maximum(top - 1, 0) / np.maximum(top - g, 1e-6); b = b + (g - b) * np.clip(over, 0, 1)
    k = keep * np.clip(1.25 - y / 1.8, 0, 1)[..., None]; return np.clip(srgb(a * (1 - k) + b * k), 0, 1)


def show(im, w, stops, wb, c, glare=1.): wbv = np.array(light(EYE, wb)) if wb else np.ones(3); x = im / (wbv / (wbv @ D.LUM)) / w * .18 * 2.**stops; return film2(D.glare(x, np.degrees(c.pix), glare) if glare else x)


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or [*VIEWS, *HOLE]:
        t0 = time.time(); s, c, im, w, stops, wb, note = shot(n); D.save('%s/%s.png' % (o, n), show(im, w, stops, wb, c), note if W_ > 1500 else None)
        if W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'steps %.0f in gas %.0f' % s.steps, 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
