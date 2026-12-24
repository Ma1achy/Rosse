"""The chooser: given a thing and the place it stands in, it tries hours, weathers, places to stand and lenses on tiny drafts, scores them, and proposes the best few as data a saved scene can hold. It lights with what the place really has: the sun on its own path over the sky, the weathers of the climate, the lamps of the thing itself.
A tracer is anything with `kind` ('ground' or 'space') and draw(views, w, h, spp) -> [(light h w 3, seen h w 4)], where `seen` is: share of the sun arriving, share facing the sun, surface colour, distance. See tracers.py.

Scores, each 0..1 (weights and targets are OURS, from the brief and the sources in docs/objects/cinematic-light.md; not fitted to people's votes):
  form     how much the light on the thing changes over middling distances with its colours divided out: side light, cast shadow, relief
  sunlit   the sun reaches part of the thing: neither all nor nothing
  apart    the thing against what is behind and round it, in stops: lit wall on dark sky, or dark shape on bright sky
  frame    it is large enough, not cut off, not hidden
  depth    near, middle and far all there, each of its own brightness (ground only)
  spread   some black, a touch of white, stops between
  hour     low sun from side or behind the thing; a sun behind the camera or overhead costs. Never noon from the front: such views are not even tried"""
import math, json, dataclasses, numpy as np
from scipy.ndimage import uniform_filter, gaussian_filter, binary_dilation
import film as F
W, H = 160, 100
@dataclasses.dataclass
class Thing:
    at: tuple                      # middle, m
    size: float                    # radius of a ball that holds it, m
    box: tuple | None = None       # half widths along x, y, z when it is long or tall
    lamps: bool = False            # it shines by itself: dusk and night are worth trying
    eye: tuple | None = None       # a place to stand that must be kept; None: free
    look: tuple | None = None
    lens: float | None = None      # focal length on 36 mm that must be kept
    eyes: float = 1.6              # height of the eye over the ground, m
    up: tuple = (0., 0., 1.)       # in space: the thing's own upright, which the picture keeps upright
@dataclasses.dataclass
class Place:
    lat: float = 45.; decl: float = 10.        # latitude; how far the sun stands north of the equator that day, degrees. Any world: tilt times the sine of its season
    weathers: tuple = ('clear', 'high', 'haze', 'mist', 'broken', 'storm', 'after')     # what the climate allows
    north: float = 90.                         # which way is north, degrees from +x towards +y
def path(p, n=97):
    """The sun's way over the sky that day: (direction it stands in, height), degrees, at even steps of the day."""
    f, d = math.radians(p.lat), math.radians(p.decl); o = []
    for i in range(n):
        t = (i / (n - 1) * 2 - 1) * math.pi; e = math.asin(max(-1, min(1, math.sin(f) * math.sin(d) + math.cos(f) * math.cos(d) * math.cos(t)))); a = math.atan2(-math.cos(d) * math.sin(t), math.sin(d) * math.cos(f) - math.cos(d) * math.sin(f) * math.cos(t)); o.append(((p.north - math.degrees(a)) % 360, math.degrees(e)))    # a: from north towards east
    return o
def hours(p, night=False):
    """Suns worth trying: rising and setting at the low heights that model a thing, a middling one for each side, and dusk when there are lamps. Where the sun never comes so low (or so high) the nearest it does."""
    q = path(p, 961); top = max(e for _, e in q); o = []
    for half in (q[:481], q[480:]):
        for e in (4., 9., 16., 27.) + ((-4.,) if night else ()):
            a, z = min(half, key=lambda s: abs(s[1] - e))
            if (z > -7 and abs(z - e) < 6 or z == top) and (z > .5 or night): o.append((round(a, 1), round(z, 2)))
    return sorted(set(o)) or [(q[480][0], max(top, 3.))]
