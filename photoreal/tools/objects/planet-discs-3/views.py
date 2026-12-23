"""The views that are kept. python views.py <name> [width]"""
import sys, time; from look import *; import scenes
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600; H = W * 5 // 8; BIG = W >= 1200
FULL = dict(shape=(648, 160, 768), octaves=5) if BIG else dict(shape=(400, 96, 480), octaves=4)
WEDGE = dict(shape=(560, 280, 800), octaves=6) if BIG else dict(shape=(300, 140, 420), octaves=5)
J = lambda **k: jet(**k) if os.path.exists('cache/jet-1.npz') else NOJET
NP = 2 if BIG else 1; PK = 3e6 if BIG else 8e5


def e(r, a, z): return np.array([r * math.cos(a), r * math.sin(a), z])


def shoot(s, name, c, um=EYE, bg=None, passes=NP, q=0.8, fine=0, lines=None, **k): a = s.image(c, um, passes=passes, q=q, fine=fine, bg=sky(c, um) if bg is None else bg, packets=PK, lines=lines); return finish(name, a, s, c, **k)


def gap(kind='giants', n=1, which='pwo'):
    n = int(n); s = scenes.make(kind, **FULL); p = s.planets[n]['pos']; r = math.hypot(p[0], p[1]); a = math.atan2(p[1], p[0]); print('planet at', r, 'its disc', s.planets[n]['disc'])
    s.zoom(0.45 * r, 2.6 * r, a + 0.12, 0.62, lat=0.36, **WEDGE)
    c = Camera(e(r + 2.6, a + 0.125, 3.3), e(r - 4.0, a - 0.055, -0.9), fov=62, w=W, h=H)
    if 'p' in which: shoot(s, 'gap-planet', c, fine=0, q=0.85, passes=NP, pct=84, local=.7, latitude=.82, text='a young planet and its own small disc, in the gap it keeps open', sub=f'planet {r:.0f} au from the star; its disc {2 * s.planets[n]["disc"]:.1f} au across; the star stands just outside, upper right; the small point is the other planet')
    c = Camera(e(r - 20, a + 0.35, 9.), e(r + 4, a - 0.05, 0.), fov=48, w=W, h=H)
    if 'w' in which: shoot(s, 'gap-wall', c, fine=0, q=0.85, passes=NP, pct=88, local=.7, latitude=.78, text='the wall of the gap, lit by the star behind the eye', sub='the planet and the streams that cross to it lie before the wall')
    if 'o' not in which: return
    c = Camera(e(r * 1.75, a - 0.62, 0.95 * r), e(r * 0.72, a + 0.10, 0.0), fov=50, w=W, h=H); shoot(s, 'gap-over', c, fine=0, q=0.85, passes=NP, pct=74, text='over the wall and down into the gap: the streams that feed the planet', sub='star dimmed 50 times')


def surface(kind='main'):
    s = scenes.make(kind, **FULL); a = 5.0; r = 92.0; s.zoom(26, 230, a + 0.5, 0.80, lat=0.44, **WEDGE)
    c = Camera(e(120, a + .1, 32.), e(36, a + 0.72, 0.), fov=48, w=W, h=H); shoot(s, 'surface', c, fine=0, q=0.85, passes=NP, pct=70, text='low over the surface, starlight from the left', sub='the shadows run outwards')
    c = Camera(e(128, a, 40.), e(14, a + 0.3, -2.), fov=46, w=W, h=H); shoot(s, 'surface-star', c, fine=0, q=0.85, passes=NP, pct=70, text='the same place, turned towards the star')


def mm(s, c, dist, text, beam=3.0, pct=99.6, earth=45.0, name=None):
    import sand; T = sand.view(s, c, beam_au=beam, dist=dist, ss=3, earth=earth); hi = float(np.percentile(T, pct)); im = label(Image.fromarray((sand.heat(T, hi) * 255).astype('u1')), text, f'false colour, 0 to {hi:.0f} K, {beam:.0f} au beam', c, dist)
    if name: im.save(f'out/{name}.png')
    return im


