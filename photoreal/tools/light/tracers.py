"""How each of our tracers is asked for a picture. A new tracer needs one class: `kind`, and draw(views, w, h, spp, more) -> [(light, seen)].
A view: eye, look, lens (focal length, mm on 36), sun (direction, height; degrees), sky (a name of WEATHER), and any key of the tracer itself."""
import os, math, subprocess, tempfile, numpy as np
import film as F
HERE = os.path.dirname(os.path.abspath(__file__)); OBJ = HERE + '/../objects'
# haze: depth of haze; fog: per metre, top, thinning; clouds: cover base thick extinction size seed shift shift flat rain (heights over the thing's foot)
WEATHER = dict(clear=dict(haze=.10), high=dict(haze=.12, clouds=[.45, 3200, 420, .006, 1500, 21, 0, 0, .7, 0]), haze=dict(haze=.42), mist=dict(haze=.2, fog=[.010, .5, 2.5], patch=[.8, 26], mistg=.8), broken=dict(haze=.1, clouds=[.55, 1200, 800, .05, 1700, 5, 0, 0, .25, 0]), storm=dict(haze=.13, clouds=[.84, 1100, 1500, .05, 2600, 14, 0, 0, .55, .0008]), after=dict(haze=.09, wet=.9, puddle=.35, clouds=[.62, 1100, 900, .05, 1900, 4, 0, 0, .3, 0]))
class Living:
    """../objects/living-ground/draw: everything on ground, with composed light (`shaded 1`). base: the maker's own view keys; what is light in them is replaced, what is state (snow, autumn, wet, waves, level) stays."""
    kind = 'ground'; LIGHT = ('sun', 'haze', 'cloud', 'cloudseed', 'clouds', 'fog', 'mist', 'scatter', 'patch', 'overcast', 'moment', 'stops', 'auto', 'lift', 'sun2', 'star2', 'size', 'spp', 'aov', 'fov', 'eye', 'look', 'lens', 'focus', 'clamp', 'night', 'engine', 'airlit')
    def __init__(self, scene, base=None, foot=0., prog=None): self.scene = scene; self.base = {k: v for k, v in (base or {}).items() if k not in self.LIGHT}; self.foot = foot; self.prog = prog or os.environ.get('LIVING_DRAW') or OBJ + '/living-ground/draw/target/release/living-draw'; self.dir = tempfile.mkdtemp(prefix='light-')
    def keys(self, v, w, h, spp, more):
        q = {**self.base, 'shaded': 1, 'cloud': 0, 'clamp': 12, 'bounces': 6, **{k: list(x) if isinstance(x, (list, tuple)) else x for k, x in WEATHER[v['sky']].items()}}
        if v.get('fog') == 0: q.pop('fog', None)
        if 'clouds' in q: q['clouds'][1] += self.foot
        if 'fog' in q: q['fog'][1] += self.foot
        if v['sun'][1] < 0: q['night'] = .25
        if 'moment' in v and 'clouds' in q: q['moment'] = v['moment']
        q.update(size=[w, h], spp=spp, eye=v['eye'], look=v['look'], fov=2 * math.degrees(math.atan(18 / v['lens'])), sun=v['sun'], aov=1); q.update({k: x for k, x in v.items() if k.startswith('x_')}); return {**q, **more}
    def draw(self, views, w, h, spp, more=None, keep=None):
        a = []
        for i, v in enumerate(views):
            f = keep if keep and len(views) == 1 else f'{self.dir}/{i}'; open(f + '.view', 'w').write('\n'.join(k + ' ' + (' '.join(map(str, x)) if isinstance(x, (list, tuple, np.ndarray)) else str(x)) for k, x in self.keys(v, w, h, spp, more or {}).items())); a.append(f)
        r = subprocess.run([self.prog, self.scene, *[x for f in a for x in (f + '.view', f + '.raw')]], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-800:])
        self.said = r.stdout; o = []
        for f in a:
            l, _ = F.load(f + '.raw'); b = open(f + '.raw.aov', 'rb').read(); s = np.frombuffer(b[8:], '<f4').reshape(h, w, 4).astype(float); o.append((l, s))
            if not keep: [os.remove(f + e) for e in ('.view', '.raw', '.raw.aov')]
        return o
class Builders:
    """../objects/space-builders: things under a hard sun. base: the scene's own keys. Two ways to light: where the scene takes a sun (sunaz, sunup) the sun is free and the camera is the scene's own; where its sun is fixed (sun=its direction, degrees) the place to stand is free, given to the scene as ex ey ez and lx ly lz.
    seen: whether the sun reaches a face is judged from the light itself, more than .45 of what a bare sun would give."""
    kind = 'space'
    def __init__(self, scene, base, prog=None, sun=None): self.scene, self.base, self.sun = scene, base, sun; self.prog = prog or os.environ.get('BUILDERS') or OBJ + '/space-builders/target/release/builders'; self.dir = tempfile.mkdtemp(prefix='light-')
    def draw(self, views, w, h, spp, more=None, keep=None):
        o = []; run = lambda k, f: subprocess.run([self.prog, self.scene, f + '.f32', *[f'{a}={b}' for a, b in {**self.base, 'w': w, 'h': h, 'spp': spp, 'depth': 1, **k, **(more or {})}.items()]], capture_output=True, text=True, cwd=os.path.dirname(self.prog) + '/../..'); names = [keep if keep and len(views) == 1 else f'{self.dir}/{i}' for i in range(len(views))]
        if self.sun is not None:      # one growing of the scene for all eyes (switch/space-builders-views.patch)
            open(self.dir + '/list', 'w').write('\n'.join(' '.join([f + '.f32', *map(str, (*v['eye'], *v['look']))]) for f, v in zip(names, views))); r = run(dict(views=self.dir + '/list'), self.dir + '/none')
            if r.returncode: raise RuntimeError(r.stderr[-800:])
        for f, v in zip(names, views):
            if self.sun is None:
                r = run(dict(sunaz=v['sun'][0], sunup=v['sun'][1]), f)
                if r.returncode: raise RuntimeError(r.stderr[-800:])
            l, _ = F.load(f + '.f32'); q = np.fromfile(f + '.f32.aov', '<f4').reshape(h, w, 7).astype(float); a, e = (math.radians(x) for x in v['sun']); s = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); c = q[..., 3:6] @ s; alb = q[..., :3] @ F.LUM; dep = np.where(q[..., 6] > 0, q[..., 6], 1e9); full = 133 / np.pi * np.maximum(alb, .02) * np.maximum(c, .02); o.append((l, np.stack([(l @ F.LUM > .45 * full) & (c > .05), c > .05, alb, dep], -1).astype(float)))
            if not keep: os.remove(f + '.f32'); os.remove(f + '.f32.aov')
        return o
