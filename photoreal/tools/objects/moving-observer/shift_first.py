"""The cheap way: g is known before the march, so the band tables get one more axis, log g. Error of that table against
the exact slide, by steps per octave. Same sources and the same error measure as bands.py."""
import json, os
import numpy as np
import spectra as S, bands as Bd

if __name__ == '__main__':
    um, src = Bd.sources(); out = {}
    for per in (2, 4, 8, 16):
        k = np.arange(np.floor(np.log2(.3) * per), np.ceil(np.log2(1300) * per) + 1) / per; rms = {}
        for n, f in src.items():
            tab = np.log(np.maximum(np.array([S.eye(2**(3 * x) * S.loglog(S.UM * 2**x, um, f)) for x in k]), 1e-300)); q = np.random.default_rng(0).uniform(np.log2(.32), np.log2(1200), 400); e = []
            for x in q:
                t = S.eye(2**(3 * x) * S.loglog(S.UM * 2**x, um, f))
                if t[1] < 1e-6 * S.eye(S.loglog(S.UM, um, f))[1]: continue      # the table holds no such light there
                a = np.exp([np.interp(x, k, tab[:, c]) for c in range(3)]); e.append(abs(a - t).max() / t.max())
            rms[n] = float(np.sqrt(np.mean(np.square(e))))
        out[f'{per} per octave'] = dict(rows=len(k), rms_mean=round(float(np.mean(list(rms.values()))), 5), rms_worst=round(max(rms.values()), 5), worst=max(rms, key=rms.get))
    json.dump(out, open(os.path.join(S.HERE, 'results', 'shift-first.json'), 'w'), indent=1); print(out)
