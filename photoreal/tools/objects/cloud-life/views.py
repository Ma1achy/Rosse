"""The pictures, as data: sky, sun, camera, herds, light. python3 views.py OUTDIR W spp more name ..."""
import sys, json, time, os
import numpy as np
import sky as K, draw as D
wind = lambda speed=20, to=60, z0=0, shear=1.5, wave=(12, 0, 8): dict(speed=speed, to=to, z0=z0, shear=shear, wave=list(wave))
H = lambda kind, n, at, way='drift', spread=(10, 6, 2), w=None, seed=1, **k: dict(kind=kind, n=n, seed=seed, at=list(at), way=way, spread=list(spread), wind=w or wind(), **k)
ORBIT = ((384, 1.2, 72, 160, 40), (512, 6., 44, 192, 32), (512, 40., 36, 192, 28))
SKY = dict(
    tarn=dict(sky='tarn', sun=(9, 70), causes=[('cover', .22, .62, .95), ('patch', 70, .7, (0, 1)), ('patch', 40, .25, (2,)), ('clear', 0, 0, 75, (0, 1)), ('canyon', 0, 60, 10, 26, 14, (2,)), ('storm', -70, 95, 30, 1.), ('storm', 60, 150, 34, 1.), ('wind', .25, .08)], cam=(0, -20, 0, 0, -4)),
    ambergate=dict(sky='ambergate', sun=(9, 80), causes=[('cover', .05, .95, 0), ('patch', 42, .5, (0, 1)), ('canyon', 0, 40, 8, 17, 9, (0, 1)), ('storm', -42, 70, 22, 1.), ('storm', 46, 100, 22, 1.), ('wind', .3, 0)], cam=(0, -10, 0, 0, -4)),
    rubicel=dict(sky='rubicel', sun=(8, 60), causes=[('cover', .05, .80, 0), ('patch', 46, .55, (0, 1)), ('canyon', 0, 30, 6, 24, 10, (0, 1)), ('storm', -45, 90, 28, 1.), ('storm', 60, 120, 28, 1.), ('wind', .3, .1)], cam=(0, -60, 0, 0, -4)),
    fairlead=dict(sky='fairlead', contrast=2., sun=(32, 78), causes=[('cover', .05, .66, 0), ('patch', 46, .65, (0, 1)), ('canyon', 0, 30, 6, 24, 10, (0, 1)), ('storm', -45, 80, 28, 1.), ('storm', 55, 110, 28, 1.), ('wind', .2, .05)], cam=(0, -20, 0, 0, -4)),
    ember=dict(sky='ember', sun=(-30, 60), causes=[('cover', .1, .75, 0), ('patch', 45, .5, (0, 1)), ('canyon', 0, 30, 4, 22, 9, (0, 1)), ('storm', 22, 60, 24, 1.), ('storm', -45, 70, 24, 1.), ('wind', .3, .05)], cam=(0, -24, 0, 0, -4), flashes=[(9, 16, 2.2, 3, 3e9), (-14, 24, 3, 5, 3e9)], amp=(.004, .002), level=.10, pct=60))
def by(cam, d, az, up=0.):
    """A place d km from the camera, az degrees right of its axis, up km over it."""
    a = np.radians(cam[3] + az); return [cam[0] + d * float(np.sin(a)), cam[1] + d * float(np.cos(a)), cam[2] + up]
