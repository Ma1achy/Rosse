"""python scenes_cell.py NAME [width] [rays]: the cell close up. Bars and labels are drawn on; lengths are micrometres (one unit = one cell radius, 5 um)."""
import sys, time; from shell import *
from PIL import Image, ImageDraw, ImageFont
def font(s): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
def note(img, cam=None, um=None, dist=None, text='', k=1.):
    im = Image.fromarray((img.clip(0, 1) * 255 + .5).astype(np.uint8)); d = ImageDraw.Draw(im); z = im.width / 60 * k; m = z * 1.3; y = im.height - m; kw = dict(stroke_width=max(1, int(z / 12)), stroke_fill=(0, 0, 0))
    if um: L = um / 5 / dist / cam.pix; d.rectangle([m, y - z * .16, m + L, y], fill=(235, 235, 235), outline=(0, 0, 0)); d.text((m, y - z * 1.5), f'{um:g} µm', fill=(235, 235, 235), font=font(z * .85), **kw)
    if text: d.multiline_text((m, m * .8), text, fill=(225, 225, 225), font=font(z * .8), **kw)
    return np.asarray(im) / 255.
def crowd(g, n, box, kinds, m, keep=(), gap=2.25, toward=(0, 0, -1), wild=.5, clump=0.):
    """n cells in a box, none through another; big first. keep: (place, radius) that must stay clear."""
    P = [np.array(k[0], float) for k in keep]; R = [k[1] for k in keep]; out = []; lo, hi = np.array(box[0], float), np.array(box[1], float); tries = 0
    while len(out) < n and tries < 400 * n:
        tries += 1; p = lo + (hi - lo) * g.random(3); r = float(np.clip(np.exp(g.normal(-.08, .10)), .72, 1.06))
        if clump and fbm(p[None] / clump, 1., 5, 3)[0] < g.normal(.35, .25): continue
        if P and (np.linalg.norm(np.array(P) - p, axis=1) < np.array(R) + r * gap - 1).any(): continue
        P.append(p); R.append(r); k = kinds[int(g.integers(len(kinds)))]; out.append(put(p, r, face(unit(np.array(toward, float) + g.normal(0, wild, 3)), g.uniform(0, 6.3)), k, m))
    return out
def shells(level=6, n=5, step=.35): r = record('astrophage'); return [mesh(*whole(relative(r, 100 + i, step), level)) for i in range(n)]


