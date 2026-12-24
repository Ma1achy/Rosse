"""python scene_arc.py side|planet|views width: the migration arc in a .5 um filter at 26 um. Lengths in star radii."""
import sys, time; from arc import *; from sheet_star import label, STAR26
from PIL import Image
def setup(cover='bloom:0.36', planet=-.55, **k): L = sun(); r = records(years=[cover])[0]; return L, r, Arc(L, r, planet=planet, **k)
def star_disc(L, cam, r):
    """Heat of the star, softened when it is a few pixels wide."""
    return heat(L, cam, np.where(True, 1 - r['cover'], 1.))
def globe(cam, at, R, sunward):
    """The quarry's own heat in the filter: a cloud top at 235 K, crowd at 370 K on the side where they land (stand-in for quarry.py's map)."""
    y, x = np.mgrid[:cam.h, :cam.w]; d = unit(cam.f + ((x + .5 - cam.w / 2) * cam.pix)[..., None] * cam.r - ((y + .5 - cam.h / 2) * cam.pix)[..., None] * cam.u); o = cam.eye - at; b = d @ o; q = b * b - (o @ o - R * R); on = (q > 0) & (b < 0); n = (o + d[on] * (-b[on] - np.sqrt(q[on]))[:, None]) / R; mu = -np.sum(n * d[on], 1); f = sm(.2, .95, n @ sunward); im = np.zeros(on.shape); im[on] = (planck(L26, 235.) * (.6 + .4 * mu) * (1 - f) + f * planck(L26, 370.)) * BAND; return im, on
def show(line, warm, cam, ev, evh, g=1.): return D.film(D.glare(warm[..., None] / STAR26 * evh * HEAT + line[..., None] / STAR26 * ev * LINE, cam.deg, g))
def side(w, r, L, A, eye, at, fov, ev=8e-1, evh=.3, h=None, ss=1):
    cam = Camera(np.array(eye, float), target=np.array(at, float), fov=fov, w=w, h=h or w * 5 // 8, ss=1); g = A.draw(cam); return cam, g, star_disc(L, cam, r)
def stars(cam, seed=5, n=1200, top=.15):
    """A plain field of far stars in the band: random places, numbers falling 2.2 times for each step 1.6 times brighter (OURS; the engine draws its own sky)."""
    g = np.random.default_rng(seed); d = unit(g.normal(size=(60 * n, 3))); z = d @ cam.f; k = z > .2; d, z = d[k], z[k]; x = d @ cam.r / z / cam.pix + cam.w / 2; y = cam.h / 2 - d @ cam.u / z / cam.pix; k = (x > 1) & (y > 1) & (x < cam.w - 2) & (y < cam.h - 2); x, y = x[k], y[k]; b = top * .006 * g.random(len(x))**-1.; b = np.minimum(b, top * 3); im = np.zeros((cam.h, cam.w)); i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j
    for a, c, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): np.add.at(im, (j + c, i + a), b * w)
    return im
def finish(cam, line, warm, ev, evh, name, text, hide=None, k=1., marks=()):
    sky = stars(cam); sky = sky if hide is None else sky * ~hide; im = D.film(D.glare((warm[..., None] / STAR26 * evh + sky[..., None] * .5) * HEAT + line[..., None] / STAR26 * ev * LINE, cam.deg, k)); D.save(OUT + f'/{name}.png', im); p = Image.open(OUT + f'/{name}.png'); z = cam.w // 80; label(p, (z, z), text, max(z, 11))
    for at, t in marks: q = np.array(at, float) - cam.eye; label(p, (int(cam.w / 2 + q @ cam.r / (q @ cam.f) / cam.pix), int(cam.h / 2 - q @ cam.u / (q @ cam.f) / cam.pix)), t, z)
    p.save(OUT + f'/{name}.png')
