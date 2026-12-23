"""The finished pictures. python3 stills.py OUTDIR name ...   Each entry: world, site (lon, lat), star (height, bearing), block set, camera, light level, flashes.
Linear light is kept beside every picture as half floats (cd/m2)."""
import os, sys, time
import numpy as np
import scene as SC
SITE = dict(wake=('jupiter', -92.55, -17.2), tower=('jupiter', -92.587, -17.498), gold=('saturn', 20., 22.), blue=('neptune', -34., -29.), furnace=('hot', 100., 12.))
# name: site, star, blocks, camera x y z yaw pitch fov, level, flashes [(x, y, z, seed, strength)], scale bar (x, y, foot, head) or None
SHOTS = {
    'jupiter-from-space': ('wake', (25, 100), 'FULL', (0, -7000, 40000, -8, -72, 62), .26, [], None),
    'jupiter-orbit': ('wake', (25, 100), 'FULL', (-300, -900, 1000, 60, -20, 58), .24, [], None),
    'jupiter-storm-below': ('wake', (25, 100), 'FULL', (0, -420, 330, 25, -20, 62), .24, [], None),
    'jupiter-in-first-deck': ('wake', (25, 100), 'FULL', (44, -38, 14.5, 92, 12, 75), .24, [], None),
    'jupiter-between-decks': ('wake', (25, 100), 'FULL', (51, -93, -3, 70, 4, 78), .22, [], None),
    'jupiter-deep-twilight': ('wake', (25, 100), 'FULL', (60, -20, -88, 60, 20, 80), .11, [], None),
    'jupiter-tops-low-star': ('wake', (7, 75), 'NEAR', (60, -110, 45, 10, -12, 65), .22, [], None),
    'jupiter-between-low-star': ('wake', (7, 75), 'NEAR', (100, -60, 4, -50, 4, 70), .22, [], None),
    'jupiter-tower': ('tower', (34, 165), 'NEAR', (70, 70, 34, 280, -8, 60), .24, [], (-39, 90, 0, 40)),
    'jupiter-tower-between': ('tower', (34, 165), 'NEAR', (60, 40, 2, 298, 6, 70), .22, [], None),
    'jupiter-lightning': ('tower', (-28, 165), 'NEAR', (70, 70, 34, 280, -6, 60), .10, [(-39, 88, -20, 1, 1.), (-60, 10, -45, 2, .5), (-30, 70, 6, 4, .25)], None),
    'jupiter-lightning-below': ('tower', (-28, 165), 'NEAR', (40, 0, -66, 300, 18, 80), .10, [(-39, 88, -20, 1, 1.), (-60, 10, -45, 2, .5), (-30, 70, 6, 4, .25)], None),
    'saturn-between': ('gold', (30, 150), 'NEAR', (60, -160, -58, 150, 6, 78), .21, [], None),
    'saturn-rings': ('gold', (30, 150), 'NEAR', (0, 0, 130, 205, 24, 80), .30, [], None),
    'saturn-ring-shadows': ('gold', (30, 150), 'NEAR', (0, -400, 2500, 44, -36, 60), .13, [], None),
    'neptune-between': ('blue', (30, 60), 'NEAR', (0, 0, -24, 70, 10, 80), .24, [], None),
    'neptune-tops': ('blue', (30, 60), 'NEAR', (30, -30, 24, 55, -12, 70), .24, [], None),
    'hot-tops': ('furnace', (22, 60), 'NEAR', (0, 0, 330, 42, -8, 62), .22, [], None),
    'hot-between': ('furnace', (22, 60), 'NEAR', (0, 0, -20, 60, 3, 75), .2, [], None),
}
def bar(s, img, x, y, z0, z1):
    """An upright rule standing at a place in the scene, with ticks every 10 km. Not part of the light."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1')); d = ImageDraw.Draw(im); H, W = img.shape[:2]; eye, r, up, f, tn = s.cam; k = np.hypot(x, y)
    def at(z): a = k / s.R; q = np.array([x * np.sin(a) / k, y * np.sin(a) / k, np.cos(a)]) * (s.R + z) - eye; return W / 2 * (1 + q @ r / (q @ f) / tn), H / 2 - W / 2 * (q @ up) / (q @ f) / tn
    ft = ImageFont.truetype('DejaVuSans.ttf', 20) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default(20); p0, p1 = at(z0), at(z1); d.line([p0, p1], fill=(255, 255, 255), width=3)
    for z in range(int(z0), int(z1) + 1, 10): p = at(z); d.line([p[0] - 9, p[1], p[0] + 9, p[1]], fill=(255, 255, 255), width=3)
    dist = np.linalg.norm([x - s.at[0], y - s.at[1]]); d.text((p1[0] + 16, p1[1] - 10), f'{z1 - z0:.0f} km, seen from {dist:.0f} km', font=ft, fill=(255, 255, 255)); return np.array(im) / 255.
def shoot(s, out, name, cam, level, flashes=(), rule=None, W=1920, H=1080, spp=3, q=1.):
    t = time.time(); amp = []
    for x, y, z, seed, a in flashes: s.flash(x, y, z, seed=seed); amp.append(a)
    A = s.raw(W, H, *cam[:3], yaw=cam[3], pitch=cam[4], fov=cam[5], spp=spp, q=q, flash=[0.] * (s.nflash - len(amp)) + amp); X = s.light(A); e = SC.meter(X, level); im = SC.develop(X, e); s.at = cam[:3]; SC.save(f'{out}/{name}.png', im if rule is None else bar(s, im, *rule)); os.makedirs(f'{out}/linear', exist_ok=True); np.savez_compressed(f'{out}/linear/{name}.npz', light=X[::2, ::2].astype(np.float16), exposure=e)
    c = s.count; print(f'{name}: {s.bar(cam[2]):.3g} bar, {s.kelvin(cam[2]):.0f} K, {time.time() - t:.0f} s; a ray: {c[1] / c[0]:.0f} steps, {c[2] / c[0]:.0f} in cloud, {c[4] / c[0]:.0f} shadow points, {c[3] / c[0]:.0f} block reads', flush=True)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); have = {}
    for n in sys.argv[2:] or SHOTS:
        site, sun, bl, cam, level, fl, rule = SHOTS[n]; k = (site, sun, bl)
        if k not in have: have.clear(); have[k] = SC.Scene(*SITE[site], sun=sun, blocks=getattr(SC, bl))
        shoot(have[k], out, n, cam, level, fl, rule)