def turn(a, b): return abs((a - b + 180) % 360 - 180)
def aim(eye, look): d = np.subtract(look, eye); return math.degrees(math.atan2(d[1], d[0])) % 360, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
def fair(view, kind='ground'):
    """The rule that keeps the dull picture out: no sun behind the camera, none high over the thing."""
    a, _ = aim(view['eye'], view['look']); s, e = view['sun']; off = turn(s, a)      # 0: looking at the sun; 180: sun at one's back
    return off <= 140 and (e <= 38 or kind == 'space')
def rays(view, w, h):
    e, l = np.array(view['eye'], float), np.array(view['look'], float); f = l - e; f /= np.linalg.norm(f); u = np.array(view.get('up', (0, 0, 1.))); r = np.cross(f, u); r /= np.linalg.norm(r); u = np.cross(r, f); t = 18. / view['lens']; x, y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (1 - (np.arange(h) + .5) / h * 2) * h / w); d = f + r * (x * t)[..., None] + u * (y * t)[..., None]; return e, d / np.linalg.norm(d, axis=-1, keepdims=True)
def mask(thing, view, dep):
    """Pixels that show the thing: where the ray ends inside its box (or ball)."""
    h, w = dep.shape; e, d = rays(view, w, h); p = e + d * np.minimum(dep, 1e7)[..., None] - np.array(thing.at, float); b = np.array(thing.box or (thing.size,) * 3) * 1.03
    if thing.box: return (np.abs(p) < b).all(-1) & (p[..., 2] > -b[2] * .97)
    return (p * p).sum(-1) < b[0] ** 2
def bell(x, a, b, w): return math.exp(-(max(a - x, 0, x - b) / w) ** 2)
def key(light, seen, m, view, night=False, kind='ground'):
    """`spot`, and by day opened up by as much as .7 stops while no hundredth of the picture comes near paper white."""
    k, zone = spot(light, seen, m, view, night, kind)
    if kind != 'ground' or view['sun'][1] < 0: return k, zone
    f = F.Film(**F.FILMS[kind]); top = float(np.percentile(light @ F.LUM, 99)) * F.GREY / k * 2 ** zone; t = np.linspace(0, .7, 8); fit = F.tone(top * 2 ** t, f) < .80
    return k, zone + float(t[fit].max() if fit.any() else 0)
