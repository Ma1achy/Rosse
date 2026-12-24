"""The pictures, as data: sky, sun, camera, herds, light. python3 views.py OUTDIR W spp more name ..."""
import sys, json, time, os
import numpy as np
import sky as K, draw as D
wind = lambda speed=20, to=60, z0=0, shear=1.5, wave=(12, 0, 8): dict(speed=speed, to=to, z0=z0, shear=shear, wave=list(wave))
H = lambda kind, n, at, way='drift', spread=(10, 6, 2), w=None, seed=1, **k: dict(kind=kind, n=n, seed=seed, at=list(at), way=way, spread=list(spread), wind=w or wind(), **k)
ORBIT = ((384, 1.2, 72, 160, 40), (512, 6., 44, 192, 32), (640, 30., 36, 192, 28), (512, 150., 32, 160, 24))
SKY = dict(
    tarn=dict(sky='tarn', sun=(9, 70), causes=[('cover', .22, .62, .95), ('patch', 70, .7, (0, 1)), ('patch', 40, .25, (2,)), ('clear', 0, 0, 75, (0, 1)), ('canyon', 0, 60, 10, 26, 14, (2,)), ('storm', -70, 95, 30, 1.), ('storm', 60, 150, 34, 1.), ('wind', .25, .08)], cam=(0, -20, 0, 0, -4)),
    ambergate=dict(sky='ambergate', sun=(9, 80), causes=[('cover', .05, .95, 0), ('patch', 42, .5, (0, 1)), ('canyon', 0, 40, 8, 17, 9, (0, 1)), ('storm', -42, 70, 22, 1.), ('storm', 46, 100, 22, 1.), ('wind', .3, 0)], cam=(0, -10, 0, 0, -4)),
    rubicel=dict(sky='rubicel', sun=(8, 60), causes=[('cover', .05, .80, 0), ('patch', 46, .55, (0, 1)), ('canyon', 0, 30, 6, 24, 10, (0, 1)), ('storm', -45, 90, 28, 1.), ('storm', 60, 120, 28, 1.), ('wind', .3, .1)], cam=(0, -60, 0, 0, -4)),
    fairlead=dict(sky='fairlead', contrast=2., sun=(32, 78), causes=[('cover', .05, .66, 0), ('patch', 46, .65, (0, 1)), ('canyon', 0, 30, 6, 24, 10, (0, 1)), ('storm', -45, 80, 28, 1.), ('storm', 55, 110, 28, 1.), ('wind', .2, .05)], cam=(0, -20, 0, 0, -4)),
    ember=dict(sky='ember', sun=(-30, 60), causes=[('cover', .1, .75, 0), ('patch', 45, .5, (0, 1)), ('canyon', 0, 30, 4, 22, 9, (0, 1)), ('storm', 22, 60, 24, 1.), ('storm', -45, 70, 24, 1.), ('wind', .3, .05)], cam=(0, -24, 0, 0, -4), flashes=[(9, 16, 2.2, 3, 3e9), (-14, 24, 3, 5, 3e9)], amp=(.004, .002), level=.10, pct=60))
def by(cam, d, az, up=0.):
    """A place d km from the camera, az degrees right of its axis, up km over it."""
    a = np.radians(cam[3] + az); return [cam[0] + d * float(np.sin(a)), cam[1] + d * float(np.cos(a)), cam[2] + up]
