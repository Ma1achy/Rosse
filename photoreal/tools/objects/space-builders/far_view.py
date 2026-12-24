"""A swarm from far away: its star's light by wavelength, the star among others of its sky, and a galaxy of such stars among plain ones; the same view in the visible and at 12 um.
far_view.py OUTDIR. Exact: black bodies, energy kept (what is taken comes back as heat). Approximate: stars are black bodies; galaxies are smooth discs with a clumpy arm pattern, their dust sends out a third of the starlight as published mean spectra do in the round."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../cinematic-light')
import develop as D
from PIL import Image, ImageDraw, ImageFont
H, C, K, S = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8; LS, RS, AU, PC = 3.828e26, 6.957e8, 1.495978707e11, 3.0857e16
def planck(l, T): return 2 * H * C**2 / l**5 / np.expm1(np.minimum(H * C / (l * K * T), 700))
def light(l, L, T, f, d=AU):
    """W per m of wavelength from a star of light L whose share f is taken at distance d and sent out again from both faces."""
    t = (L / (4 * np.pi * d * d) / (2 * S))**.25; return L * np.pi * planck(l, T) / (S * T**4) * (1 - f) + f * L * np.pi * planck(l, t) / (S * t**4)
VIS, MIR = np.array([.61, .55, .465]) * 1e-6, np.array([15., 12., 9.]) * 1e-6
def spots(a, xy, f, sig):
    h, w = a.shape[:2]
    for (x, y), q in zip(xy, f):
        i0, j0 = int(x), int(y); r = 6
        jj, ii = np.mgrid[max(j0 - r, 0):min(j0 + r + 1, h), max(i0 - r, 0):min(i0 + r + 1, w)]
        a[jj, ii] += (np.exp(-((ii - x)**2 + (jj - y)**2) / (2 * sig * sig)) / (2 * np.pi * sig * sig))[..., None] * q
def white(l): return light(l, LS, 5772., 0.)
def sky(f, n=1500, w=930, h=520, seed=4):
    """Stars drawn from a sphere 300 pc deep with a plain law of masses; the one with a swarm stands 12 pc off, right of the middle."""
    g = np.random.default_rng(seed); m = .12 * (1 - g.random(n) * .985)**(-1 / 1.35); m = np.minimum(m, 6); L = LS * m**3.6; T = 5772 * m**.52; d = 300 * g.random(n)**(1 / 3) + 5; xy = np.c_[g.random(n) * w, g.random(n) * h]; o = []
    for b in (VIS, MIR):
        a = np.zeros((h, w, 3)); ref = white(b) / (4 * np.pi * (12 * PC)**2); q = np.stack([light(l, L, T, 0.) for l in b], -1) / (4 * np.pi * (d * PC)**2)[:, None] / (ref if b is VIS else ref[1]); spots(a, xy, q, 1.15); one = light(b, LS, 5772., f) / (4 * np.pi * (12 * PC)**2) / (ref if b is VIS else ref[1]); spots(a, [(560.3, 250.6)], [one], 1.15); o.append(a + 2e-5)
    return o
def galaxies(share, w=930, h=520, seed=9):
    """Some thirty discs; the marked one keeps `share` of its stars behind swarms."""
    g = np.random.default_rng(seed); y, x = np.mgrid[:h, :w].astype(float); vis, mir = np.zeros((h, w, 3)), np.zeros((h, w, 3)); l0 = white(VIS); m0 = white(MIR)[1]
    for i in range(34):
        big = 26. if i == 0 else 4 + 15 * g.random()**2.5; cx, cy = (565, 255) if i == 0 else (g.random() * w, g.random() * h); q, pa = (.62, .5) if i == 0 else (.2 + .8 * g.random(), g.random() * np.pi); old = .5 * g.random() if i else .2; f = share if i == 0 else 0.
        dx, dy = x - cx, y - cy; u = dx * np.cos(pa) + dy * np.sin(pa); v = (-dx * np.sin(pa) + dy * np.cos(pa)) / q; r = np.hypot(u, v); th = np.arctan2(v, u); arm = 1 + (1 - old) * .75 * np.cos(2 * th - 5.2 * np.log(r / big + .25) + g.random() * 6) * np.clip(r / big, 0, 1); lump = 1 + .5 * (1 - old) * (g.standard_normal((h, w))); from scipy.ndimage import gaussian_filter as G
        lump = 1 + (G(lump - 1, 1.6) * 5).clip(-.6, 1.5); dens = np.exp(-r / (big * .42)) * arm * lump / big**.4; bulge = (.6 + 2 * old) * np.exp(-(r / (big * .13))**.8 * 1.6) / big**.4
        for a, bands, ref in ((vis, VIS, l0), (mir, MIR, m0)):
            hot, warm = light(bands, LS, 7600., f), light(bands, LS, 4500., f); dust = .32 * LS * np.array([1.0, 1.25, .75]) * 2.1e4 if bands is MIR else 0.  # shape of dust light in the round: broad features near 8 and 12 um
            a += G(dens, .9)[..., None] * (.62 * hot + .38 * warm + dust * (1 - old)) / ref + G(bulge, .9)[..., None] * warm / ref
    return vis + 2e-3, mir + 2e-3 * 1.
def font(n):
    import matplotlib; return ImageFont.truetype(matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans.ttf', n)
def pair(a, b, names, out, mark, gains):
    W, Hh = a.shape[1], a.shape[0]; im = Image.new('RGB', (2 * W + 60, Hh + 100), (12, 12, 13)); dr = ImageDraw.Draw(im)
    for k, (p, n) in enumerate(((a, names[0]), (b, names[1]))):
        s = D.develop(p, D.Film(white='space', gain=gains[k], grain=.004, glare=.02), spots=False); x0 = 20 + k * (W + 20); im.paste(Image.fromarray(s), (x0, 60)); dr.text((x0, 20), n, fill=(225, 225, 225), font=font(20)); mx, my, r = mark; dr.ellipse((x0 + mx - r, 60 + my - r, x0 + mx + r, 60 + my + r), outline=(200, 200, 200), width=1)
    dr.text((20, Hh + 68), names[2], fill=(170, 170, 170), font=font(17)); im.save(out)
def spectra(out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as P
    l = np.geomspace(.2, 200, 900) * 1e-6; fig, ax = P.subplots(figsize=(12, 6.75), dpi=160); fig.set_facecolor('#fcfcfb'); ax.set_facecolor('#fcfcfb'); ink, soft = '#0b0b0b', '#52514e'
    for f, c, n, at in ((0., '#86b6ef', 'no swarm', 26), (.02, '#5598e7', '2 % taken', 26), (.35, '#2a78d6', '35 % taken', 26), (.95, '#104281', '95 % taken', 26)):
        y = l * light(l, LS, 5772., f) / LS; ax.plot(l * 1e6, y, color=c, lw=2); j = np.argmin(abs(l * 1e6 - at)); ax.annotate(n, (at, y[j]), xytext=(-8 if f == .35 else 8, -16 if f == .35 else 6), ha='right' if f == .35 else 'left', textcoords='offset points', color=ink, fontsize=11)
    ax.axvspan(.4, .7, color='#e9e8e4', lw=0, zorder=0); ax.axvspan(8, 13, color='#e9e8e4', lw=0, zorder=0); ax.text(.53, 1.6, 'visible', ha='center', color=soft, fontsize=11); ax.text(10.2, 1.6, '8 to 13 µm', ha='center', color=soft, fontsize=11)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(1e-5, 2.6); ax.set_xlim(.2, 200); ax.set_xticks([.2, .5, 1, 2, 5, 10, 20, 50, 100, 200], ['0.2', '0.5', '1', '2', '5', '10', '20', '50', '100', '200']); ax.minorticks_off(); ax.set_xlabel('wavelength, µm', color=soft); ax.set_ylabel('λ·L(λ) over the whole light of the star', color=soft); ax.grid(color='#e4e3df', lw=.7); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(colors=soft, length=0)
    ax.set_title('What a swarm at Earth’s distance takes in the visible comes back near 9 µm', loc='left', color=ink, fontsize=14, pad=14); fig.tight_layout(); fig.savefig(out); P.close(fig)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); spectra(o + '/far-spectra.png'); v, m = sky(.35); pair(v, m, ('visible', '9, 12 and 15 µm', 'A star like the Sun, 12 pc off, that gives 35 %% of its light to a swarm (ringed). Visible: 0.47 mag fainter. At 12 µm: %.0f times brighter than without.' % (light(12e-6, LS, 5772., .35) / light(12e-6, LS, 5772., 0.))), o + '/far-star.png', (560, 250, 26), (60.0, 60.0))
    v, m = galaxies(.35); pair(v, m, ('visible', '9, 12 and 15 µm', 'One galaxy among others keeps 35 % of its starlight behind swarms (ringed). Galaxies are simulated discs, not observed ones.'), o + '/far-galaxy.png', (565, 255, 60), (1.1, .035)); print('ratio 12 um', light(12e-6, LS, 5772., .35) / light(12e-6, LS, 5772., 0.))
