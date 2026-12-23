"""Still pictures and sheets. python pictures.py OUT name ...   (1920 px wide; SMALL=1 for quick looks)"""
import math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import hole as H, gas as G, fly as F, camera as C, films as M, flyby as P, observer as O, sky2 as Y
SMALL = bool(os.environ.get('SMALL')); W, HT = (960, 540) if SMALL else (1920, 1080); SS = 1 if SMALL else 3; rad = math.radians; OUT = '.'


def save(name, x, cam, key=None, glare=.35, note=None, wide=None):
    key = key or max(F.meter(x), 0 if wide is None else .2 * F.meter(wide)); im = F.develop(x, cam.pix, key, glare, wide); C.save(os.path.join(OUT, 'views', name + '.png'), im, None, note)
    if not SMALL: k = float(max(x.max(), 1e-30)) / 6e4; os.makedirs(os.path.join(OUT, 'linear'), exist_ok=True); h, w = x.shape[0] // 2 * 2, x.shape[1] // 2 * 2; z = x[:h, :w]; np.savez_compressed(os.path.join(OUT, 'linear', name + '.npz'), xyz=((z[::2, ::2] + z[1::2, ::2] + z[::2, 1::2] + z[1::2, 1::2]) / 4 / k).astype(np.float16), scale=k)
    print(name, 'grey %.3g brightest %.3g cd/m2' % (key, x[..., 1].max()), flush=True); return im


