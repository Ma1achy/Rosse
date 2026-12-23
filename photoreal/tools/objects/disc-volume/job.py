"""Pictures from a job file, in strips, so that a stopped run goes on where it was. python job.py OUT jobs/NAME.json [seconds]
Exit 7: time is up, run the same line again. Keys of a picture: name, view (a name in shots.VIEWS, or dist, inc, az, fov, look), w, h, ss (rays a pixel side), strips,
disc (changes to HERO; with own=1 the whole record), feed (kind star or debris, args), scene (nr, npn, nq, t, band), shoot (step, dtau, stop, skin, leap, mode), dev (develop.py)."""
import json, os, sys, time
import numpy as np
import link, shots as S, march as X, model as M, sky as K, develop as V, feed as FD


def scene(p):
    d = M.Disc(**{**({} if p.get('own') else S.HERO), **p.get('disc', {})}); k = dict(p.get('scene', {})); f = p.get('feed')
    if f: k['feed'] = (FD.companion if f['kind'] == 'star' else FD.debris)(d, **f['args'])
    return X.Scene(d, **k)


def main(out, job, limit=1e9):
    t0 = time.time(); old = (None, None); stars = None; os.makedirs(f'{out}/st', exist_ok=True)
    for p in json.load(open(job)):
        n, w, ss, N = p['name'], p.get('w', 1600), p.get('ss', 2), p.get('strips', 12); h = p.get('h', w * 9 // 16)
        if os.path.exists(f'{out}/{n}.npz'): continue
        v = dict(S.VIEWS[p['view']] if isinstance(p['view'], str) else p['view']); eye = X.orbit_eye(v.pop('dist'), v.pop('inc'), v.pop('az', 90.)); at = np.array(v.pop('look', (0, 0, 0)), float); key = json.dumps([p.get(k) for k in ('own', 'disc', 'scene', 'feed')], sort_keys=True); F = [f'{out}/st/{n}-{k}.npz' for k in range(N)]
        for k, f in enumerate(F):
            if os.path.exists(f): continue
            if time.time() - t0 > float(limit): sys.exit(7)
            if old[0] != key: old = key, scene(p)
            cam, (im, tr, D, rec, cn) = old[1].shoot(eye + at, look=-eye, w=w, h=h, ss=ss, rows=(h * k // N, h * (k + 1) // N), **v, **p.get('shoot', {})); np.savez(f, im=im, tr=tr, D=D.astype(np.float32), rec=rec, cn=cn, p=cam[2])
        z = [np.load(f) for f in F]; im, tr, D, rec, cn = (np.concatenate([a[q] for a in z]) for q in ('im', 'tr', 'D', 'rec', 'cn')); stars = stars or K.Stars()
        np.savez(f'{out}/{n}.npz', im=im, sky=K.sky(D.astype(float), tr, float(z[0]['p']), stars), tr=tr.astype(np.float16), rec=rec); S.dev(out, n, **p.get('dev', {}))
        for f in F: os.remove(f)
        print(n, f'{time.time() - t0:.0f} s, samples and knots a ray', (cn.sum(0)[:2] / (w * h * ss * ss)).round(), flush=True)


if __name__ == '__main__': main(*sys.argv[1:])
