"""Picture sheets. Usage: python sheets.py OUT [name ...]; STARS_PROCS sets the number of processes."""
import sys, os, time
import numpy as np
from core import *
from render import *
from star import Star
import corona as co, vary, join
from shape import contact, Roche
from atmosphere import atmosphere, LAM, BANDS

W = 1200


def sun(seed=3): return Star(1, 4570, seed=seed)
def maximum(s): return s.cycle * 0.35 + 3


def region(s, T, k=0):
    q = sorted(s.at(T)['pairs'], key=lambda p: -p.area)[k]
    a = s.omega * DAY * T; mid = unit(q.plus + q.minus); ax = unit(q.plus - q.minus)
    return spin(mid, a), spin(ax, a), spin(np.cross(mid, ax), a), q


def disc(s, T, name, out, text, dist=14.0, lat=0.25, fov=None, band='rgb', white=1.5):
    v = View(s, Camera([0, -dist * np.cos(lat), dist * np.sin(lat)], fov=fov or 2.5 / dist, width=W), T)
    im = v.surface(band); m = v.mean_disc()
    save(f'{out}/{name}.jpg', develop(im, white * max(m.max(), 1e-300)), text); return v, im


def label(s, extra=''):
    return f'{s.kind.replace("_", " ")}  {s.state.mass:.2f} Msun  {s.radius:.3g} Rsun  {s.teff:.0f} K  spin {s.period:.3g} d\n{extra}'


# ---- kinds ---------------------------------------------------------------------------------------------------------------
KINDS = {
    'kind-01-sun': ((1, 4570), {}, 3, 'visible light, spot maximum'),
    'kind-02-k-dwarf-active': ((0.7, 100), {'period_days': 2.0}, 4, 'young and fast: spots gather near the pole'),
    'kind-03-m-dwarf': ((0.2, 1200), {'period_days': 0.8}, 5, 'saturated activity: a quarter of the surface spotted'),
    'kind-04-fast-a-star': ((2.1, 300), {'period_days': 0.46}, 6, 'oblate, hot poles, cool equator (gravity darkening)'),
    'kind-05-o-star': ((30, 2), {}, 11, 'almost featureless; faint patches from deep iron convection'),
    'kind-06-red-giant': ((1.5, 2930), {}, 8, 'cells about a hundredth of the radius'),
    'kind-07-red-supergiant': ((15, 12.95), {}, 7, 'a few hundred huge cells'),
    'kind-08-white-dwarf': ((3, 900), {}, 9, 'granules are sub-kilometre, far below a pixel here'),
    'kind-09-brown-dwarf': ((0.04, 900), {}, 10, 'cloud bands; colour from sodium and potassium wings'),
    'kind-10-protostar': ((0.8, 1), {'period_days': 5}, 12, 'one million years old, large cool spots'),
    'kind-11-metal-poor': ((0.78, 12000, -2.0), {}, 13, '[Fe/H] = -2: hotter and bluer than a solar-metallicity star of this mass'),
}


def kinds(out, only=None):
    for name, (a, k, seed, text) in KINDS.items():
        if only and name != only: continue
        s = Star(*a, seed=seed, **k)
        disc(s, maximum(s) if s.cycle else 3.0, name, out, label(s, text), lat=0.35, white=2.1 if 'fast' in name else 1.6)


def winds(out, name):
    if name == 'kind-12-wolf-rayet': s, um = Star(40, 4.9, seed=21), (0.62, 0.55, 0.46); f = 22
    else: s, um = Star(40, 4.75, seed=22), (0.62, 0.55, 0.46); f = 9
    if name.endswith('variable') and s.kind != 'lbv': s = Star(40, vary_age(40, 'lbv'), seed=22)
    cam = Camera([0, -200, 60], fov=2 * f / 208, width=W // 2); o, d = cam.eye, cam.d
    im = rows(lambda dd, sl: co.wind_photosphere(s, o, dd, um, reach=60), d, 12000) / np.array(um)**2
    im = im * np.array([1.0, 0.94, 0.90]); md, v = co.mass_loss(s)
    x = im / im.max()
    save(f'{out}/{name}.jpg', twice(develop(x**0.62, 0.8)), label(s, f'wind {md:.1e} Msun/yr at {v:.0f} km/s; no hard edge. Display compressed (power 0.62)'))


def twice(a):
    """Smooth envelopes are computed at half size and enlarged."""
    from PIL import Image
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((a.shape[1] * 2, a.shape[0] * 2), Image.LANCZOS)) / 255