def sheet(name, ims, cols, notes, width=1920):
    w = (width - 6 * (cols - 1)) // cols; h = ims[0].shape[0] * w // ims[0].shape[1]; r = -(-len(ims) // cols); o = Image.new('RGB', (width, r * h + 6 * (r - 1)), (24, 24, 26)); d = ImageDraw.Draw(o); f = ImageFont.load_default(size=max(14, w // 40))
    for i, (a, t) in enumerate(zip(ims, notes)): p = (i % cols * (w + 6), i // cols * (h + 6)); o.paste(Image.fromarray((np.clip(a, 0, 1) * 255.5).astype(np.uint8)).resize((w, h), Image.LANCZOS), p); d.text((p[0] + 10, p[1] + 8), t, fill=(225, 228, 232), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    os.makedirs(os.path.join(OUT, 'sheets'), exist_ok=True); o.save(os.path.join(OUT, 'sheets', name + '.png'))


def hour(r, a): rp = H.rplus(a); return f'{r / rp:.2f} horizon radii, ' + ('outside' if r > rp * 1.0001 else 'inside')
def falls(name, fl, shots, ss=SS):
    ims, nt = [], []
    for r, yaw, pit, fov in shots:
        cam = C.Camera(F.aim(yaw, pit), (0, 0, 1), fov=fov, w=W, h=HT); f = lambda c, k: fl.frame(fl.state(r), c, ss=k, N=40); x = f(cam, 1 if SMALL else max(ss, 8 if r < .1 else ss)); y = yaw % 360; ims.append(save(f'{name}-r{r:g}', x, cam, wide=F.around(cam, f))); nt.append(hour(r, fl.a) + (', looking in' if min(y, 360 - y) < 35 else ', looking out' if abs(y - 180) < 35 else ', looking sideways'))
    sheet(name, ims, 2, nt)


def still_hole(): falls('fall-no-spin', F.Fly(0., th=rad(80)), [(8, 0, 0, 80), (2.0, 24, 0, 104), (1., 56, 0, 104), (.5, 178, 8, 104), (.3, 252, 0, 104), (.05, 274, 0, 60)])
def fed(): falls('fall-spin-fed', F.Fly(.9, th=rad(77), gas=G.Gas(.9, tau=9.), rend=H.rminus(.9) + .002), [(30, 0, 0, 60), (9, 6, 0, 84), (2.2, 18, 0, 100), (1.25, 62, 0, 104), (.85, 100, -4, 104), (.62, 285, 0, 100)])
def starving(): falls('fall-no-spin-starving', F.Fly(0., th=rad(79), gas=G.Gas(0., tau=1.2e-11)), [(26, 0, 0, 62), (8, 0, 0, 86), (2.4, 14, 0, 100), (1.5, 50, 0, 104), (.6, 250, 0, 104), (.2, 266, 0, 90)])


def whole():
    """The whole sky at five depths: hole in the middle, straight out at the left and right ends."""
    fl = F.Fly(0., th=rad(80)); ims, nt = [], []
    for r in (6., 3., 2., 1., .3, .1): cam = C.Camera(F.aim(0, 0), (0, 0, 1), w=W, h=W // 2, kind='sky'); x = fl.frame(fl.state(r), cam, ss=SS); ims.append(save(f'whole-sky-r{r:g}', x, cam, glare=.2)); nt.append(hour(r, 0.))
    sheet('whole-sky', ims, 2, nt)


def ways():
    """One place, three ways to have got there."""
    E, L = H.orbit(6., 0.); ims, nt = [], []
    for r in (3., 1.):
        for n, k in (('far', dict()), ('dropped-at-6', dict(r0=6., E=math.sqrt(2 / 3))), ('orbit-then-plunge', dict(r0=5.9, E=E, L=L * .999))): fl = F.Fly(0., th=rad(90 if 'orbit' in n else 80), **k); cam = C.Camera(F.aim(0, 0), (0, 0, 1), w=W, h=W // 2, kind='sky'); x = fl.frame(fl.state(r), cam, ss=SS); ims.append(save(f'ways-{n}-r{r:g}', x, cam, glare=.2)); nt.append(n.replace('-', ' ') + ', ' + hour(r, 0.))
    sheet('ways-to-fall', ims, 3, nt)


def switches():
    ims, nt = [], []
    for a, gas, r in ((0., None, 6.), (0., None, 2.3), (.9, G.Gas(.9, tau=9.), 4.), (0., None, 1.)):
        fl = F.Fly(a, th=rad(78), gas=gas, rend=.6 if a else .01)
        for on in (1., 0.): cam = C.Camera(F.aim(8 if r > 2 else 50, 0), (0, 0, 1), fov=100, w=W, h=HT); x = fl.frame(fl.state(r), cam, on=on, ss=SS); ims.append(save(f'switch-{"on" if on else "off"}-spin{a:g}-r{r:g}', x, cam)); nt.append(('own-motion effects on, ' if on else 'off, ') + hour(r, a))
    sheet('switches-near-a-hole', ims, 2, nt)


def strip(kinds=((0, 'planet'), (1, 'station'), (2, 'star'))):
    """The pass at three speeds: rows are speeds, columns even steps of the seen angle."""
    for kind, nm in kinds:
        ims, nt = [], []
        for v in (.5, .9, .99):
            T = M.clocks(v, 9, min(kind, 1) if kind != 2 else 0)
            for t in T[2:7]: x, cam = M.pass_view(kind, v, t, (1, 1, 1), 640, 420, 2 if SMALL else 5, fov=(30 if v < .9 else 22 if v < .99 else 16) if kind == 2 else {(0, .9): 56, (0, .99): 36, (1, .99): 52}.get((kind, v))); ims.append(F.develop(x, cam.pix, M.meter_thing(x) if kind < 2 else float(np.percentile(x[..., 1], 99.5)) / 2.2)); nt.append(f'{v:g} c')
        sheet('pass-' + nm, ims, 5, nt, 2560)


def parts():
    """Shape, then colour, then beaming, then all."""
    for kind, nm, v, t in ((0, 'planet', .9, -.15), (0, 'planet', .99, .1), (1, 'station', .5, .0), (1, 'station', .9, .2), (1, 'station', .99, .1)):
        ims, nt = [], []
        for on, w in (((1, 0, 0), 'shape only'), ((1, 1, 0), 'shape and colour'), ((1, 0, 1), 'shape and beaming'), ((1, 1, 1), 'all together')): x, cam = M.pass_view(kind, v, t, on, W, HT, 1 if SMALL else 5); im = save(f'{nm}-{v:g}c-{w.replace(" ", "-")}', x, cam, M.meter_thing(x)); ims.append(im); nt.append(f'{v:g} c, {w}')
        sheet(f'{nm}-{v:g}c', ims, 2, nt)


def two_ways():
    """The same event drawn for a flying camera and for a flying thing: only the stars differ."""
    ims, nt = [], []
    for kind, v, t in ((0, .9, -.15), (1, .9, .2)):
        for own, w in ((True, 'the camera flies'), (False, 'the thing flies')): x, cam = M.pass_view(kind, v, t, (1, 1, 1), W, HT, 1 if SMALL else 4, own_sky=own); ims.append(save(f'two-ways-{"planet" if kind == 0 else "station"}-{"camera" if own else "thing"}', x, cam, M.meter_thing(x))); nt.append(w)
    sheet('two-ways', ims, 2, nt)


def moon():
    """Low past a small moon, 0.5 c and 0.9 c, and the still view."""
    ims, nt = [], []; m = P.TILT.T @ P.MOONS[0, :3]
    for v in (0., .5, .9):
        b = np.array([0, v, 0.]); eye = m + [.42, .10, .10]; d = O.to_ship(O.unit(m - eye)[None], b)[0][0]; cam = C.Camera(d, (0, 0, 1), fov=66, w=W, h=HT); x = P.view(0, cam, eye, b, M.PSUN, (1, 1, 1), F.sky(), 1 if SMALL else 5); ims.append(save(f'moon-{v:g}c', x, cam, M.meter_thing(x))); nt.append(f'{v:g} c')
    sheet('moon', ims, 3, nt)


def warp():
    side = np.cross([0, 0, 1], M.CEN); ims, nt = [], []
    for v in (0., .5, 1., 2., 5., 10.):
        k0 = None
        for w, q in (('ahead', M.CEN), ('sideways', side), ('behind', -M.CEN)): cam = C.Camera(q, (0, 0, 1), fov=90, w=W, h=HT); x = M.ftl_view(cam, 0, v); k = F.meter(x); k0 = k0 or k; ims.append(save(f'warp-{w}-{v:g}c', x, cam, max(k, k0 / 3e4))); nt.append(f'{v:g} c, {w}')
    sheet('warp', ims, 3, nt)


ALL = [still_hole, fed, starving, whole, ways, switches, strip, parts, two_ways, moon, warp]
if __name__ == '__main__':
    OUT = sys.argv[1]
    for f in ALL:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]: t = time.time(); f(); print(f.__name__, '%.0f s' % (time.time() - t), flush=True)