def one(kind, cam, d, az, up, yaw=0., **k): x, y, z = by(cam, d, az, up); return dict(kind=kind, x=x, y=y, z=z, yaw=cam[3] + yaw, **k)
def scene(sky, cam, herds, more=None, **k): c = dict(SKY[sky], cam=cam, t=0., herds=herds(cam)); c.update(k); c.update({'more': more} if more else {}); return c
REEF = lambda n, seed=4, hi=.30, size=.5: [dict(kind='reeffan', skin='hide', n=n, lo=.0, hi=hi, size=size, seed=seed)]
SCENES = dict(
    tarn_gorge=scene('tarn', (-9, -20, -6, -2, -5, 56), lambda c: [H('hollowhill', 20, by(c, 40, 3, -9), spread=(22, 44, 11), seed=14, size=1.5, clump=1.), H('strainling', 18, by(c, 2.2, -14, -.35), 'swim', seed=3, speed=.02, gap=.17, turn=1.2, yaw=40)],
        lambda c: [one('hollowhill', c, 5.0, 11, .75, 20, seed=0, size=1.05, t=9., wind=[70., 3.], guests=REEF(500))]),
    tarn_dusk=scene('tarn', (0, -20, -9, 48, -1, 58), lambda c: [H('hollowhill', 15, by(c, 27, 0, .3), spread=(30, 34, 8), seed=8, size=1.5, clump=.6), H('strainling', 22, by(c, 3.2, -10, .1), 'swim', seed=5, speed=.02, gap=.2, turn=1.4, yaw=100)]),
    tarn_stoop=scene('tarn', (0, -20, -10, 46, 3, 54), lambda c: [H('hollowhill', 8, by(c, 24, 8, 1), spread=(26, 22, 7), seed=8, size=1.4), H('strainling', 7, by(c, .62, -16, -.075), 'swim', seed=5, speed=.02, gap=.13, turn=.8, yaw=70)],
        lambda c: [one('nightjib', c, .40, -3, .035, 122, pitch=-20, roll=-46, seed=0, t=4., fold=.05, size=1.0), one('nightjib', c, 1.25, 14, .36, 100, pitch=-52, roll=8, seed=3, t=22., fold=.85, size=1.0)]),
    tarn_crown=scene('tarn', (0, -20, -7.6, 50, -11, 66), lambda c: [H('hollowhill', 9, by(c, 17, 2, -1), spread=(16, 22, 5), seed=9, size=1.3), H('strainling', 12, by(c, 1.2, 12, .10), 'swim', seed=4, speed=.02, gap=.10, turn=1., yaw=130)],
        lambda c: [one('hollowhill', c, 1.18, -9, -.20, 30, seed=0, size=1.2, t=9., wind=[70., 3.], guests=REEF(2600, 4, .36, .62))]),
    tarn_night=scene('tarn', (0, -20, -8, -6, 0, 58), lambda c: [H('hollowhill', 13, by(c, 27, 2, -1), spread=(18, 32, 8), seed=14, size=1.45, glow=.012, clump=.7), H('strainling', 14, by(c, 1.5, -13, .1), 'swim', seed=3, speed=.02, gap=.12, turn=1.2, yaw=60, glow=.012)],
        lambda c: [one('hollowhill', c, 5.2, -15, 1.05, 0, seed=2, size=1.1, t=30., wind=[70., 3.], glow=.02)], sun=(-25, 100), flashes=[(-8, 34, -22, 3, 3e9), (22, 48, -14, 5, 3e9)], amp=(.003, .0008), level=.07, pct=60),
    tarn_skin=scene('tarn', (0, -20, -8, 162, 0, 60), lambda c: [H('hollowhill', 7, by(c, 19, 2, -1), spread=(16, 22, 5), seed=9, size=1.3)],
        lambda c: [one('hollowhill', c, 2.2, 0, .24, 30, seed=0, size=1.2, t=9., wind=[70., 3.], guests=REEF(2600, 4, .36, .62) + REEF(500, 9, .7, .06))], close=(.006, 153, 1, 118, 4)),
    amber_gorge=scene('ambergate', (-3.1, -10, 5.6, 8, -6, 58), lambda c: [H('mistcomb', 110, by(c, 2.4, 2, -.45), spread=(5., 1.7, .8), seed=2, size=1.5, clump=1., thread=.5), H('tippler', 5, by(c, .10, 12, -.012), spread=(.05, .05, .03), seed=5, clump=.6)],
        lambda c: [one('mistcomb', c, .15, -11, .046, 0, seed=0, t=5., wind=[60., 4.], size=1.25)], contrast=2.2, level=.19),
    amber_harp=scene('ambergate', (-3.1, -10, 6.2, 48, 3, 50), lambda c: [H('mistcomb', 40, by(c, 1.5, 0, .1), spread=(2.4, 1.3, .6), seed=2, clump=1.)],
        lambda c: [one('mistcomb', c, .118, 7, .052, 0, seed=3, t=5., wind=[60., 3.], size=1.1), one('tippler', c, .030, -9, -.0005, 62, pitch=8, roll=-14, seed=0, t=.2, size=1.25), one('tippler', c, .058, -3, .009, 75, pitch=14, roll=10, seed=2, t=.9), one('tippler', c, .085, 1, -.012, 40, pitch=4, seed=4, t=1.4)]),
    ruby_dark=scene('rubicel', (0, -60, 75, 40, -3, 60), lambda c: [H('sablecap', 24, by(c, 36, -6, -4), spread=(34, 44, 12), seed=6, size=1.7, clump=.8), H('loomer', 4, by(c, 3.6, 14, -.35), 'swim', seed=3, speed=.02, gap=.9, turn=4, yaw=-20)]),
    ruby_deck=scene('rubicel', (0, -60, 108, 26, -9, 60), lambda c: [H('sablecap', 46, by(c, 52, 0, -17), spread=(60, 72, 8), seed=7, size=1.8, clump=1.)], lambda c: [one('sablecap', c, 7.0, -13, .5, 0, seed=2, size=1.15, t=40., wind=[60., 3.])]),
    ruby_loomer=scene('rubicel', (0, -60, 74, 70, 1, 56), lambda c: [H('sablecap', 14, by(c, 24, 6, -2), spread=(26, 30, 9), seed=6, size=1.6, clump=.6)],
        lambda c: [one('loomer', c, .95, -7, .02, 118, pitch=4, roll=-17, seed=0, t=6., size=1.1, wind=[60., 2.]), one('loomer', c, 2.6, 9, .28, 126, pitch=2, roll=-8, seed=2, t=19., wind=[60., 2.])]),
    fair_tower=scene('fairlead', (0, -20, 9, -34, -3, 54), lambda c: [H('stayer', 34, by(c, .21, 4, .020), 'soar', spread=(1, 1, .09), seed=8, speed=.009, turn=.06, g=4.4), H('glassberry', 260, by(c, .14, 0, -.030), spread=(.20, .16, .05), seed=9, thread=1., w=wind(to=50))],
        lambda c: [one('stayer', c, .0135, -5, -.0010, 140, pitch=5, roll=20, seed=0, t=.35, size=1., gust=.6), one('glassberry', c, .0095, 19, -.0005, 0, seed=2, t=2., wind=[60., 5.]), one('glassberry', c, .0135, 24, .002, 0, seed=4, t=7., wind=[60., 5.], size=.8)], level=.30),
    fair_thread=scene('fairlead', (0, -20, 13, -34, -10, 60), lambda c: [H('glassberry', 6000, by(c, .62, 0, -.10), spread=(1.6, .5, .20), seed=4, thread=1., w=wind(to=30)), H('stayer', 150, by(c, .5, 0, -.05), 'soar', spread=(1, 1, .2), seed=8, speed=.009, turn=.16, g=4.4)], causes=SKY['fairlead']['causes'] + [('bloom', 1.6, -8, 40, 20, 5, 90)]),
    ember_nets=scene('ember', (0, -24, 9.5, -8, -5, 58), lambda c: [H('glimnet', 14, by(c, 19, 3, -.8), spread=(18, 20, 6), seed=6, size=1.45, glow=.014, clump=.8)], lambda c: [one('glimnet', c, 4.6, -11, 1.35, 0, seed=0, t=20., wind=[70., 4.], size=1.0, glow=.014)], amp=(.0022, .0008), level=.06),
    ruby_orbit=dict(sky='rubicel', sun=(9, 82), causes=[('cover', .10, .66, 0), ('belts', 620, .5, .1, (0, 1)), ('patch', 46, .4, (0, 1)), ('storms', .25), ('bloom', 1.6, 60, 640, 80, 90, 900), ('bloom', 1.2, -300, 1150, 97, 60, 700), ('wind', .3, .1)], cam=(0, -500, 2300, 8, -50, 60), blocks=ORBIT, t=0., herds=[], contrast=1.6),
    fair_200=dict(sky='fairlead', sun=(14, 80), causes=[('cover', .04, .66, 0), ('patch', 60, .5, (0, 1)), ('belts', 260, .2, .3, (1,)), ('storms', .45), ('bloom', 1.8, 20, 90, 62, 16, 260), ('bloom', 1.3, -60, 190, 50, 9, 200), ('wind', .2, .05)], cam=(0, -70, 190, 4, -42, 62), blocks=ORBIT, t=0., herds=[], contrast=1.7),
)
SCENES.update({'sky_' + k: v for k, v in SKY.items()})
def stand(s, herd, cam, close):
    """Walk along a bearing until `close[0]` km before the first skin, then look `close[3]`, `close[4]`."""
    d, ya, pi, yaw, pitch = close; y, p = np.radians([ya, pi]); f = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)]); r = K._L().herd_reach(s.h, herd.h, K.SC._p(np.array([*cam[:3], *f], float))) / 1e3; assert r > 0, 'no skin that way'; q = np.array(cam[:3]) + f * (r - d); return (*q, yaw, pitch, cam[5])