def bands(kind='vortex', inc=38):
    """One system, one camera, four kinds of light."""
    s = scenes.make(kind, J(), **FULL); c = Camera.orbit(20000, float(inc), 20, 440, w=W, h=H); k = dict(dist=20000, occult=.02); ims = []
    ims.append(shoot(s, f'band-1-visible', c, EYE, text='starlight on fine dust, visible', sub='0.66 / 0.55 / 0.45 um: the skin of the disc', **k))
    ims.append(shoot(s, f'band-2-near', c, NIR, text='starlight on fine dust, near infrared', sub='2.2 / 1.65 / 1.22 um: a little deeper', **{**k, 'occult': .003}, wb='auto', sat=1.6))
    ims.append(shoot(s, f'band-3-warm', c, MIR, text='warm dust', sub='21 / 12.8 / 7.7 um: heat of the inner rim and the walls that face the star', **{**k, 'occult': .003}, wb='auto', sat=1.0, pct=88))
    ims.append(mm(s, c, 20000, 'cold sand in the middle layer, 1.25 mm', name='band-4-mm')); save_(tile(ims, 2), 'bands')


def save_(im, n): im.save(f'out/{n}.png'); print('wrote', n, im.size, flush=True)


KINDS = dict(giants=(24, 20, 420, 'two young giants share one gap'), vortex=(20, 20, 440, 'a gap edge that rolled up into a vortex'), snow=(12, 20, 330, 'calm and old: rings at three snow lines'), companion=(28, 20, 440, 'a second star pulls out two arms'), infall=(32, 20, 620, 'gas still falling in stirs it'), heavy=(22, 20, 420, 'so heavy that its own weight breaks it into arms'), broken=(18, 20, 460, 'the inner disc has tipped over and throws two shadows'), main=(35, 20, 420, 'three planets of unequal mass'))


def one(k):
    inc, az, wd, t = KINDS[k]; s = scenes.make(k, J() if k in ('main', 'infall') else None, **({**FULL, 'shape': (504, 320, 768)} if k == 'broken' and BIG else FULL)); c = Camera.orbit(20000, inc, az, wd, w=W, h=H); shoot(s, f'kind-{k}', c, dist=20000, text=t, sub='visible light, star dimmed 50 times', pct=89 if k == 'companion' else 84); mm(s, c, 20000, t + ', 1.25 mm', name=f'kind-{k}-mm')


def kinds(): ks = 'giants vortex snow companion infall heavy broken main'.split(); save_(tile([Image.open(f'out/kind-{k}.png') for k in ks], 2), 'kinds'); save_(tile([Image.open(f'out/kind-{k}-mm.png').resize((W // 2, H // 2)) for k in ks], 4), 'kinds-mm')


def angles():
    s = scenes.make('main', J(), **FULL)
    for i in (8, 50, 87.5): c = Camera.orbit(20000, i, 20, 480, w=W, h=H); shoot(s, f'visible-{i:g}', c, dist=20000, text=f'{i:g} degrees', sub='visible light, star dimmed 50 times')
    c = Camera.orbit(20000, 82, 20, 1500, w=W, h=H); shoot(s, 'jet-wide', c, dist=20000, text='the jet and its slow wind', pct=93); shoot(s, 'jet-filters', c, lines=FILTERS, dist=20000, text='the same, line filters', sub='[S II] red, hydrogen green, [O III] blue', pct=93)


def young(only=''):
    s = scenes.make('young', J(lum=2e-3, unit=36.0), **FULL)                         # the same flow read 3.6 times larger: a stronger, younger jet
    for i, az, wd, um in ((68, 30, 5000, JW),) if only else ((68, 30, 5000, EYE), (72, 200, 1300, EYE), (68, 30, 5000, JW)): d = 8 * wd; c = Camera.orbit(d, i, az, wd, w=W, h=H); shoot(s, f'young-{wd}' + ('-ir' if um is JW else ''), c, um, dist=d, text='still falling together' + (', 4.4 / 3.0 / 2.0 um' if um is JW else ''), pct=88, local=.7, latitude=.85, wb='auto' if um is JW else (.92, 1, 1.12))


if __name__ == '__main__': t = time.time(); f, *a = sys.argv[1].split(':'); globals()[f](*a); print(f'{time.time() - t:.0f} s')