def scene(sky, cam, herds, **k): c = dict(SKY[sky], cam=cam, t=0., herds=herds(cam)); c.update(k); return c
SCENES = dict(
    tarn_gorge=scene('tarn', (0, -20, -7, -6, -5, 58), lambda c: [H('hollowhill', 2, by(c, 5.2, 13, -1.0), spread=(3, 1.5, .8), seed=11, size=1.1), H('hollowhill', 17, by(c, 34, 1, -7), spread=(16, 34, 9), seed=4, size=1.35), H('strainling', 16, by(c, 1.9, -16, -.25), 'swim', seed=3, speed=.02, gap=.17, turn=1.2, yaw=40)]),
    tarn_dusk=scene('tarn', (0, -20, -9, 48, -1, 58), lambda c: [H('hollowhill', 14, by(c, 26, 2, .5), spread=(26, 30, 7), seed=8, size=1.4), H('strainling', 22, by(c, 3.2, -10, .1), 'swim', seed=5, speed=.02, gap=.2, turn=1.4, yaw=100)]),
    amber_gorge=scene('ambergate', (0, -10, 5, -4, -5, 58), lambda c: [H('mistcomb', 3, by(c, .26, 12, -.01), spread=(.10, .10, .04), seed=3), H('mistcomb', 90, by(c, 2.6, 2, -.25), spread=(4.2, 1.6, .7), seed=2, size=1.1), H('tippler', 9, by(c, .06, -9, -.004), spread=(.05, .04, .02), seed=5)]),
    ruby_dark=scene('rubicel', (0, -60, 75, 40, -3, 60), lambda c: [H('sablecap', 24, by(c, 34, -6, -4), spread=(34, 40, 11), seed=6, size=1.6), H('loomer', 4, by(c, 3.6, 12, -.35), 'swim', seed=3, speed=.02, gap=.9, turn=4, yaw=-20)]),
    ruby_deck=scene('rubicel', (0, -60, 108, 26, -9, 60), lambda c: [H('sablecap', 46, by(c, 48, 0, -17), spread=(60, 64, 8), seed=7, size=1.7), H('sablecap', 1, by(c, 7.5, -15, -.4), spread=(0, 0, 0), seed=2, size=1.5)]),
    fair_tower=scene('fairlead', (0, -20, 9, -10, 3, 58), lambda c: [H('stayer', 2, by(c, .021, 3, .001), 'soar', spread=(1, 1, .010), seed=12, speed=.009, turn=.011, g=4.4), H('stayer', 60, by(c, .19, 0, .016), 'soar', spread=(1, 1, .09), seed=8, speed=.009, turn=.06, g=4.4), H('glassberry', 420, by(c, .13, 0, -.012), spread=(.13, .15, .07), seed=9, thread=.8, w=wind(to=50))]),
    fair_thread=scene('fairlead', (0, -20, 13, -34, -10, 60), lambda c: [H('glassberry', 6000, by(c, .62, 0, -.10), spread=(1.6, .5, .20), seed=4, thread=1., w=wind(to=30)), H('stayer', 150, by(c, .5, 0, -.05), 'soar', spread=(1, 1, .2), seed=8, speed=.009, turn=.16, g=4.4)], causes=SKY['fairlead']['causes'] + [('bloom', 1.6, -8, 40, 20, 5, 90)]),
    amber_harp=scene('ambergate', (0, -10, 6, 34, 4, 50), lambda c: [H('mistcomb', 1, by(c, .075, 4, .012), spread=(0, 0, 0), seed=3), H('mistcomb', 40, by(c, 1.5, 0, .1), spread=(2.4, 1.3, .6), seed=2, thread=.6), H('tippler', 7, by(c, .036, 2, -.006), spread=(.03, .03, .016), seed=5)]),
    tarn_night=scene('tarn', (0, -20, -8, -6, 0, 58), lambda c: [H('hollowhill', 12, by(c, 24, 0, -1), spread=(18, 26, 8), seed=4, size=1.35, glow=.012), H('strainling', 14, by(c, 1.5, -13, .1), 'swim', seed=3, speed=.02, gap=.12, turn=1.2, yaw=60, glow=.012)], sun=(-25, 100), flashes=[(-8, 34, -22, 3, 3e9), (22, 48, -14, 5, 3e9)], amp=(.004, .0025), level=.10, pct=60),
    tarn_stoop=scene('tarn', (0, -20, -10, 44, 2, 56), lambda c: [H('strainling', 9, by(c, .55, -8, -.03), 'swim', seed=5, speed=.02, gap=.12, turn=.8, yaw=75), H('nightjib', 2, by(c, .30, 10, .12), 'stoop', spread=(.18, .2, .10), seed=4, when=-6., to=by(c, .5, -4, -.02)), H('hollowhill', 8, by(c, 22, 6, 1), spread=(26, 22, 7), seed=8, size=1.4)]),
    tarn_crown=scene('tarn', (0, -20, -8, 52, -5, 62), lambda c: [H('hollowhill', 7, by(c, 14, 0, -1), spread=(16, 14, 5), seed=9, size=1.3)], more=lambda c: [dict(kind='hollowhill', seed=0, x=by(c, .50, 0)[0], y=by(c, .50, 0)[1], z=c[2] - .012, size=1.2, t=9., guests=[dict(kind='reeffan', skin='hide', n=1500, lo=.0, hi=.30, size=.55, seed=4)])]),
    ember_nets=scene('ember', (0, -24, 9.5, 4, -6, 58), lambda c: [H('glimnet', 1, by(c, 4.2, -14, 1.1), spread=(0, 0, 0), seed=5, size=1.15, glow=.012), H('glimnet', 13, by(c, 17, 4, -.6), spread=(18, 14, 5), seed=6, size=1.2, glow=.012)]),
    ruby_loomer=scene('rubicel', (0, -60, 74, 62, 2, 56), lambda c: [H('loomer', 3, by(c, .95, -6, .10), 'swim', seed=6, speed=.02, gap=.62, turn=2.5, yaw=30), H('sablecap', 14, by(c, 22, 6, -2), spread=(26, 24, 9), seed=6, size=1.6)]),
    ruby_orbit=dict(sky='rubicel', sun=(9, 82), causes=[('cover', .10, .72, 0), ('belts', 620, .34, .1, (0, 1)), ('patch', 46, .4, (0, 1)), ('storms', .25), ('bloom', 2.0, 60, 640, 80, 90, 900), ('bloom', 1.2, -300, 1150, 97, 60, 700), ('wind', .3, .1)], cam=(0, -900, 5200, 0, -52, 62), blocks=ORBIT, t=0., herds=[], contrast=1.5),
    fair_200=dict(sky='fairlead', sun=(14, 80), causes=[('cover', .04, .66, 0), ('patch', 60, .5, (0, 1)), ('belts', 260, .2, .3, (1,)), ('storms', .45), ('bloom', 1.8, 20, 90, 62, 16, 260), ('bloom', 1.3, -60, 190, 50, 9, 200), ('wind', .2, .05)], cam=(0, -70, 190, 4, -42, 62), blocks=ORBIT, t=0., herds=[], contrast=1.7),
)
SCENES.update({'sky_' + k: v for k, v in SKY.items()})
def run(name, W, spp, more, out, t=None, h=None, sky=None, blocks=None, q=1.):
    c = SCENES[name]; h = h or W * 9 // 16; s = sky or K.Sky(c['sky'], c['causes'], c['sun'], blocks=blocks or c.get('blocks', K.SMALL), pseed=c.get('pseed', 1), seed=c.get('seed', 11), verbose=False)
    if sky is None: [s.flash(*f[:3], joules=f[4], seed=f[3]) for f in c.get('flashes', [])]
    A = K.node('herd.ts', json.dumps(dict(t=t if t is not None else c['t'], herds=c['herds']))) + (c['more'](c['cam']) if 'more' in c else [])
    for g in c.get('dress', []): [a.__setitem__('guests', g['guests']) for a in A if a['kind'] == g['kind'] and a.get('id', 0) in g['ids']]
    herd = D.Herd(s, A) if A else None; X = s.light(s.look(W, h, c['cam'], herd, spp=spp, more=more, q=q, flash=c.get('amp', ()))); return s, X
def develop(name, X, e=None): c = SCENES[name]; return K.develop(X, level=c.get('level', .22), pct=c.get('pct', 50), contrast=c.get('contrast', 1.7), sat=c.get('sat', 1.12), e=e)
if __name__ == '__main__':
    out, W, spp, more = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[5:]: t = time.time(); s, X = run(n, W, spp, more, out); np.save(f'{out}/{n}.npy', X.astype(np.float16) if X.max() < 6e4 else X.astype(np.float32)); K.save(f'{out}/{n}.png', develop(n, X)); print(n, f'{time.time() - t:.0f} s', flush=True)