def run(name, W, spp, more, out, t=None, h=None, sky=None, blocks=None, q=1.):
    c = SCENES[name]; h = h or W * 9 // 16; s = sky or K.Sky(c['sky'], c['causes'], c['sun'], blocks=blocks or c.get('blocks', K.grid(1.) if W >= 1200 else K.SMALL), pseed=c.get('pseed', 1), seed=c.get('seed', 11), verbose=False)
    if sky is None: [s.flash(*f[:3], joules=f[4], seed=f[3]) for f in c.get('flashes', [])]
    A = K.node('herd.ts', json.dumps(dict(t=t if t is not None else c['t'], herds=c['herds']))) + (c['more'](c['cam']) if 'more' in c else [])
    for g in c.get('dress', []): [a.__setitem__('guests', g['guests']) for a in A if a['kind'] == g['kind'] and a.get('id', 0) in g['ids']]
    herd = D.Herd(s, A, c['cam']) if A else None; cam = stand(s, herd, c['cam'], c['close']) if 'close' in c else c['cam']; X = s.light(s.look(W, h, cam, herd, spp=spp, more=more, q=q, flash=c.get('amp', ()))); return s, X
def develop(name, X, e=None): c = SCENES[name]; return K.develop(X, level=c.get('level', .22), pct=c.get('pct', 50), contrast=c.get('contrast', 1.7), sat=c.get('sat', 1.12), e=e)
if __name__ == '__main__':
    out, W, spp, more = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[5:]: t = time.time(); s, X = run(n, W, spp, more, out); np.save(f'{out}/{n}.npy', X.astype(np.float16) if X.max() < 6e4 else X.astype(np.float32)); K.save(f'{out}/{n}.png', develop(n, X)); print(n, f'{time.time() - t:.0f} s', flush=True)
