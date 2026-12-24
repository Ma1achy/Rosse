"""One call: a scene in, light and view proposed, a picture out.

from picture import picture;  picture(tracer, thing, 'out/name', place=Place(lat=52))          -> name.png, name.json (the choice, as data)
python3 picture.py SCENE.scene OUT [thing=x,y,z,r | thing=x,y,z,hx,hy,hz] [view=FILE.view] [eye=x,y,z look=x,y,z lens=35] [lat=45 decl=10] [skies=clear,broken] [lamps=1] [sun=az,el sky=clear] [free=1: find another place to stand] [size=1600x1000 spp=24] [n=1] [zone=0] [sheet=1]
Nothing but the scene is needed. With a view and no thing, the thing is what the maker's own camera looks at. sun and sky given: they are kept, and only the rest is chosen."""
import sys, os, json, time, math, numpy as np
from PIL import Image
import film as F, choose as C, tracers as T
def looked_at(tracer, view):
    """The thing the maker's own camera is turned to: what stands up in the middle of its frame, or, where all lies flat, the ground there."""
    w, h = 160, 100; (_, s), = tracer.draw([dict(view, sun=(135., 40.), sky='clear', fog=0)], w, h, 3); dep = s[..., 3]; e, r = C.rays(view, w, h); p = e + r * np.minimum(dep, 1e6)[..., None]; mid = np.zeros((h, w), bool); mid[h // 5:h * 4 // 5, w // 5:w * 4 // 5] = True; hit = dep < 1e5; k = mid & hit
    if not k.any(): k = hit
    if not k.any(): raise ValueError('nothing in sight')
    # Upright: a pixel further down the frame is not much nearer. Flat ground runs away from the eye, a wall does not.
    step = np.abs(np.diff(dep, axis=0, prepend=dep[:1])); lie = dep * dep / max(e[2] - np.percentile(p[..., 2][k], 5), .5) * (2 * 18 / view['lens'] / w); up = k & (step < .35 * lie)
    if up.sum() > .02 * k.sum(): t = float(np.percentile(dep[up], 35)); k = up & (np.abs(np.log(dep / t)) < .45)
    # Not the mean of all that stands there, which may lie in the gap between two things, but the place with most of it close about.
    q = p[k]; q = q[np.linspace(0, len(q) - 1, min(len(q), 700)).astype(int)]; tall = max(float(np.percentile(q[:, 2], 97) - np.percentile(q[:, 2], 3)), .3); D = np.linalg.norm(q[:, None] - q[None], axis=-1); c = q[(D < 1.5 * tall).sum(1).argmax()]; own = np.linalg.norm(q - c, axis=1) < 4 * tall; c = c * .5 + q[own].mean(0) * .5; size = float(np.clip(np.percentile(np.linalg.norm(q - c, axis=1), 80), .5 * tall, 2.5 * tall))      # a long low thing (a viaduct, a wall) is shown by a stretch of it, from close by
    return C.Thing(tuple(c.tolist()), max(size, .5), eye=tuple(view['eye']), look=tuple(view['look']), lens=view['lens'])
def sheet(tracer, ranked, path, n=12):
    pick = ranked[:n // 2] + ranked[len(ranked) // 2:len(ranked) // 2 + n // 4] + ranked[-(n // 4):]; S = Image.new('RGB', (4 * 324, 3 * 204))
    for i, (r, (l, _)) in enumerate(zip(pick, tracer.draw(pick, 320, 200, 6))): S.paste(Image.fromarray(F.develop(l, F.Film(**{**r.get('film', {}), 'grain': 0.}), spots=False)), (i % 4 * 324, i // 4 * 204))
    S.save(path)
def picture(tracer, thing, out, place=None, size=(1600, 1000), spp=24, n=1, seed=1, zone=0., sun=None, sky=None, say=print, more=None, contact=False):
    place = place or C.Place(); t = time.time()
    if sky: place.weathers = (sky,)
    best, ranked = C.choose(tracer, thing, place, n=n, seed=seed, say=say, suns=[sun] if sun else None); t1 = time.time() - t; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if contact: sheet(tracer, ranked, out + '-sheet.png')
    for i, r in enumerate(best):
        o = out if n == 1 else f'{out}-{i + 1}'; v = {k: x for k, x in r.items() if k in ('eye', 'look', 'lens', 'sun', 'sky', 'moment', 'up')}; (l, s), = tracer.draw([v], *size, spp, more=more)
        k, z = C.key(l, s, C.mask(thing, v, s[..., 3]), v, kind=tracer.kind); f = {**F.FILMS[tracer.kind], 'gain': F.GREY / k * 2 ** (z + zone), 'lens': r['lens']}; p = F.develop(l, F.Film(**f), spots=tracer.kind == 'ground'); Image.fromarray(p).save(o + '.png'); q = F.spread(p); r['film'] = f; r.update(black=q['black'], white=q['white'], stops=q['stops']); json.dump(C.plain(r), open(o + '.json', 'w'), indent=1)
        if say: say(f"{os.path.basename(o)}: sun {r['sun'][0]:.0f} deg round, {r['sun'][1]:.1f} up; {r['sky']}; {r['lens']:.0f} mm; score {r['total']:.2f}; near black {q['black']:.1%}, near white {q['white']:.1%}; chosen in {t1:.0f} s, all {time.time() - t:.0f} s")
    return best
def read(path): return {l.split()[0]: [float(x) for x in l.split()[1:]] for l in open(path) if len(l.split()) > 1}
def main(a):
    k = dict(x.split('=', 1) for x in a[2:]); nums = lambda n: tuple(float(x) for x in k[n].split(',')); base = read(k['view']) if 'view' in k else {}; v = {}
    if base: v = dict(eye=tuple(base['eye']), look=tuple(base['look']), lens=18 / math.tan(math.radians(base.get('fov', [60.])[0]) / 2))
    for q in ('eye', 'look'): v.update({q: nums(q)} if q in k else {})
    if 'lens' in k: v['lens'] = float(k['lens'])
    base = {q: x[0] if len(x) == 1 else x for q, x in base.items()}; tr = T.Living(a[0], base)
    if 'thing' in k: q = nums('thing'); th = C.Thing(q[:3], q[3] if len(q) == 4 else math.hypot(*q[3:]), box=q[3:] if len(q) == 6 else None, **({q: v[q] for q in v} if v.get('eye') and k.get('free', '0') == '0' else {}))
    else:
        th = looked_at(tr, v)
        if k.get('free', '0') != '0': th.eye = th.look = th.lens = None      # what the camera looked at, but not from there
    th.lamps = k.get('lamps', '0') != '0'; tr.foot = th.at[2] - (th.box[2] if th.box else th.size); p = C.Place(lat=float(k.get('lat', 45)), decl=float(k.get('decl', 10))); 
    if 'skies' in k: p.weathers = tuple(k['skies'].split(','))
    picture(tr, th, a[1], p, tuple(int(x) for x in k.get('size', '1600x1000').split('x')), int(k.get('spp', 24)), int(k.get('n', 1)), zone=float(k.get('zone', 0)), sun=nums('sun') if 'sun' in k else None, sky=k.get('sky'), contact=k.get('sheet', '0') != '0')
if __name__ == '__main__': main(sys.argv[1:])
