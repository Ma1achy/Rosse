"""Light of the pieces against the sheet at every height, over thousands of places (one picture holds too few wakes to judge by).
python3 tests/handover.py [ring ...]"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import nearby as N, pieces as PC, scene as S, ringmodel as RM
WHERE = dict(A=128e6, B=107e6, C=83e6, CD=119.5e6); Y = np.array([.2126, .7152, .0722])
def ratios(kind, heights=(10., 100., 1000., 4000., 8000.), sun=(24, 34), pitch=(-20, -40, -65), heads=(20, 95, 170, 245, 320), npos=4000, npl=1500, raw=False, cheap=False):
    s = RM.saturn(); v = S.sun_at(*sun); p = N.Place(s, WHERE[kind], kind, v, quiet=True, npos=npl, cheap=cheap); npos = int(npos * min(1 / -np.expm1(-p.tau / .35), 6.)); D = np.array([S.sun_at(a, b) for a in pitch for b in heads]); mus = np.geomspace(.01, 1, 14); T = S.RingTab(s, v[2], mus); L, _ = N.sheet_dir(s, T, mus, p.r, D, v); L = L @ Y; out = []
    for h in heights:
        q = np.empty(len(D)); f = h * 7.2e-4 / np.abs(D[:, 2])
        for i, d in enumerate(D): q[i] = PC.probe(D[i:i + 1], npos, 0., f[i], v, p.B, p.F, p.thin, p.flat, p.sc, p.M, p.G[:5] + (0., 0., 0.), 5000., 77 + i, cheap)[0, :3] @ Y * (1 if raw else PC.gain_at(p.K, p.feet, f[i], d[2], np.arctan2(d[1], d[0]), 1.))
        out.append((q.mean() / L.mean(), np.abs(q / L - 1).mean(), (q / L).min(), (q / L).max()))
    return np.array(out), heights
if __name__ == '__main__':
    for k in sys.argv[1:] or WHERE:
        o, H = ratios(k)
        for h, a in zip(H, o): print(f'{k:3s}{h:7.0f} m  pieces over sheet {a[0]:.3f}   per direction: mean error {a[1]:.3f}, {a[2]:.2f} to {a[3]:.2f}', flush=True)
