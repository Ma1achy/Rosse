"""Third-pass binary scenes and film: `python scenes3.py OUT [names]`; W = width, SPP = rays per pixel side. The hole and the magnetic curtain stay in scenes2.py."""
from scenes2 import *
import scenes2 as S2

DAY = 6500.      # white of the print: daylight, as on a real camera. The second pass balanced on the disc itself, which is why every disc looked grey.


def nova(mdot=3.2e17, **k): return System(.81, .55, 6.6, mdot, **{**dict(kind='wd', t2=4100., Twd=30000., mdot_tr=2e16, skin=2., fine=1., st_w=.030, st_tau=3.5, hr=.024, tex=.20, dtex=.35, heat=.05, bulge=.45, spray=2., shock=1., wave=.42, soft=1., over=0., wind=.006, layer=1., levels=3, line=.05), **k})
def quiet(**k): return S2.quiet(**{**dict(spot=9000., t2=4100., skin=2., fine=1., st_w=.026, st_tau=3., hr=.018, tau=2.6, tex=.26, dtex=.4, heat=.06, bulge=.35, shock=.12, soft=1., spray=1.2, levels=3, line=.10), **k})
def polar(**k): return S2.polar_wd(**{**dict(lx=1.3e32, skin=2., fine=1., st_w=.022, st_tau=1.6), **k})


def film3(x, keep=.62, dye=1.5):
    """A long-shouldered print. Mid grey sits on 0.18 with a slope of 1.65 there; one and a half stops above it the slope eases to 0.72, so light three hundred
    times mid grey is still below paper white and the inner disc keeps its shape. Colour keeps the light's own ratios up to mid tones and `keep` of its strength at full white: bright blue prints as blue-white, not white.
    `dye` is the saturation of the film itself (slide film; 1 = a colorimeter). It acts on every colour alike and is the only liberty taken here."""
    y = np.maximum(x @ D.LUM, 1e-9); u = np.log(y / .18); u = 1.65 * u - (1.65 - .72) * .35 * np.logaddexp(0, (u - 1.1) / .35); d = 1 / (1 + (.82 / .18) * np.exp(-u)); r = np.maximum(1 + dye * (np.maximum(x, 0) / y[..., None] - 1), 0); c = 1 - (1 - keep) * np.clip((d - .30) / .70, 0, 1)**1.3
    b = d[..., None] * (1 + (r - 1) * c[..., None]); top = b.max(-1); over = np.clip((top - 1) / np.maximum(top - d, 1e-6), 0, 1)[..., None]; b = np.maximum((.7 * (b + (d[..., None] - b) * over)) + .3 * b / np.maximum(top, 1)[..., None], 0)      # colours too bright for paper: seven tenths give up colour, the rest light
    return np.where(b <= .0031308, 12.92 * b, 1.055 * np.maximum(b, 1e-9)**(1 / 2.4) - .055)


def show3(im, w, stops, wb, c, glare=1., keep=.62):
    v = np.array(light(EYE, wb)) if wb else np.ones(3); x = im / (v / (v @ D.LUM)) / w * .18 * 2.**stops; return film3(D.glare(x, np.degrees(c.pix), glare) if glare else x, keep)


#        system, camera, reference temperature, stops, caption
VIEWS3 = dict(
    nova_mid=(nova, lambda: view(3.0, 62, -62, 38), 6000, 2.2, 'Dwarf nova in outburst, by eye, daylight white: white dwarf 0.81, companion 0.55 solar masses, 6.6 hour orbit'),
    nova_near=(nova, lambda: view(1.05, 58, 62, 52, (.12, .06, 0)), 6000, .4, 'The same disc from above: two spiral waves raised by the companion, hot blue centre, cooler rim'),
    nova_star=(nova, lambda: view(1.45, 80, -78, 50, (.62, 0, .0)), 4600, 1.5, 'The companion: K dwarf of 4100 K, spun up to a 6.6 hour turn, its near face heated by the disc'),
    donor_near=(nova, lambda: view(.30, 78, -104, 50, (.72, 0, -.10)), 5200, .8, 'Above the nose of the companion: the heated gas of the near side, its true granules and the edge of the hot face'),
    quiet_mid=(quiet, lambda: view(3.0, 62, -62, 38), 5200, 1.8, 'The same system between outbursts: a cool, thin disc and the bright spot where the stream lands'),
    polar_mid=(polar, lambda: view(2.1, 72, -70, 42, (.42, 0, 0)), 4300, 1.6, 'Magnetic white dwarf with no disc: the field catches the stream and leads it to the poles'),
)


def shot3(name, **k):
    s, c, wt, stops, note = VIEWS3[name]; s = s(**k); c = c(); w = light(EYE, wt)[1]; im = s.render(c, SPP, sky(), w * 2e-4); return s, c, im, w, stops, note


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or VIEWS3:
        t0 = time.time(); s, c, im, w, stops, note = shot3(n); D.save('%s/%s.png' % (o, n), show3(im, w, stops, DAY, c), note if W_ > 1500 else None)
        if W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'steps %.0f in gas %.0f' % s.steps, 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
