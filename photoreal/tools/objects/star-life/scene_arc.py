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
if __name__ == '__main__':
    what, w = sys.argv[1], int(sys.argv[2]); T = time.time(); L, r, A = setup(); P = A.now
    if what == 'side': mid = P * .47 + np.array([0, 0, 9.]); v = unit(np.cross([0, 0, 1.], P)) * -1; cam, g, hs = side(w, r, L, A, mid + v * 330 + np.array([0, 0, 92.]) , mid, 30); gl, on = globe(cam, P, A.Rp, -unit(P)); print(np.percentile(g[..., 0] / STAR26, [50, 90, 99, 99.9]), g[..., 1].max()); np.save(OUT + '/arc-side.npy', g); im = show(g[..., 0], hs + gl, cam, float(sys.argv[3]) if len(sys.argv) > 3 else .9, .3); D.save(OUT + '/arc-side.png', im)
    print(time.time() - T)