def spot(light, seen, m, view, night=False, kind='ground'):
    """What the exposure is set on: the thing's sunlit faces; when none are lit, the light behind it, so that it stands as a shape; at dusk the whole thing. -> light, zone"""
    y = light @ F.LUM; g = lambda k: float(np.exp(np.log(np.maximum(y[k], 1e-9)).mean())); lit = m & (seen[..., 0] > .5) & (seen[..., 1] > .3); e = view['sun'][1]; low = min(0., (e - 8) * .055) if kind == 'ground' else 0.       # evening is printed as evening
    if lit.sum() > max(12, .05 * m.sum()): return g(lit), .8 + low + 1.1 * max(0., 1 - lit.sum() / (.4 * m.sum()))      # where the sun finds only the gables one opens up for the street below them
    ring = binary_dilation(m, iterations=max(2, y.shape[1] // 12)) & ~m
    if e > 0 and ring.sum() > 12 and g(ring) > 1.5 * (g(m) if m.any() else 0): return g(ring), 1.0 + low
    return (g(m) if m.sum() > 12 else F.lit_key(y)), (-.7 if e < 0 else -.4)
def score(thing, view, light, seen, kind='ground'):
    dep = seen[..., 3]; h, w = dep.shape; m = mask(thing, view, dep); share = float(m.mean()); zero = dict(total=0., form=0., sunlit=0., apart=0., frame=0., depth=0., spread=0., hour=0.)
    if share < .012: return zero
    k, zone = key(light, seen, m, view, kind=kind); film = {**F.FILMS[kind], 'gain': F.GREY / k * 2 ** zone}; pic = F.develop(light, F.Film(**{**film, 'grain': 0., 'soft': 0.}), spots=False); s = F.spread(pic); shown = np.asarray(pic, float) / 255 @ F.LUM; n = m.astype(float); mean = lambda x, r: uniform_filter(x * n, r) / np.maximum(uniform_filter(n, r), 1e-3)
    g = np.log2(np.maximum(light @ F.LUM / np.maximum(seen[..., 2], .02), 1e-7)); r = max(5, int(math.sqrt(m.sum()) * .5)) | 1; c = mean(g, 3); v = np.sqrt(np.maximum(mean(c * c, r) - mean(c, r) ** 2, 0)); form = 1 - math.exp(-float(v[m].mean()) / .8)
    face = m & (seen[..., 3] < 1e6); lit = float((seen[..., 0] * np.minimum(seen[..., 1] * 1.2, 1))[face].mean()); night = view['sun'][1] < 0
    ring = binary_dilation(m, iterations=max(2, w // 14)) & ~m; edge = m & binary_dilation(~m, iterations=2); near = binary_dilation(m, iterations=3) & ~m; stops = abs(float(np.log2(shown[edge] ** 2.2 + .002).mean() - np.log2(shown[near] ** 2.2 + .002).mean())) if near.any() and edge.any() else 0.; apart = 1 - math.exp(-stops / 1.1); shape = 1 - math.exp(-max(0., stops - 1) / 1.2)
    # A wall as bright as the air behind it, or one that the sun meets square on, looks flat however well its edges stand out.
    sun = face & (seen[..., 0] > .5); tell = 1.; rake = 1.
    if kind == 'ground' and not night and sun.sum() > .15 * m.sum() and ring.any():
        tell = 1 - math.exp(-abs(math.log2(float(shown[sun].mean()) ** 2.2 + .002) - math.log2(float(shown[ring].mean()) ** 2.2 + .002)) / .6); rake = bell(float(seen[..., 1][sun].mean()), .15, .62, .2)
    apart *= .6 + .4 * tell; form *= .65 + .35 * rake
    sunlit = 1. if night else max(bell(lit, .16, .62, .14), .85 * shape)      # a dark shape on bright air needs no sun on its face
    ys, xs = np.nonzero(m); wide = (xs.max() - xs.min() + 1) / w; tall = (ys.max() - ys.min() + 1) / h; cut = ((m[:, 0].sum() + m[:, -1].sum()) / h + (m[0].sum() + (0 if kind == 'ground' else m[-1].sum())) / w); frame = bell(max(wide, tall), .42, .9, .16) * math.exp(-2.5 * cut) * bell(share, .05, .5, .1)
    if kind == 'ground':
        D = float(np.median(dep[m])); y = shown; planes = [dep < .45 * D, (dep >= .45 * D) & (dep < 2.2 * D), dep >= 2.2 * D]; sh = [p.mean() for p in planes]; me = [float(y[p].mean()) if p.any() else 0. for p in planes]; room = float(np.prod([min(1, x / .10) for x in sh]) ** (1 / 3)); depth = max(.1, room) * (.4 + .3 * min(1, abs(me[1] - me[0]) / .10) + .3 * min(1, abs(me[2] - me[1]) / .15)); spread = bell(s['black'], .02, .34, .15) * bell(s['white'], .0005, .05, .08) * bell(s['stops'], 4.5, 9, 2)
    else: depth = 1.; spread = bell(s['black'], .10, .80, .15) * bell(s['white'], .0005, .05, .08)
    a, _ = aim(view['eye'], view['look']); off = turn(view['sun'][0], a); e = view['sun'][1]; hour = bell(off, 30, 108, 30) * (bell(e, 1.5, 24, 12) if kind == 'ground' else 1.); r = dict(form=form, sunlit=sunlit, apart=apart, frame=frame, depth=depth, spread=spread, hour=hour); wt = dict(form=1.4, sunlit=1., apart=1., frame=1.2, depth=.7, spread=1., hour=.8)
    if night: r['hour'] = 1.; r['form'] = max(form, .6 * apart)
    r = {q: float(v) for q, v in r.items()}; r['total'] = math.exp(sum(wt[q] * math.log(max(v, .03)) for q, v in r.items()) / sum(wt.values())) if fair(view, kind) else 0.
    r.update(film=film, lit=lit, share=share, black=s['black'], white=s['white']); return r
def tops(tracer, thing, reach, n=192):
    """Heights all round the thing, seen from above: works for any tracer. -> height(x, y), and whether a place is open"""
    x, y, z = thing.at; up = max(6 * reach, 60.); v = dict(eye=(x, y, z + up), look=(x, y + 1e-3 * up, z), lens=18 * up / reach, sun=(135., 40.), sky='clear', fog=0); (_, seen), = tracer.draw([v], n, n, 1); e, d = rays(v, n, n); p = e + d * seen[..., 3:4]; h = np.where(seen[..., 3] > 1e5, np.nan, p[..., 2])
    def at(a, b): i, j = (np.array([(a - x) / reach, (y - b) / reach]) * .5 + .5) * n; i, j = int(np.clip(i, 1, n - 2)), int(np.clip(j, 1, n - 2)); q = h[j - 1:j + 2, i - 1:i + 2]; return (float(np.nanmedian(q)), float(np.nanmax(q) - np.nanmin(q))) if np.isfinite(q).any() else (z, 9e9)
    return at
def stands(tracer, thing, kind):
    """Places to stand: all round, a long lens from afar and a wide one near, on open ground at the height of an eye."""
    if thing.eye: return [dict(eye=thing.eye, look=thing.look or thing.at, lens=thing.lens or 35.)]
    o = []; b = thing.box or (thing.size,) * 3; tall = b[2]; r = thing.size; lenses = [thing.lens] if thing.lens else [24., 45., 85.]
    if kind == 'space':
        z = np.array(thing.up, float); x = np.cross(z, (z[1], z[2], z[0])); x /= np.linalg.norm(x); y = np.cross(z, x)
        return [dict(eye=tuple((np.array(thing.at) + r * l / 36 * 2.7 * ((x * math.cos(a) + y * math.sin(a)) * math.cos(u) + z * math.sin(u))).tolist()), look=thing.at, lens=l, up=thing.up) for l in lenses for a in np.radians(np.arange(0, 360, 36)) for u in np.radians((-52, -28, -9, 9, 28, 52))]
    far = max(r * l / 36 * 2.6 for l in lenses); high = tops(tracer, thing, far * 1.1); foot = thing.at[2] - tall
    for l in lenses:
        for a in range(0, 360, 30):
            q = math.radians(a + 7 * (l > 30)); wide = math.hypot(b[0] * math.sin(q), b[1] * math.cos(q)); d = max(wide * l / 18 * 1.45, tall * l / 11.25 * 1.5, 2.); x, y = thing.at[0] + d * math.cos(q), thing.at[1] + d * math.sin(q); z, rough = high(x, y)
            if rough > max(1.5, .25 * d / 10): continue     # a roof, a crown, a cliff
            side = np.array([-math.sin(q), math.cos(q)]) * .16 * wide * (1 if a % 60 else -1); o.append(dict(eye=(x, y, z + thing.eyes), look=(thing.at[0] + side[0], thing.at[1] + side[1], foot + tall * 1.12), lens=l))
    return o or [dict(eye=(thing.at[0] - 3 * r, thing.at[1] - 2 * r, thing.at[2] + r), look=thing.at, lens=35.)]
def moment(view, thing, sky):
    """Broken cloud is waited for: sun on the thing, shade on the ground before it."""
    if sky not in ('broken', 'storm', 'after'): return {}
    e, t = np.array(view['eye'], float), np.array(thing.at, float); n = e + (t - e) * .3; r = thing.size; return dict(moment=(*t, .8 * r, float(n[0]), float(n[1]), float(e[2] - 1), max(.18 * float(np.linalg.norm(t - e)), 4.)))
def apart(ranked, n):
    """The best few that are really different: another side, another hour or another weather."""
    o = []
    for r in ranked:
        a = aim(r['eye'], r['look'])[0]
        if all(turn(a, aim(q['eye'], q['look'])[0]) > 25 or turn(r['sun'][0], q['sun'][0]) > 40 or r['sky'] != q['sky'] for q in o): o.append(r)
        if len(o) == n: break
    return o
def choose(tracer, thing, place=None, n=3, seed=1, say=None, tries=(72, 40), suns=None):
    """-> the best `n` proposals, best first, and all that were tried. Same seed, same choice."""
    place = place or Place(); kind = tracer.kind; g = np.random.default_rng(seed); cams = stands(tracer, thing, kind); suns = suns or (hours(place, thing.lamps) if kind == 'ground' else [(float(a), float(e)) for a in range(0, 360, 30) for e in (-25, 5, 35)]); w0 = 'clear' if 'clear' in place.weathers else place.weathers[0]
    one = [dict(c, sun=s, sky=w0) for c in cams for s in suns]; one = [v for v in one if fair(v, kind)] or [dict(c, sun=(aim(c['eye'], c['look'])[0] + 70, 12.), sky=w0) for c in cams]
    if len(one) > tries[0]: one = [one[i] for i in sorted(g.permutation(len(one))[:tries[0]])]
    def draw(vs): vs = [{**v, **moment(v, thing, v['sky'])} for v in vs]; return [dict(v, **score(thing, v, l, s, kind)) for v, (l, s) in zip(vs, tracer.draw(vs, W, H, 4))]
    a = sorted(draw(one), key=lambda r: -r['total']); keep = lambda r: {k: r[k] for k in ('eye', 'look', 'lens', 'sun', 'sky', 'up') if k in r}; two = []; line = path(place, 961)
    for r in apart(a, 6):
        if kind == 'ground': two += [{**keep(r), 'sky': s} for s in place.weathers if s != w0]
        for _ in range(3):       # small steps: another minute of the same day, a step aside
            v = keep(r); s = v['sun']; q = min(range(961), key=lambda i: turn(line[i][0], s[0]) * math.cos(math.radians(s[1])) + abs(line[i][1] - s[1])); v['sun'] = tuple(round(x, 2) for x in line[int(np.clip(q + g.normal(0, 14), 0, 960))]) if kind == 'ground' else s if len(suns) == 1 else (s[0] + g.normal(0, 12), float(np.clip(s[1] + g.normal(0, 9), -80, 80)))
            if v['sun'][1] < (-5 if thing.lamps else .8) and kind == 'ground': v['sun'] = s
            if not thing.eye and kind == 'ground': d = np.subtract(v['eye'], v['look']); t = g.normal(0, .12); k = math.exp(g.normal(0, .08)); v['eye'] = tuple(np.add(v['look'], [k * (d[0] * math.cos(t) - d[1] * math.sin(t)), k * (d[0] * math.sin(t) + d[1] * math.cos(t)), d[2]]).tolist())
            if not thing.eye and kind == 'space': d = np.subtract(v['eye'], v['look']); q = d + g.normal(0, .14, 3) * np.linalg.norm(d); v['eye'] = tuple((np.array(v['look']) + q * np.linalg.norm(d) / np.linalg.norm(q) * math.exp(g.normal(0, .06))).tolist())
            two.append(v)
    b = draw([v for v in two if fair(v, kind)][:tries[1] + 12]); ranked = sorted(a + b, key=lambda r: -r['total']); best = apart(ranked, n)
    if say: say(f"{len(ranked)} drafts; best {best[0]['total']:.2f}, middle {np.median([r['total'] for r in ranked]):.2f}")
    return best, ranked
def plain(r): return {k: ([round(float(x), 4) for x in v] if isinstance(v, (tuple, list)) else v if isinstance(v, (str, dict)) else round(float(v), 4)) for k, v in r.items()}
