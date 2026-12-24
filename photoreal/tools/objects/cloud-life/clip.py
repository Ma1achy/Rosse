"""Clips: the same scenes, let run. python3 clip.py NAME OUTDIR W [from to]; frames that exist are kept, so a stop loses nothing. Any frame can be drawn first: nothing is remembered from one to the next."""
import sys, os, json, time, subprocess
import numpy as np, sky as K, draw as D, views as V
FPS = 24
def moving(c, t):
    """Lead animals drift and breathe too: their own path is a straight way at `go` m/s along their heading."""
    A = c['more'](c['cam']) if 'more' in c else []
    for a in A:
        v = a.pop('go', 0.); y, p = np.radians([a['yaw'], a.get('pitch', 0.)]); d = v * t / 1e3; a['x'] += d * np.sin(y) * np.cos(p); a['y'] += d * np.cos(y) * np.cos(p); a['z'] += d * np.sin(p); a['t'] = a.get('t', 0.) + t
    return A
def bolt(seed, t, n):
    """Lightning in half-second windows, each with its own seed: strokes that die in a twentieth of a second."""
    o = np.zeros(n)
    for w in range(int(t * 2) - 1, int(t * 2) + 1):
        g = np.random.default_rng((seed, w + 1000))
        if g.random() < .42: k = g.integers(n); t0 = w / 2 + .5 * g.random(); s = .4 + 1.6 * g.random(); o[k] += sum(s * f * np.exp(-(t - t0 - d) / .07) for d, f in ((0, 1.), (.09, .7), (.17, .4)) if t >= t0 + d)
    return o
CLIPS = dict(
    swim=dict(scene='tarn_gorge', rate=5., secs=3., pan=(.5, 0., .35)),       # five times as fast as life: these are slow beings
    sail=dict(scene='fair_tower', rate=1., secs=3., pan=(0., 0., 1.2), ride=9., front=.55),
    nets=dict(scene='ember_nets', rate=6., secs=3., pan=(0., .02, .3), storm=True))
def main(name, out, W, a=0, b=None):
    q = CLIPS[name]; c = dict(V.SCENES[q['scene']]); H = W * 9 // 16; n = int(q['secs'] * FPS); os.makedirs(out, exist_ok=True); s = K.Sky(c['sky'], c['causes'], c['sun'], blocks=K.SMALL, verbose=False); fl = c.get('flashes', []); [s.flash(*f[:3], joules=f[4], seed=f[3]) for f in fl]; ex = f'{out}/exposure.npy'
    for i in range(a, b or n):
        f = f'{out}/{i:04d}.png'
        if os.path.exists(f): continue
        t0 = time.time(); u = i / FPS; t = u * q['rate']; cam = list(c['cam']); cam[3] += q['pan'][0] * u; cam[2] += q['pan'][1] * u; cam[4] += q['pan'][2] * u * .3
        lead = moving(c, t)
        if q.get('front'):                                 # what the lead flies past stands nearer the eye, or it would fly through it
            for a in lead[1:]:
                for k, j in (('x', 0), ('y', 1), ('z', 2)): a[k] = c['cam'][j] + q['front'] * (a[k] - c['cam'][j])
                a['size'] = a.get('size', 1.) * .7
        if q.get('ride'): y = np.radians(lead[0]['yaw']); go = q['ride'] * t / 1e3 * np.array([np.sin(y), np.cos(y)]); cam[0] += go[0]; cam[1] += go[1]; lead[0]['x'] += go[0]; lead[0]['y'] += go[1]                # the eye flies beside the lead animal; all else goes by
        A = K.node('herd.ts', json.dumps(dict(t=t, herds=c['herds']))) + lead; h = D.Herd(s, A, cam); amp = np.array(c.get('amp', ())); amp = tuple(amp * (.35 + 2.2 * bolt(5, u, len(amp)))) if q.get('storm') else tuple(amp)
        X = s.light(s.look(W, H, cam, h, spp=1, more=3, q=1.2, seed=i, flash=amp))
        if not os.path.exists(ex): from light import LUM; Y = np.maximum(X @ LUM, 0); np.save(ex, c.get('level', .22) / np.percentile(Y[Y > .02 * np.percentile(Y, 99)], c.get('pct', 50)))
        K.save(f, V.develop(q['scene'], X, float(np.load(ex)))); print(name, i, f'{time.time() - t0:.1f} s', flush=True)
    if all(os.path.exists(f'{out}/{i:04d}.png') for i in range(n)): subprocess.run(f'ffmpeg -y -loglevel error -framerate {FPS} -i {out}/%04d.png -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart {out}.mp4'.split(), check=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]), *map(int, sys.argv[4:6]))
