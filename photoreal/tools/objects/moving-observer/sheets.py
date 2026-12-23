"""Picture sheets. python sheets.py OUT name name ...   (no names: all; SMALL=1 for quick looks)"""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import observer as O, spectra as S, camera as C, galaxy as G, scenes as X, sky as K, planet as P, deep as D, warp as W

SMALL = bool(os.environ.get('SMALL')); WD, HT = (960, 540) if SMALL else (1920, 1080); SS = 1 if SMALL else 3
OUT = '.'; _s = _g = _f = _p = None
CEN = O.unit([-1, .12, .04])                              # near the middle of the Milky Way


def sky():
    global _s
    if _s is None: _s = K.Sky(1536 if SMALL else 3072)
    return _s
def gal():
    global _g
    if _g is None: g = G.Galaxy(); _g = g, g.clusters()
    return _g
def field():
    global _f
    if _f is None: _f = X.Field()
    return _f
def pool():
    global _p
    if _p is None: _p = ProcessPoolExecutor(4)
    return _p


def put(name, xyz, cam, pc=90, stops=0., note=None, key=None, lin=True, white=5500., amount=1.):
    key = float(np.percentile(xyz[..., 1][xyz[..., 1] > 0], pc)) if key is None else key; im, k = C.develop(xyz, cam.pix, stops, key, amount, white); C.save(os.path.join(OUT, name + '.png'), im, None if SMALL or not lin else xyz, note); print(name, 'grey at %.3g cd/m2, brightest %.3g' % (k, xyz[..., 1].max()), flush=True); return im