def portrait(w, spp, h=None, pose=0):
    """One cell over the star, its neighbours before and behind."""
    reset(); g = np.random.default_rng(5); r = record('astrophage'); hero = mesh(*whole(r, 8)); more = shells(6); m = mat(rough=.20, vary=.07, bump=.012, bumpk=26)
    C = [put((0, 0, 0), 1, face((.62, -.70, .16), .4), hero, m)] + crowd(g, 46, ((-13, 3, -5), (13, 34, 9)), more, m, keep=[((0, 0, 0), 2.2)]) + [put((-3.0, -3.4, -1.3), .95, face((0, 0, -1)), more[1], m), put((3.55, .9, 1.15), .9, face((-.4, -.6, -.7), 1), more[2], m)]
    scene(C); eye = np.array((-.5, -7.6, .55)); c = Cam(eye, (.42, 0, .12), 33, w, h or w * 5 // 8, lens=.10, focus=6.9); return c, draw(c, world(star=1., up=(2e-5,) * 3, grain=.35), spp, 6)[..., :3], dict(stops=1.75, white=.30, contrast=1.15), 6.9
KNOT = np.array([1.0, .16, .52])                # hydrogen's first three visible lines, 2.86 : 1 : .47 (thin gas, PRIOR), as linear RGB
def core(at, r=1., t=.45, seed=3, power=.16, n=420):
    """The plasma as it comes undone: a knotted ring of current that frays and shrinks. t 0 whole .. 1 gone. Glows for the tracer."""
    g = np.random.default_rng(seed); u = np.linspace(0, 2 * np.pi, n, endpoint=False); out = []
    for k in range(3):
        a, b = (2, 3) if k == 0 else (3, 2 + k); R = .60 * (1 - .45 * t) * (1 - .14 * k); p = np.stack([np.cos(a * u) * (1 + .38 * np.cos(b * u)), np.sin(a * u) * (1 + .38 * np.cos(b * u)), .5 * np.sin(b * u)], -1) * R; s = p * 3 + k; p = p + (.06 + .55 * t) * R * np.stack([fbm(s, 1., 60 + i + 5 * k, 3) for i in range(3)], -1); p = p @ rot(seed + k)
        w = np.exp(.9 * fbm(p * 2.2, 1., 80 + k, 3)); fade = np.exp(-2.2 * t * np.maximum(fbm(p, 1.6, 90 + k, 2), -.3)); rad = .011 * (1 + 1.2 * t) * np.exp(.3 * fbm(p, 4., 95, 2)); out += [[*(np.array(at) + q * r), e * r, *(KNOT * power * i / (e / .011))] for q, i, e in zip(p, w * fade, rad)]
    return out + [[*at, .30 * r, *(KNOT * power * .035)]]
def two(w, spp):
    """A cell splitting in two, over the star."""
    reset(); g = np.random.default_rng(8); m = mat(rough=.20, vary=.07, bump=.010, bumpk=26); a = mesh(*dividing(record('young'), 8)); more = shells(6)
    C = [put((0, 0, 0), 1.25, face((.93, -.30, .24), .3), a, m)] + crowd(g, 40, ((-14, 3, -5), (14, 34, 9)), more, m, keep=[((0, 0, 0), 3)]) + [put((-4.6, 1.2, 1.6), .95, face((.5, -.7, -.7)), more[3], m)]
    scene(C); c = Cam((-.2, -8.6, .75), (.1, 0, .18), 31, w, w * 5 // 8, lens=.09, focus=8.2); return c, draw(c, world(star=1., up=(2e-5,) * 3, grain=.35), spp, 6)[..., :3], dict(stops=1.9, white=.30, contrast=1.15), 8.6
def burst(w, spp):
    """An old shell gives way; the core goes out inside it."""
    reset(); g = np.random.default_rng(6); m = mat(rough=.20, vary=.07, bump=.012, bumpk=26); thin = mat(rough=.22, vary=.08, through=.38, bump=.02, bumpk=18); a = mesh(*broken(record('astrophage'), 8, at=(.42, -1., .62))); more = shells(6); fl = [mesh(*flake(i, 7)) for i in range(7)]
    C = [put((0, 0, 0), 1.25, None, a, thin)] + crowd(g, 34, ((-14, 5, -5), (14, 34, 9)), more, m, keep=[((0, 0, 0), 3)])
    for i in range(26):
        d = unit(np.array([.55, -.55, .75]) + g.normal(0, .5, 3)); k = 1.9 + 2.6 * g.random()**.8
        if (np.cross(d * k - [0, 0, 0], unit(np.array([.35, -8.4, .9])))**2).sum() < 1.5**2 and d[1] < 0: continue          # what lies between eye and core is left out: framing
        C.append(put(d * k, g.uniform(.35, .85), rot(i + 40), fl[i % 7], thin))
    scene(C); glow(core((0, 0, 0), 1.25)); c = Cam((.35, -9.6, 1.3), (.35, 0, .32), 37, w, w * 5 // 8, lens=.08, focus=8.9); return c, draw(c, world(star=1., up=(2e-5,) * 3, grain=.35), spp, 7)[..., :3], dict(stops=1.9, white=.30, contrast=1.15), 9.2
def thousands(w, spp, n=4200):
    """The mat from inside: a slanting sheet of cells that thins out toward the light."""
    reset(); g = np.random.default_rng(4); ks = shells(6, 6); one = mesh(*dividing(record('young'), 6)); m = mat(rough=.21, vary=.08)
    C = crowd(g, n, ((-60, 1.5, -13), (60, 130, 19)), ks + [one], m, keep=[((0, -4, 0), 5.5)], gap=2.3, wild=.6, clump=13.); scene(C); glow([]); print(len(C), 'cells')
    c = Cam((0, -10, 2.2), (1.5, 12, 1.6), 52, w, w * 5 // 8, lens=.07, focus=15.); return c, draw(c, world(star=1., up=(2e-5,) * 3, grain=.35), spp, 6)[..., :3], dict(stops=2.5, white=.30, contrast=1.05, bar=10), 15.
HAZE = dict(up=(1.05, .93, .66), low=(.40, .30, .17), sunI=0., hg=.8, sun=(.35, 1., .55), halo=.030)          # inside Venus-like cloud: light from all round, more from above, blue taken by the haze (PRIOR: yellow-white sky inside the upper cloud)
def feeding(w, spp):
    """A hunter in a cloud of a quarry world: one shell in its cup, two dissolving inside, others beyond reach."""
    from hunter import place_hunter, HUNT
    reset(); g = np.random.default_rng(3); r = HUNT['hunters']['taumoeba']; m = mat(rough=.20, vary=.07, bump=.012, bumpk=26); ks = [mesh(*whole(record('astrophage'), 8))] + shells(6); eaten = mat(rough=.25, vary=.08, through=.5); br = [mesh(*broken(relative(record('astrophage'), 5 + i), 7, leaves=2 - i, wide=1.25 + .3 * i, at=(-.4 + i, -1, .4))) for i in range(2)]; C = []
    cup = ((4.9, -1.5, 1.0), 1., .66); place_hunter(C, r, (0, 0, 0), np.eye(3), prey=[((-1.5, -1.0, .35), .95), ((.55, -.75, -1.25), .9)], cup=[cup], n=190, shellkinds=[(br[0], eaten), (br[1], eaten)]); C.append(put(cup[0], 1., face((.4, -.75, .5), .6), ks[0], m))
    C += crowd(g, 34, ((-16, 9, -9), (18, 40, 11)), ks[1:], m) + [put((8.4, -.6, 3.0), .98, face((.6, .2, .8), 1), ks[2], m), put((8.0, 1.2, -2.7), .9, face((.6, -.8, .1), 2), ks[3], m), put((-7.2, -2.5, 3.6), .95, face((.2, -.8, .5), 2), ks[4], m)]
    scene(C); glow([]); c = Cam((1.0, -21, 1.6), (1.1, 0, .1), 40, w, w * 5 // 8, lens=.20, focus=22.); return c, draw(c, world(**HAZE, sig=.004, alb=(.999, .99, .96)), spp, 24)[..., :3], dict(stops=1.55, white=1., contrast=1.1, bar=10, glare=.4), 22.
VIEWS = dict(feeding=feeding, portrait=portrait, two=two, burst=burst, thousands=thousands)
if __name__ == '__main__':
    name = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 1600; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 64; T = time.time(); c, im, k, dist = VIEWS[name](w, spp); np.save(OUT + f'/cell-{name}.npy', im); im = D.develop(im, k['stops'], k['white'], c.deg * .5, k.get('glare', .6), k.get('contrast', 1.1), fill=True); D.save(OUT + f'/cell-{name}.png', note(im, c, k.get('bar', 5), dist, k.get('text', ''))); print(name, time.time() - T)