def vary_age(m, kind):
    from evolve import evolve, ms_lifetime_myr
    for f in np.linspace(0.98, 1.12, 600):
        if evolve(m, ms_lifetime_myr(m) * f).phase == kind: return ms_lifetime_myr(m) * f


def agb(out, name):
    s = vary.pulsating_star('mira', 450, 0.0, 1.5, seed=31)
    vis = name.endswith('visible'); reach = 60 if not vis else 12
    cam = Camera([0, -400, 220], fov=2 * reach / 456, width=W // 2); v = View(s, cam, 40.0)
    bands = (0.80, 0.65, 0.55) if vis else (12.0, 9.8, 3.5)
    names = {0.80: 'I', 0.65: 'R', 0.55: 'V', 12.0: 'N', 9.8: 'N', 3.5: 'M'}; i0 = np.stack([v.surface(names[u]) for u in bands], -1).reshape(-1, 3); hit = v.hit.ravel()
    im = rows(lambda d, sl: co.dust_shell(s, v.o, d, hit[sl], bands, i0[sl], 40.0, tau_v=2.5, reach=reach), v.d)
    if vis: im = im / im[..., 0].max(); im = develop(im**0.55, 0.9)
    else:
        w = np.array([np.percentile(im[..., k], 99.7) for k in range(3)]); im = develop((im / w)**0.45, 1.0, gamma=1.4)
    md, vw = co.mass_loss(s)
    save(f'{out}/{name}.jpg', twice(im), label(s, ('visible' if vis else '12, 9.8 and 3.5 micron as red, green, blue') + f'; dusty wind with a companion spiral, {2 * reach} radii across. Compressed'))


# ---- the Sun by band and distance --------------------------------------------------------------------------------------------
def bands(out, name):
    s = sun(); T = maximum(s); cam = Camera([0, -20, 3], fov=0.135, width=1000); v = View(s, cam, T)
    b = name.split('-')[-1]
    if b in ('171', '193', 'xray'):
        x = v.loops(b, n=160) + v.hot(b)
        save(f'{out}/{name}.jpg', tint(x, np.percentile(x, 99.85), b, 3.0), {'171': '17.1 nm, gas near 0.8 million K', '193': '19.3 nm, 1.5 million K', 'xray': 'soft X-rays, over 3 million K'}[b])
    if b == 'halpha': save(f'{out}/{name}.jpg', tint(v.h_alpha(), 0.55, 'ha'), 'H-alpha line core: plage, dark filaments, prominences and spicules at the limb')
    if b == 'uv': i = v.surface('NUV'); save(f'{out}/{name}.jpg', tint(i, np.percentile(i, 99.8), 'uv'), 'near ultraviolet, 0.18-0.28 micron')
    if b == 'infrared': i = v.surface('K'); save(f'{out}/{name}.jpg', tint(i, np.percentile(i, 99.9), 'ir', 1.6), '2.2 micron: weak limb darkening, pale spots')
    if b == 'millimetre':
        d = v.surface('N'); r = np.sqrt(np.maximum(1 - (np.linalg.norm(cam.eye)**2 - np.sum(-cam.eye * cam.d, -1)**2), 0))
        ps = v.on * (6500 + 900 * (1 - r)) * (d / max(d.max(), 1e-30) * 0 + 1)
        f = s.at(T)['field']; p = v.o + np.where(v.on, v.hit, 0)[..., None] * v.d
        br = np.abs(np.sum(f.inner(unit(p) * 1.003) * unit(p), -1)); ps = ps * (1 + 0.18 * smoothstep(20, 300, br) - 0.05 * smoothstep(900, 2000, br)) * v.on
        save(f'{out}/{name}.jpg', tint(ps, 8800, 'radio', 1.0), 'about 1-3 mm: chromosphere near 6500-7500 K, bright limb and plage')


def eclipse(out, name):
    s = sun(); T = maximum(s) if name.endswith('maximum') else s.cycle * 1.02
    cam = Camera([0, -40, 3], fov=0.20, width=1400); v = View(s, cam, T)
    k = v.k_corona(n=48); r = np.linalg.norm(cam.eye) * np.arccos(np.clip(np.sum(cam.d * unit(-cam.eye), -1), -1, 1))
    x = np.where(v.on, 0, k + co.f_corona(r)); ha = np.where(v.on, 0, v.h_alpha()) * 0.02
    flat = x * np.maximum(r, 1)**2.3; flat = np.maximum(flat - 0.75 * np.percentile(flat[~v.on], 2), 0); w = np.percentile(flat[~v.on], 99.7); flat = w * (flat / w)**0.6
    rgb = flat[..., None] / w * np.array([1.0, 0.99, 0.97]) + (ha / 0.12)[..., None] * np.array([1.0, 0.22, 0.30]) * 8
    save(f'{out}/{name}.jpg', develop(rgb, 1.0), f'eclipsed Sun, spot {"maximum" if name.endswith("maximum") else "minimum"}: scattered white light x r^2.3, compressed; H-alpha limb in red')


def approach(out, name):
    s = sun(); T = maximum(s); n, ax, al, q = region(s, T)
    k = int(name.split('-')[1])
    if k == 1:   # far: a point through the telescope
        psf = pupil_psf(1200, 3.0, wavelengths=np.linspace(0.85, 1.15, 9)); im = np.zeros((1200, 1200, 3)); im[600, 600] = 1
        i = View(s, Camera([0, -14, 3], fov=.2, width=40), T).mean_disc(); p = psf[..., None] * i / i.max()
        save(f'{out}/{name}.jpg', develop(p, psf.max() / 3000), '1. A point: 300 radii to the pixel. All light in one source, spread by the telescope'); return
    if k == 2:
        s2, im = disc(s, T, name, out, '2. A small disc 60 pixels wide', dist=40, fov=2 / 60 * 1200 / 40 * 1.0); return
    if k == 3: disc(s, T, name, out, '3. The full disc: limb darkening, spots, faculae near the edge'); return
    if k == 4: cam = Camera(n * 1.0 + (n * 0.5 - al * 0.55), n * 1.0, fov=0.62, width=W, up=n)
    if k == 5: cam = Camera(n * 1.12, n, fov=0.62, width=W, up=al)
    if k == 6: cam = Camera(unit(n - 0.016 * al - 0.02 * ax) * 1.03, unit(n - 0.016 * al - 0.02 * ax + 0.0002 * ax), fov=0.75, width=W, up=al)
    if k == 7: cam = Camera(unit(n - 0.115 * al) * 1.022, unit(n - 0.012 * al), fov=0.8, width=W, up=n)
    v = View(s, cam, T); im = v.surface('rgb'); m = v.mean_disc()[1]
    txt = {4: '4. Half a radius up: an active region', 5: '5. Granules resolve; umbra and penumbra', 6: '6. 20,000 km up: granules 1400 km across at the edge of a spot',
           7: '7. Low over the surface, looking along it towards the spots'}[k]
    if k == 7:
        b = np.sum(v.o * v.d, -1); h = np.linalg.norm(v.o - b[..., None] * v.d, axis=-1)
        im = im + np.where(v.on, 0, 1)[..., None] * (v.spicules()[..., None] * np.array([1, .2, .3]) * m * 0.5)
    save(f'{out}/{name}.jpg', develop(im, m * {4: 1.7, 5: 2.1, 6: 2.1, 7: 1.5}[k]), txt)


def loops(out, name):
    s = sun(); T = maximum(s); b = name.split('-')[-1]
    ps = sorted(s.at(T)['pairs'], key=lambda p: -p.area)
    k = next((i for i, p in enumerate(ps) if rand(s.seed, 61, p.uid) >= 0.45), 0) if b == 'halpha' else 0      # one that carries a prominence
    n, ax, al, q = region(s, T, k); side = 'limb' in name
    eye = unit(n * 0.42 + (ax if b == 'halpha' else al)) * 2.2 if side else n * 1.1 + (n * 1.3 + al * 0.6)
    v = View(s, Camera(eye, n * (1.06 if side else 1.03), fov=0.26 if side else 0.30, width=1100, up=n), T)
    if b == 'halpha': x = v.h_alpha(); save(f'{out}/{name}.jpg', tint(x, 0.5, 'ha'), 'H-alpha at the limb: spicules and a hanging prominence'); return
    x = v.loops(b, n=110) + v.hot(b); save(f'{out}/{name}.jpg', tint(x, np.percentile(x, 99.6), b, 2.8), f'magnetic loops over an active region, {b} band')


def flare(out, name):
    s = sun(); T = maximum(s); cam = Camera([0, -60, 6], fov=0.30, width=1000); v = View(s, cam, T)
    k = v.k_corona(n=40, reach=14.0); r = np.linalg.norm(cam.eye) * np.arccos(np.clip(np.sum(cam.d * unit(-cam.eye), -1), -1, 1))
    e = v.layer(lambda o, d, t: co.ejection(s, o, d, t, 6.0, spin(unit(np.array([1.0, -0.15, 0.32])), -s.omega * DAY * T), 0.5))
    x = np.where(r < 1.7, 0, 0.2 * k + e) * np.maximum(r, 1)**2.0
    save(f'{out}/{name}.jpg', develop(x, np.percentile(x, 99.0)), 'mass ejection, 5e15 g, front at 6 radii. Inner 1.7 radii blocked, dust and 80 % of\nthe steady corona subtracted. Brightness x r^2')


def exposure(out, name):
    """One scene, one camera, four exposures: stars behind, corona, glare and the disc in the same linear units."""
    s = sun(); T = maximum(s); n = 700; cam = Camera([0, -60, 6], fov=0.16, width=n); v = View(s, cam, T)
    r = np.linalg.norm(cam.eye) * np.arccos(np.clip(np.sum(cam.d * unit(-cam.eye), -1), -1, 1))
    m = v.mean_disc(); im = v.surface('rgb') + (np.where(v.on, 0, v.k_corona(n=40) + co.f_corona(r)))[..., None] * m
    rng = np.random.default_rng(5)
    for _ in range(160):                       # sky: stars of V 0 to 8 against a Sun of -26.7 seen from 1 au; here from 0.28 au
        x, y = rng.integers(0, n, 2); mag = 8 + 2.5 * np.log10(max(rng.random(), 1e-3)) / 1.2
        im[y, x] += 10**(-0.4 * (mag + 26.7)) * np.pi / (np.pi * (1 / 215)**2) * (cam.pix**-2 / np.pi) * m * np.pi * (1 / 215)**2
    psf = pupil_psf(n, 0.35, wavelengths=np.linspace(0.8, 1.2, 7)); seen = convolve(im, psf)
    outp = []
    for ev in (1.5, 3e-4, 2e-6, 4e-8): outp.append(develop(seen, m.max() * ev))
    blocked = convolve(np.where((r < 1.03)[..., None], 0, im), psf)
    outp += [develop(blocked, m.max() * 2e-6), develop(blocked, m.max() * 4e-8)]
    g = np.concatenate([np.concatenate(outp[:2] + [outp[2]], 1), np.concatenate([outp[3]] + outp[4:], 1)], 0)
    save(f'{out}/{name}.jpg', g, 'Exposure x1, x5,000, x750,000\nBelow: x40 million; then the last two with the disc covered')


# ---- companions and change ----------------------------------------------------------------------------------------------------
def contact_binary(out, name):
    q = 0.45; sh = contact(q, 0.35); s = Star(1.1, 3000, period_days=5, seed=41)
    cam = Camera([4.2, -7.0, 2.6], target=[0.42, 0, 0], fov=0.26, width=W); o = cam.eye
    t = rows(lambda d, sl: sh.hit(o, d), cam.d); on = np.isfinite(t); im = np.zeros(on.shape + (3,))
    p = o + t[on][:, None] * cam.d[on]; nn = sh.normal(p); mu = np.maximum(np.sum(nn * -cam.d[on], -1), 0.02)
    g = np.linalg.norm(sh.grad(p), axis=-1); T = 5900 * (g / np.median(g))**0.08
    near2 = np.linalg.norm(p - np.array([1, 0, 0]), axis=-1) < np.linalg.norm(p, axis=-1)
    e = 0.05 * fbm(p * 14, 41, 3); spot = smoothstep(0.34, 0.24, np.linalg.norm(unit(p) - unit(np.array([0.1, -0.75, 0.6])), axis=-1) + 0.05 * fbm(p * 9, 5, 3)) * ~near2
    T = T * (1 + e * 0.3) * (1 - 0.2 * spot); im[on] = s.table('rgb', np.clip(T, 3700, 7000), mu)
    save(f'{out}/{name}.jpg', develop(im, np.percentile(im[on][:, 1], 98) * 1.25), f'contact binary, mass ratio {q}, one shared surface at one temperature, dark polar spot')


def algol(out, name):
    q = 3.0; path = vary.stream(q); path = path[:np.argmax(np.linalg.norm(path - [1, 0, 0], axis=-1) < 0.25) + 6]              # donor at the origin, gainer three times heavier at x = 1
    don = Star(0.8, 11000, seed=43, state=None, radius=3.5, teff=4600, logg=3.2, period_days=2.9); gain = Star(2.4, 200, seed=44, period_days=1.2)
    crit = Roche(1 + q, q, 1.0, level=1.0); x = np.linspace(.1, .9, 3000); pp = np.zeros((3000, 3)); pp[:, 0] = x; crit.level = crit.pot(pp).min() * 1.0005; crit._l1 = lambda: x[np.argmin(crit.pot(pp))]
    cam = Camera([1.6, -5.0, 3.0], target=[0.50, 0, 0], fov=0.33, width=W); o = cam.eye; d = cam.d
    im = np.zeros(d.shape); t1 = rows(lambda dd, sl: crit.hit(o, dd), d); on = np.isfinite(t1)
    p = o + t1[on][:, None] * d[on]; mu = np.maximum(np.sum(crit.normal(p) * -d[on], -1), 0.02); g = np.linalg.norm(crit.grad(p), axis=-1)
    T = 4600 * (g / np.median(g))**0.08; gd = np.sum(unit(np.array([1.0, 0, 0]) - p) * crit.normal(p), -1); far = np.linalg.norm(p - np.array([1, 0, 0]), axis=-1)
    T = (T**4 + 0.5 * np.maximum(gd, 0) * gain.teff**4 * (0.13 / far)**2)**0.25
    im[on] = don.table('rgb', np.clip(T, 3500, 5900), mu)
    r2 = 0.13; oc = o - np.array([1, 0, 0]); b = np.sum(oc * d, -1); h2 = r2 * r2 - np.sum((oc - b[..., None] * d)**2, -1); t2 = np.where(h2 > 0, -b - np.sqrt(np.maximum(h2, 0)), np.inf)
    f = t2 < np.where(on, t1, np.inf); pn = unit(oc + t2[f][:, None] * d[f]); im[f] = gain.table('rgb', np.full(f.sum(), gain.teff), np.maximum(np.sum(pn * -d[f], -1), 0.02))
    # Stream and the thin ring where it strikes: optically thin H-alpha light, Gaussian tubes along the path.
    glow = np.zeros(d.shape[:-1]); depth = np.minimum(np.where(on, t1, np.inf), t2)
    th = np.linspace(0, 2 * np.pi, 200); rings = [(np.stack([1 + a * np.cos(th), a * np.sin(th), 0 * th], -1), 0.014, 0.13 * (0.25 / a)) for a in np.linspace(0.16, 0.26, 7)]
    for pts, wd, amp in [(path[::2], 0.013, 0.8)] + rings:
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=-1); vis = np.cumsum(seg)
        for a, l in zip(0.5 * (pts[1:] + pts[:-1]), seg):
            c = a - o; tt = np.sum(c * d, -1); m2 = np.sum(c * c) - tt**2; glow += amp * l / wd * np.exp(-m2 / wd**2) * (tt < depth)
    im = im / np.percentile(im[f][:, 1], 90); im = im * np.array([1, 1, 1.0]) + (1 - np.exp(-0.5 * glow))[..., None] * np.array([1.0, 0.25, 0.32]) * 0.35
    im[on] *= 1.0
    save(f'{out}/{name}.jpg', develop(im**0.7, 1.0), 'mass transfer: a swollen K star fills its lobe and feeds a hotter, heavier star. Compressed (power 0.7)')