def tile(name, ims, cols, notes=None):
    from PIL import Image, ImageDraw, ImageFont
    h, w = ims[0].shape[:2]; r = -(-len(ims) // cols); g = 6; o = Image.new('RGB', (cols * w + (cols - 1) * g, r * h + (r - 1) * g)); dr = ImageDraw.Draw(o)
    for i, a in enumerate(ims):
        p = (i % cols * (w + g), i // cols * (h + g)); o.paste(Image.fromarray((np.clip(a, 0, 1) * 255.5).astype(np.uint8)), p)
        if notes: dr.text((p[0] + 18, p[1] + 14), notes[i], fill=(235, 235, 235), font=ImageFont.load_default(size=max(20, w // 42)), stroke_width=2, stroke_fill=(0, 0, 0))
    o.save(os.path.join(OUT, name + '.png'))


# ---- flight through the real stars -----------------------------------------------------------------------------------------
def ladder():
    s = sky(); ims, nt, fixed, same = [], [], None, []
    for b, pc in ((0., 86), (.5, 88), (.9, 93), (.99, 98.2), (.9999, 99.93)):
        cam = C.Camera(CEN, fov=90, w=WD, h=HT); x = K.flat_view(s, cam, CEN * b, ss=SS); g = O.gamma(np.array([b, 0, 0])); lab = f'{b:g} c   gamma {g:.3g}'; ims.append(put(f'flight-ahead-{b:g}c', x, cam, pc)); nt.append(lab)
        fixed = float(np.percentile(x[..., 1], 86)) if fixed is None else fixed; same.append(C.develop(x, cam.pix, 0, fixed)[0])
    a = [i[::2, ::2] for i in ims]; b = [i[::2, ::2] for i in same]; tile('flight-ladder', [z for q in zip(a, b) for z in q], 2, [z for q in zip([n + '   exposure set for each' for n in nt], ['same exposure as at rest'] * 5) for z in q])


def behind():
    s = sky()
    for b, pc in ((.5, 88), (.9, 90)): cam = C.Camera(-CEN, fov=90, w=WD, h=HT); put(f'flight-behind-{b:g}c', K.flat_view(s, cam, CEN * b, ss=SS), cam, pc)


def wholesky():
    s = sky()
    for b in (0., .5, .9): cam = C.Camera(CEN, w=WD, h=WD // 2, kind='sky'); put(f'whole-sky-{b:g}c', K.flat_view(s, cam, CEN * b, ss=SS, sig=.5), cam, 94 if b < .9 else 97)


def extreme():
    """The spot ahead, enlarged: far-infrared dust, then the microwave background."""
    s = sky()
    for ga, fov, pc in ((22.4, 9., 90), (70.7, 3., 88), (400., .55, 80), (1500., .147, 70)):
        b = np.sqrt((ga - 1) * (ga + 1)) / ga; cam = C.Camera(CEN, fov=fov, w=WD, h=HT); put(f'spot-ahead-gamma{ga:g}', K.flat_view(s, cam, CEN * b, ss=SS), cam, pc, amount=.6)


# ---- past a galaxy ---------------------------------------------------------------------------------------------------------
GEYE, GFLY = np.array([11.5, -19., 6.2]), O.unit([-.72, .70, -.10])
def galaxy():
    g, pts = gal(); f = field()
    for b, pc in ((0., 88), (.5, 90), (.9, 96)):
        fov = 62; look = O.unit([-.62, .77, -.27]); d = O.to_ship(look[None], GFLY * b)[0][0]; cam = C.Camera(d if b < .8 else O.unit(d + .25 * GFLY), fov=fov, w=WD, h=HT); x = X.galaxy_view(g, GEYE, GFLY * b, cam, ss=SS, points=pts); f.draw(x, cam, GFLY * b); put(f'galaxy-{b:g}c', x, cam, pc)


def galaxy_close():
    """Low over the disc: hydrogen changes colour with the angle to the flight."""
    g, pts = gal(); f = field(); e = np.array([9.6, -8.5, 1.5]); fl = O.unit([-.35, 1., -.03])
    for b, pc in ((0., 82), (.3, 86), (.6, 91)): cam = C.Camera(O.unit(fl + [-.35, 0, -.22]), fov=88, w=WD, h=HT); x = X.galaxy_view(g, e, fl * b, cam, ss=SS, points=pts); f.draw(x, cam, fl * b); put(f'galaxy-low-{b:g}c', x, cam, pc)


# ---- past a planet ---------------------------------------------------------------------------------------------------------
PSUN = O.unit([.55, -.95, .35])
def _planet_shot(name, eye, beta, sun, pc, size=2.05, up=1.):
    """Planet filling 1/size of the width; exposure read off its lit face."""
    u = O.unit(-eye); d, g = O.to_ship(u[None], beta); th = 2 * np.degrees(np.arcsin(1 / np.linalg.norm(eye))) / g[0]; cam = C.Camera(d[0], fov=min(size * th, 100), w=WD, h=HT); x = P.view(cam, eye, beta, sun, sky(), ss=SS)
    yy, xx = np.mgrid[0:HT, 0:WD]; on = np.hypot(xx - WD / 2, yy - HT / 2) < WD / size * .42; return put(name, x, cam, key=float(np.percentile(x[..., 1][on], pc)) * up)


def planet():
    """At each speed the ship is where the planet APPEARS square to the flight. By then the ship has really gone past it
    (cos = -v/c from straight ahead), so the light shows the planet's rear side: it seems to have turned round."""
    fl = np.array([0, 1., 0]); ims, nt = [], []; miss = 3.4
    for b, pc in ((0., 70), (.3, 70), (.6, 70), (.9, 85)):
        eye = np.array([miss, 0, .5 * miss / 3]) + fl * np.hypot(miss, miss / 6) * b * O.gamma(np.array([b, 0, 0])); ims.append(_planet_shot(f'planet-abeam-{b:g}c', eye, fl * b, PSUN, pc, up=.8)); nt.append(f'{b:g} c')
    tile('planet-abeam', [i[::2, ::2] for i in ims], 2, nt)


def planet_ahead():
    """Straight at the evening side. First leaves turn white and seas black; then the planet's own warmth slides into the eye."""
    v = np.array([3.1, -1.2, .7]); u = O.unit(-v); sun = O.unit([.35, -1., .3]); ims, nt = [], []
    for b, pc in ((0., 75), (.4, 75), (.7, 75), (.96, 75), (.9935, 40), (.9999, 50)): ims.append(_planet_shot(f'planet-ahead-{b:g}c', v, u * b, sun, pc, up=.8)); nt.append(f'{b:g} c')
    tile('planet-ahead', [i[::2, ::2] for i in ims], 2, nt)


# ---- holes -----------------------------------------------------------------------------------------------------------------
TURN = np.array([[1, 0, 0], [0, .94, -.34], [0, .34, .94]])
def hole():
    """One place beside a fast hole (r = 5, spin 0.95), four ways to be there."""
    s = sky(); ims, nt = [], []; r, a = 5., .95
    for kind, look, name in (('hover', [-1, .28, 0], 'held still over the stars'), ('carried', [-1, .16, 0], 'carried round with space'), ('orbit', [-1, -.1, 0], 'in a circular orbit'), ('fall', [-1, .1, 0], 'falling from far away')):
        cam = C.Camera(look, fov=112, w=WD, h=HT); x, g, b = D.hole_view(s, cam, r, np.pi / 2, a, kind, pool=pool(), turn=TURN, m=2); print(kind, 'g %.4f to %.4f' % (g[~b].min(), g[~b].max())); ims.append(put(f'hole-{kind}', x, cam, 91)); nt.append(name)
    tile('hole-four-ways', [i[::2, ::2] for i in ims], 2, nt)


# ---- faster than light -----------------------------------------------------------------------------------------------------
def warp():
    s = sky(); ims, nt = [], []
    for v, pc in ((.5, 88), (1., 90), (2., 92), (6., 95)):
        cam = C.Camera(CEN, fov=100, w=WD, h=HT); x, g, b = D.bubble_view(s, cam, W.steady(v), turn=D.axis_frame(CEN)); ims.append(put(f'warp-ahead-{v:g}c', x, cam, pc)); nt.append(f'{v:g} c, looking ahead')
    for v in (.5, 2.):
        cam = C.Camera(-CEN, fov=130, w=WD, h=HT); x, g, b = D.bubble_view(s, cam, W.steady(v), turn=D.axis_frame(CEN)); ims.append(put(f'warp-behind-{v:g}c', x, cam, 88 if v < 1 else 97)); nt.append(f'{v:g} c, looking back')
    tile('warp-bridge', [i[::2, ::2] for i in ims], 2, nt)


def warp_outside():
    """A camera at rest three bubble radii from the flight line, while the bubble goes by."""
    s = sky(); f = O.unit([0, 1., 0])
    for v, t, R in ((.7, -.6, 1.), (2., 2.6, 1.)):
        T = D.axis_frame(f); cam = C.Camera([-1, -.62 if v < 1 else .25, 0], fov=75, w=WD, h=HT); x, g, b = D.bubble_view(s, cam, W.steady(v), turn=T, x=T @ np.array([3., 0, 0]), t=t, s=6., m=2); print('g', g.min(), g.max()); put(f'warp-passing-{v:g}c', x, cam, 90)


# ---- switches ----------------------------------------------------------------------------------------------------------------
def switches():
    s = sky(); ims, nt = [], []; b = .8
    for n, sw in (('all on', O.Switches()), ('aberration off', O.Switches(aberration=0)), ('colour off', O.Switches(colour=0)), ('beaming off', O.Switches(beaming=0)), ('all off', O.Switches(0, 0, 0)), ('all half on', O.Switches(.5, .5, .5))):
        cam = C.Camera(CEN, fov=100, w=WD, h=HT); x = K.flat_view(s, cam, CEN * b, sw, ss=1); ims.append(C.develop(x, cam.pix, 0, float(np.percentile(x[..., 1], 90)))[0][::2, ::2]); nt.append(f'{b:g} c, ' + n)
    tile('switches', ims, 2, nt)


def delay():
    """A floor of beacons that all flash together. Seen now, each flash is a ring: light from far beacons is older.
    With the delay switched off every beacon shows the same moment. Straight ahead is along the flight."""
    rng = np.random.default_rng(2); u, v = np.meshgrid(np.arange(-70, 71) * .5, np.arange(-70, 71) * .5); T3 = D.axis_frame(CEN); g = (np.stack([u, v, 0 * u - 1.6], -1).reshape(-1, 3) + rng.normal(size=(141 * 141, 3)) * [.12, .12, .02]) @ T3; r = np.linalg.norm(g, axis=1); ims, nt = [], []; s = sky()
    for b, dl in ((0., 0), (0., 1), (.8, 0), (.8, 1)):
        cam = C.Camera(CEN - [0, 0, .42], fov=95, w=WD, h=HT); x = K.flat_view(s, cam, CEN * b, ss=1); t = 96.45 - dl * r; T = np.full(len(g), 5200.); fl = np.exp(-(t % 5.) * 2.2) + .004; X.add_points(x, cam, g / r[:, None], lambda gc: S.blackbody(T * gc) * (2.5e-13 / r**2 * fl)[:, None], CEN * b, sig=.7)
        ims.append(put(f'beacons-{b:g}c-{"delay" if dl else "nodelay"}', x, cam, 94, lin=False)); nt.append(f'{b:g} c, ' + ('light takes time' if dl else 'delay off'))
    tile('beacons', [i[::2, ::2] for i in ims], 2, nt)


ALL = [ladder, behind, wholesky, extreme, galaxy, galaxy_close, planet, planet_ahead, hole, warp, warp_outside, switches, delay]
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); want = sys.argv[2:]
    for f in ALL:
        if not want or f.__name__ in want: t = time.time(); f(); print(f.__name__, '%.0f s' % (time.time() - t), flush=True)