TAG = 'FALSE COLOUR, filter 25.75-26.25 µm.  amber: heat   blue: the drive line'
if __name__ == '__main__':
    what, w = sys.argv[1], int(sys.argv[2]); T = time.time(); h = w * 5 // 8 if len(sys.argv) < 4 else int(sys.argv[3])
    if what in ('side', 'views'): L, r, A = setup(n=5200); P = A.now; sw = -unit(P); across = unit(np.cross([0, 0, 1.], P))
    if what == 'side':
        mid = P * .48 + np.array([0, 0, 3.]); cam = Camera(mid - across * 300 + np.array([0, 0, 118.]), target=mid, fov=31, w=w, h=h, ss=1); g = A.draw(cam); gl, on = globe(cam, P, A.Rp, sw); np.save(OUT + '/arc-side.npy', g)
        finish(cam, g[..., 0], star_disc(L, cam, r) + gl, .62, 3., 'arc-side', TAG + '\nstar and quarry .72 au apart, star at the bloom', on, .8, ((np.array([-9., 0, -8]), 'star'), (P * .95 + np.array([0, 0, -9.]), 'quarry world'), (P * .53 + [0, 0, 19], 'half way: the drives turn round'), (P * .22 + [0, 0, 24], 'way out'), (P * .30 - np.array([0, 0, 13]), 'way back')))
    if what == 'planet':
        L, r, A = setup(n=1600); P = A.now; sw = -unit(P); across = unit(np.cross([0, 0, 1.], P)); R = A.Rp; eye = P - sw * R * 30. + across * R * 9. + np.array([0, 0, 8. * R]); cam = Camera(eye, target=P + sw * 8 * R + across * 2 * R + np.array([0, 0, 1.6 * R]), fov=34, w=w, h=h, ss=1); g = A.draw(cam); gl, on = globe(cam, P, R, sw); g[on] *= 0; o = heat(L, cam, 1 - r['cover']); print(np.percentile(g[..., 0] / STAR26, [50, 90, 99, 100])); np.save(OUT + '/arc-planet.npy', g)
        finish(cam, g[..., 0], np.where(on, gl, o), 2.5e-5, 4., 'arc-planet', TAG + '\nfrom behind the quarry world, looking back at its star', on, .8)
    if what == 'views':
        ims = []; z = w // 4; from PIL import Image as Im
        for n, e in (('from the side', -across + [0, 0, .25]), ('from beyond the planet', unit(P) + [0, 0, .22]), ('from behind the star', sw + [0, 0, .22]), ('from above', np.array([0, 0, 1.]) - .02 * unit(P))):
            mid = P * .5; cam = Camera(mid + unit(e) * 900, target=mid, fov=13, w=z, h=z, up=(0, 0, 1) if n != 'from above' else across, ss=1); g = A.draw(cam); f = []
            for W, wide, dens, face, watt in A.sets:
                to = unit(cam.eye - W); ds = np.linalg.norm(np.gradient(W, axis=1), axis=-1); f.append([(np.pi * wide**2 * dens * watt * lobe(np.sum(face * to, -1)) * ds * A.R**3)[k].sum() for k in (np.arange(520)[None] * np.ones((len(W), 1)) < 260, np.arange(520)[None] * np.ones((len(W), 1)) >= 260)])
            f = np.array(f) / (lobe(np.linspace(-1, 1, 2001)).mean()); print(n, f.sum(), f.sum(0)); finish(cam, g[..., 0], star_disc(L, cam, r), .75, 3., f'v{len(ims)}', n + f'\nstar half {f.sum(0)[0]:.1e} W\nplanet half {f.sum(0)[1]:.1e} W', None, .8); ims.append(np.asarray(Im.open(OUT + f'/v{len(ims)}.png')))
        im = Im.fromarray(np.concatenate(ims, 1)); label(im, (z // 40, z - z // 12), TAG + '.   Watts: what a watcher there would take the whole to give off if it shone alike all ways', z // 32); im.save(OUT + '/arc-views.png')
    print(what, time.time() - T)
