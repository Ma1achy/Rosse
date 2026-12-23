"""How many bands must be kept so that any frequency shift can be applied afterwards? Measured on the renderer's own spectra.
Error = worst of X, Y, Z (against Y of the same light) over a range of g. Run: python bands.py"""
import json, os
import numpy as np
import spectra as S

SETS = dict(old=9.95, middle=9., young=7.2, very_young=6.4)


def sources():
    s = S.seds(); um = s['um']; o = {k: S.stars_of(a) for k, a in SETS.items()}; k = S.extinction(um)
    o['old behind 2 mag of dust'] = o['old'] * np.exp(-2 / 1.086 * k); o['stars and dust glow'] = o['old'] + .5 * s['dust'][3, 3]; return um, o


def error(per, gs, lo=.1, hi=1000., log=True):
    um, o = sources(); B = S.Bands(lo, hi, per); out = {}
    for n, f in o.items():
        v = B.sample(um, f); e = []
        for g in gs:
            t = S.eye(g**3 * S.loglog(S.UM * g, um, f)); a = B.see(v, g) if log else B.matrix(g) @ v
            if t[1] > 1e-6 * S.eye(S.loglog(S.UM, um, f))[1]: e.append(np.abs(a - t).max() / t.max())
        out[n] = (float(np.sqrt(np.mean(np.square(e)))), float(np.max(e)))
    return out


def table():
    R = {}
    for name, b in (('0.1c', .1), ('0.5c', .5), ('0.9c', .9), ('0.99c', .99), ('0.9999c', .9999), ('ahead only, 0.9999c', -.9999)):
        ah = b < 0; b = abs(b); d = np.sqrt((1 + b) / (1 - b)); gs = np.geomspace(1. if ah else max(1 / d, .3), min(d, 1300), 60)   # below g = 0.3 the eye looks at rest light under 0.1 um
        R[name] = {p: {log: error(p, gs, log=log) for log in (True, False)} for p in (2, 3, 4, 6, 8)}
    return R


if __name__ == '__main__':
    R = table(); out = {}
    for n, r in R.items():
        for p, q in r.items():
            for log, e in q.items():
                w = max(e.items(), key=lambda t: t[1][0]); out[f'{n} {p}/oct {"log" if log else "linear"}'] = dict(rms_mean=round(float(np.mean([x[0] for x in e.values()])), 4), rms_worst=round(w[1][0], 4), worst=w[0], peak=round(max(x[1] for x in e.values()), 4))
    os.makedirs(os.path.join(S.HERE, 'results'), exist_ok=True); json.dump(out, open(os.path.join(S.HERE, 'results', 'bands.json'), 'w'), indent=1)
    for k, v in out.items(): print(k, v)