def plots(out, name):
    """Curves with simple drawn axes: eclipses, pulsation, spectra join, light against size."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (2000, 1400), (250, 250, 248)); dr = ImageDraw.Draw(im); F = ImageFont.load_default(size=24); f2 = ImageFont.load_default(size=18)
    cols = [(42, 98, 170), (200, 80, 40), (60, 140, 80), (130, 80, 160), (110, 110, 110)]
    def panel(i, title, xs, ys, names, xl, yl, logx=False):
        ox, oy, w, h = 90 + (i % 2) * 990, 70 + (i // 2) * 680, 840, 500
        y0, y1 = min(np.min(y) for y in ys), max(np.max(y) for y in ys); pad = 0.06 * (y1 - y0 + 1e-9); y0 -= pad; y1 += pad
        X = np.log10(xs) if logx else np.asarray(xs); x0, x1 = X.min(), X.max()
        dr.rectangle([ox, oy, ox + w, oy + h], outline=(150, 150, 150)); dr.text((ox, oy - 40), title, fill=(30, 30, 30), font=F)
        for k in range(5):
            yy = oy + h - h * k / 4; dr.line([ox, yy, ox + w, yy], fill=(226, 226, 224)); dr.text((ox - 78, yy - 10), f'{y0 + (y1 - y0) * k / 4:.4g}', fill=(90, 90, 90), font=f2)
            xv = x0 + (x1 - x0) * k / 4; dr.text((ox + w * k / 4 - 20, oy + h + 8), f'{10**xv if logx else xv:.3g}', fill=(90, 90, 90), font=f2)
        dr.text((ox + w / 2 - 60, oy + h + 34), xl, fill=(60, 60, 60), font=f2); dr.text((ox + 6, oy + 6), yl, fill=(60, 60, 60), font=f2)
        for k, (y, nm) in enumerate(zip(ys, names)):
            pts = [(ox + w * (a - x0) / (x1 - x0), oy + h - h * (b - y0) / (y1 - y0)) for a, b in zip(X, y)]
            dr.line(pts, fill=cols[k], width=3); dr.text((ox + w - 210, oy + 8 + 24 * k), nm, fill=cols[k], font=f2)
    ph = np.linspace(-0.25, 0.75, 240); a, b = Star(1, 4570, seed=1), Star(0.5, 4570, seed=2); sep = 4.0; ys = []
    for bd in ('B', 'V', 'K'):
        ld = lambda st: (lambda mu: st.table(bd, np.full(mu.shape, st.teff), mu)); y = []
        for p in ph:
            pos = vary.orbit(p, 1.0, sep, inc=np.radians(88), t0=0.0)
            y.append(vary.eclipse_flux(np.hypot(pos[0], pos[1]), a.radius, b.radius, ld(a), ld(b), pos[2] > 0, 120))
        ys.append(np.array(y) / np.max(y))
    panel(0, 'Eclipsing pair, 1.0 + 0.5 Msun', ph, ys, ['B', 'V', 'K'], 'orbit phase', 'light')
    ph = np.linspace(0, 2, 60); ys = []
    for bd in ('B', 'V', 'K'):
        y = []
        for p in ph:
            r, t = vary.cepheid(5.4, p); y.append(-2.5 * np.log10(atmosphere(round(float(t), 0), 2.0).band_f(bd) * r * r))
        ys.append(-(np.array(y) - np.mean(y)))
    panel(1, 'Cepheid, 5.4 days', ph, ys, ['B', 'V', 'K'], 'phase', 'magnitudes brighter than the mean')
    L = join.PointLight(); r = join.match_record(L, 1.0, 10.0, 0.0); u = L.um[(L.um > 0.2) & (L.um < 5)]
    f = atmosphere(round(r['teff'], 0), round(r['logg'], 1), 0.0).flux_at(u) * 4 * np.pi * (r['radius'] * RSUN)**2
    pt = np.interp(u, L.um, L.spectrum(10.0, 0.0)) * join.SOLAR_LNU
    panel(2, "Today's point light (old population) against one matched star", u, [np.log10(pt * 1e-18), np.log10(f * 1e-18)], ['point today', f'star {r["teff"]:.0f} K'], 'micron', 'log L_nu (1e18 erg/s/Hz)', True)
    s = sun(); T = maximum(s); px = np.geomspace(0.3, 60, 60); w = join.disc_weight(px)
    m = (np.arange(4000) + 0.5) / 4000; exact = np.pi * s.table('V', np.full(4000, s.t0), np.sqrt(m)).mean(); tot = []
    for D in px:
        n = int(np.ceil(D)) + 6; c = Camera([0, -4000, 0], target=[0.31 / D, 0, 0.17 / D], fov=n / D * 2 / 4000, width=n); v = View(s, c, T)
        drawn = np.sum(v.disc_with_coverage('V')) * (c.pix * 4000)**2 / exact; ww = join.disc_weight(D); tot.append((1 - ww) + ww * drawn)
    panel(3, 'Total light against size on screen (no correction applied)', px, [np.array(tot)], ['point + disc'], 'diameter, pixels', '', True)
    im.save(f'{out}/{name}.png')


def cluster(out, name):
    glob = 'globular' in name
    pos, mass, st = vary.cluster(60000 if glob else 1500, 3.0 if glob else 2.0, 7, 12000 if glob else 60, -1.5 if glob else 0.0)
    if glob: pos = pos * 0.45
    cam = Camera([0.02, -0.4, 0.05], target=[0, 0, 0], fov=1.2, width=1600, height=1000); n = (1000, 1600)
    c, sn = None, None; f = cam.f; r = unit(np.cross(f, [0, 0, 1.0])); u = np.cross(r, f); q = pos - cam.eye; z = q @ f
    lum = np.array([x.lum for x in st]); te = np.array([x.teff for x in st]); ok = (z > 0.001) & (lum > 0) & (te > 1000)
    x = (q @ r / z / cam.pix + 800), (500 - q @ u / z / cam.pix); im = np.zeros(n + (3,))
    grid = np.geomspace(2500, 50000, 40); col = {}
    from star import visible
    tab = np.array([visible(lambda w, a=atmosphere(round(float(t), 0), 4.0): np.interp(w, LAM, a.f)) / (SB * t**4) for t in grid])
    d2 = np.sum(q * q, -1)
    for i in np.flatnonzero(ok & (x[0] > 1) & (x[0] < 1598) & (x[1] > 1) & (x[1] < 998)):
        c = np.array([np.interp(np.log(te[i]), np.log(grid), tab[:, k]) for k in range(3)]) * lum[i] / d2[i]
        ix, iy = int(x[0][i] - .5), int(x[1][i] - .5); fx, fy = x[0][i] - .5 - ix, x[1][i] - .5 - iy
        for a, b, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): im[iy + b, ix + a] += c * w
    psf = pupil_psf(2400, 1.3, wavelengths=np.linspace(0.8, 1.2, 9)); seen = convolve(im, psf)
    w = np.percentile(seen.max(-1), 99.6 if glob else 99.93)
    save(f'{out}/{name}.jpg', develop(seen, w * (0.5 if glob else 0.25)), ('inside a globular cluster, 60,000 stars, 12 Gyr' if glob else 'inside a young cluster, 1500 stars, 60 Myr') + ', eye 0.4 pc from the centre, 69 degrees wide')


def field_lines(out, name):
    from PIL import Image, ImageDraw
    s = sun(); T = maximum(s); f = s.at(T)['field']; v = View(s, Camera([0, -16, 3], fov=0.40, width=W), T)
    p = v.o + np.where(v.on, v.hit, 0)[..., None] * v.d; br = np.where(v.on, np.sum(f.inner(unit(p) * 1.001) * unit(p), -1), 0)
    k = np.arcsinh(br / 12) / np.arcsinh(3000 / 12); base = np.where(v.on, 0.45, 0.04)[..., None] + k[..., None] * np.array([0.5, 0.15, -0.35])
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    i = np.arange(420) + 0.5; th = np.arccos(1 - 2 * i / 420); ph = np.pi * (1 + 5**0.5) * i; seeds = np.stack([np.cos(ph) * np.sin(th), np.sin(ph) * np.sin(th), np.cos(th)], -1)
    for q in f.pos: seeds = np.concatenate([seeds, unit(unit(q) + 0.05 * np.random.default_rng(int(1e6 * abs(q[0]))).normal(size=(9, 3)))])
    c0 = unit(-v.o); rt = unit(np.cross(c0, [0, 0, 1.0])); up = np.cross(rt, c0)
    def xy(q): e = q - v.o; z = e @ c0; return W / 2 + e @ rt / z / v.cam.pix, W / 2 - e @ up / z / v.cam.pix
    for sg in (1, -1):
        x = seeds * 1.002; b0 = np.sum(f.inner(x) * x, -1); m = np.sign(b0) == sg; x = x[m]; tr = [x.copy()]; live = np.ones(len(x), bool)
        for _ in range(260):
            r = np.linalg.norm(x, axis=-1); h = (0.02 * np.maximum(r - 0.9, 0.12))[:, None] * 2; b = unit(f(x)); b = unit(f(x + 0.5 * h * sg * b)); x = np.where(live[:, None], x + h * sg * b, x); live &= (np.linalg.norm(x, axis=-1) > 1) & (np.linalg.norm(x, axis=-1) < 4.5); tr.append(x.copy())
        tr = np.array(tr)
        for j in range(tr.shape[1]):
            q = tr[:, j]; hide = (np.linalg.norm(q - (q @ c0)[:, None] * c0, axis=-1) < 1) & (q @ c0 > 0); X, Y = xy(q); openf = np.linalg.norm(q[-1]) > 2.5
            for a in range(len(q) - 1):
                if not hide[a] and (X[a], Y[a]) != (X[a + 1], Y[a + 1]): dr.line([X[a], Y[a], X[a + 1], Y[a + 1]], fill=(235, 190, 90) if openf else (150, 190, 235), width=1)
    save(f'{out}/{name}.jpg', np.asarray(im) / 255.0, 'procedural field: blue lines closed, gold lines open to the wind; surface colour is polarity')


ALL = {**{k: (lambda o, n: kinds(o, n)) for k in KINDS}, 'kind-12-wolf-rayet': winds, 'kind-13-luminous-blue-variable': winds, 'kind-14-agb-dust-visible': agb, 'kind-15-agb-dust-infrared': agb,
       **{f'sun-band-{b}': bands for b in ('171', '193', 'xray', 'halpha', 'uv', 'infrared', 'millimetre')}, 'sun-eclipse-maximum': eclipse, 'sun-eclipse-minimum': eclipse,
       **{f'approach-{k}': approach for k in range(1, 8)}, 'loops-above-171': loops, 'loops-above-xray': loops, 'loops-limb-171': loops, 'loops-limb-xray': loops, 'loops-limb-halpha': loops,
       'ejection': flare, 'exposure': exposure, 'binary-contact': contact_binary, 'binary-transfer': algol, 'curves': plots, 'cluster-young': cluster, 'cluster-globular': cluster, 'field-lines': field_lines}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in (sys.argv[2:] or ALL):
        t = time.time(); ALL[n](out, n); print(n, f'{time.time() - t:.0f} s', flush=True)
