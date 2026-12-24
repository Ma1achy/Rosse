"""The chooser: given a place on a world it tries views, lenses, hours and weathers on tiny drafts, scores them, and proposes the best few as data a saved scene can hold.
python3 choose.py OUTDIR place [how many]      (place: a name in shots.ts or living-places)
Scores, each 0..1, from the traced light and depth of a draft 192 x 120:
  shape    how much the light itself (colour of things divided out) changes over middling distances on the land: side and back light, cast shadows
  subject  how much of all contrast sits in one place, and that this place is neither the middle nor the rim
  depth    near, middle and far ground all there, and each of its own brightness, the far one the palest
  sunlit   the sun reaches 6 to 60 % of the near and middle land: neither all nor nothing
  spread   near black 4 to 30 %, a touch of white, 5 to 8 stops between
Weights and targets are OURS: from the brief's rules and the sources in cinematic-light.md, not fitted to people's votes."""
import sys, os, json, math, subprocess, numpy as np
from scipy.ndimage import uniform_filter, gaussian_filter
import develop as D
HERE = os.path.dirname(os.path.abspath(__file__)); DRAW = HERE + '/../living-ground/draw/target/release/living-draw'; W, H = 192, 120
WEATHER = dict(clear=dict(haze=.12), haze=dict(haze=.45), mist=dict(haze=.2, fog=[.010, .5, 2.5], patch=[.8, 26]), broken=dict(haze=.1, clouds=[.5, 1100, 800, .05, 1600, 5, 0, 0, .3, 0]), storm=dict(haze=.15, clouds=[.86, 900, 1500, .05, 2600, 8, 0, 0, .6, .0009]))
def bell(x, a, b, w): return math.exp(-(max(a - x, 0, x - b) / w) ** 2)
def score(raw, film=None):
    a, m = D.load(raw); b = open(raw + '.aov', 'rb').read(); h, w = a.shape[:2]; q = np.frombuffer(b[8:], '<f4').reshape(h, w, 4); dep = q[..., 3]; land = dep < 2e4; alb = np.maximum(q[..., 2], .02); L = np.maximum(a @ D.LUM, 1e-7)
    if land.mean() < .12: return dict(total=0., shape=0, subject=0, depth=0, sunlit=0, spread=0)
    pic = D.develop(a, film or D.Film(glare=.012, grain=0)); s = D.spread(pic); g = np.log2(np.maximum(L / alb, 1e-7)); k = land.astype(float); f = lambda x, r: uniform_filter(x * k, r) / np.maximum(uniform_filter(k, r), 1e-3); c = f(g, 3); v = np.sqrt(np.maximum(f(c * c, 25) - f(c, 25) ** 2, 0)); near = land & (dep < 400); shape = 1 - math.exp(-float(v[near].mean() if near.any() else 0) / .9)
    y = (pic / 255.) @ D.LUM; e = np.abs(gaussian_filter(y, 1.2) - gaussian_filter(y, 12)); win = uniform_filter(e, (H // 4, W // 5)); j, i = np.unravel_index(win.argmax(), win.shape); share = win.max() * (H // 4) * (W // 5) / max(e.sum(), 1e-6); ux, uy = i / w, j / h; third = max(math.exp(-((ux - a) / .14) ** 2) for a in (.34, .66)); inside = math.exp(-(max(.10 - uy, 0, uy - .85) / .08) ** 2); subject = min(1, share / .30) * (.45 + .55 * third) * inside * min(1, float(win.max()) / .06)
    planes = [dep < 9, (dep >= 9) & (dep < 160), dep >= 160]; sh = [p.mean() for p in planes]; mean = [float(y[p].mean()) if p.any() else 0 for p in planes]; room = np.prod([min(1, x / .10) for x in sh]) ** (1 / 3); apart = min(1, abs(mean[1] - mean[0]) / .12) * .5 + min(1, abs(mean[2] - mean[1]) / .18) * .5; depth = room * (.35 + .5 * apart + .15 * (mean[2] >= max(mean[:2])))
    spread = bell(s['black'], .04, .30, .15) * bell(s['white'], .0008, .035, .05) * bell(s['stops'], 5, 8.5, 2); reach = land & (dep < 1500); lit = float((q[..., 0] * reach).sum() / max(reach.sum(), 1)); r = dict(shape=shape, subject=subject, depth=depth, sunlit=bell(lit, .06, .60, .12), spread=spread); r = {k: float(v) for k, v in r.items()}; r['total'] = float(np.prod([max(x, .02) for x in r.values()]) ** .2); r['at'] = (float(ux), float(uy)); r['black'] = s['black']; r['white'] = s['white']; return r
def draft(out, place, base, picks, tag):
    """picks: list of dicts az, up, lens, sun, sky -> scored list. The scene is read once."""
    args = []; e = base['eye']
    for n, p in enumerate(picks):
        a, u = math.radians(p['az']), math.radians(p['up']); v = {**{k: x for k, x in base.items() if k not in ('high', 'fog', 'clouds', 'haze', 'patch', 'mist', 'overcast', 'lens')}, 'size': [W, H], 'spp': 6, 'aov': 1, 'shaded': 1, 'cloud': 0, 'rad': 3, 'bounces': 4, 'eye': [e[0], e[1], e[2] - base.get('high', 1.5) + p['high']], 'fov': 2 * math.degrees(math.atan(18 / p['lens'])), 'sun': p['sun'], **WEATHER[p['sky']]}; E = v['eye']; v['look'] = [E[0] + math.cos(a) * math.cos(u), E[1] + math.sin(a) * math.cos(u), E[2] + math.sin(u)]
        f = f'{out}/{tag}{n}'; open(f + '.view', 'w').write('\n'.join(k + ' ' + (' '.join(map(str, x)) if isinstance(x, (list, tuple)) else str(x)) for k, x in v.items())); args += [f + '.view', f + '.raw']
    subprocess.run([DRAW, f'{out}/{place}.scene', *args], check=True, stdout=subprocess.DEVNULL); return [dict(p, file=f'{out}/{tag}{n}.raw', **score(f'{out}/{tag}{n}.raw')) for n, p in enumerate(picks)]
def apart(ranked, n):
    """The best few that are really different: another direction, another hour or another weather."""
    o = []
    for r in ranked:
        if all(abs((r['az'] - q['az'] + 180) % 360 - 180) > 25 or r['sky'] != q['sky'] and abs((r['sun'][0] - q['sun'][0] + 180) % 360 - 180) > 40 for q in o): o.append(r)
        if len(o) == n: break
    return o
def choose(out, place, n=3, seed=1):
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(f'{out}/{place}.scene'): subprocess.run(['node', '--max-old-space-size=8000', HERE + '/choose.ts', out, place], check=True)
    base = json.load(open(f'{out}/{place}.eye')); g = np.random.default_rng(seed); one = [dict(az=a, up=u, lens=l, high=h, sun=[(a + t) % 360, el], sky='clear') for a in range(0, 360, 45) for u, l, h in ((-3, 24, .8), (1, 50, 1.6)) for t, el in ((-12, 5), (55, 9), (-100, 14))]
    a = sorted(draft(out, place, base, one, 'a'), key=lambda r: -r['total']); two = []
    for r in a[:10]:                              # round two: other hours, weathers and small steps round the best
        for sky in ('haze', 'mist', 'broken', 'storm'): two.append({**{k: r[k] for k in ('az', 'up', 'lens', 'high', 'sun')}, 'sky': sky})
        for _ in range(3): two.append(dict(az=(r['az'] + g.normal(0, 14)) % 360, up=r['up'] + g.normal(0, 2.5), lens=float(np.clip(r['lens'] * math.exp(g.normal(0, .35)), 18, 135)), high=float(np.clip(r['high'] * math.exp(g.normal(0, .4)), .4, 3)), sun=[(r['sun'][0] + g.normal(0, 25)) % 360, float(np.clip(r['sun'][1] * math.exp(g.normal(0, .5)), 1.5, 35))], sky=str(g.choice(['clear', 'mist', 'broken', 'haze']))))
    b = draft(out, place, base, two, 'b'); ranked = sorted(a + b, key=lambda r: -r['total']); best = apart(ranked, n); json.dump(dict(place=place, tried=len(ranked), best=best, all=[{k: r[k] for k in ('total', 'shape', 'subject', 'depth', 'sunlit', 'spread', 'az', 'sun', 'sky')} for r in ranked]), open(f'{out}/{place}.json', 'w'), indent=1); return ranked, best
if __name__ == '__main__':
    from PIL import Image
    ranked, best = choose(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3); print(len(ranked), 'drafts; middle score %.2f, worst %.2f' % (np.median([r['total'] for r in ranked]), ranked[-1]['total']))
    for r in best: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k != 'file'})
    pick = ranked[:6] + ranked[len(ranked) // 2:len(ranked) // 2 + 3] + ranked[-3:]; S = Image.new('RGB', (3 * 388, 4 * 244))
    for i, r in enumerate(pick): S.paste(Image.fromarray(D.develop(D.load(r['file'])[0], D.Film(grain=0))).resize((384, 240), Image.LANCZOS), (i % 3 * 388, i // 3 * 244))
    S.save(f'{sys.argv[1]}/{sys.argv[2]}-sheet.png')
