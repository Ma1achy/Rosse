"""How much does leaving out polarisation matter? The truth tracer again, carrying linear polarisation (I, Q, U) backward.
EXACT for molecules up to circular light, which molecules do not make from linear; APPROXIMATE for haze, which is taken to keep polarisation.
python3 polar.py [world]"""
import sys, numpy as np, air
from air import W, O, LAM
import truth as T
from numba import njit, prange
@njit(cache=True)
def _m(c, P, mu, dep):
    """Scattering matrix entries 11, 12, 22, 33 for component c, reference axis across the scattering plane."""
    p = T.phase_at(P[c], mu)
    if c == 0: a = dep * .75; return p, a * (1 - mu * mu), a * (1 + mu * mu), 2 * a * mu
    return p, 0., p, p
@njit(cache=True)
def _path(r, sca, ext, P, cdf, A, o, d, s, dep, vec):
    x = o.copy(); d = d.copy(); R = np.sqrt((x * x).sum()); k = T.shell(r, R); q0, q1, q2 = 1., 0., 0.; a = np.array([0., 0., 1.]) if abs(d[2]) < .9 else np.array([1., 0., 0.]); e = np.cross(a, d); e /= np.sqrt((e * e).sum()); L = 0.; C = sca.shape[0]
    for n in range(400):
        tau = -np.log(1 - np.random.random()); m = min(max((x * d).sum() / R, -1.), 1.); hit = False
        while True:
            t, u = T.step(r, k, R, m); w = ext[k] * t
            if w > tau: x = x + d * (tau / ext[k]); break
            tau -= w; x = x + d * t; k += u; R = r[k + 1] if u < 0 else r[min(k, r.size - 1)]; x = x * (R / np.sqrt((x * x).sum()))
            if k < 0: hit = True; break
            if k >= ext.size: return L
            m = min(max((x * d).sum() / R, -1.), 1.)
            if u > 0 and m < 0: m = 1e-9
        if hit:
            k = 0; R = r[0]; nrm = x / R; ms = (nrm * s).sum()
            if ms > 0: L += q0 * A / np.pi * ms * np.exp(-T.depth(r, ext, 0, R, ms))
            q0 *= A; q1 = q2 = 0.
            if q0 < .02: return L
            d = T.turn(nrm, np.sqrt(np.random.random()), 2 * np.pi * np.random.random()); a = np.array([0., 0., 1.]) if abs(d[2]) < .9 else np.array([1., 0., 0.]); e = np.cross(a, d); e /= np.sqrt((e * e).sum()); continue
        R = min(max(np.sqrt((x * x).sum()), r[k]), r[k + 1]); tot = sca[:, k].sum(); ms = (x * s).sum() / R; cs = (d * s).sum(); dep_ = T.depth(r, ext, k, R, ms)
        def_n = np.cross(d, s); l = np.sqrt((def_n * def_n).sum())
        if dep_ < 60:
            c2 = 1.; s2 = 0.
            if l > 1e-9: nn = def_n / l; c = (e * nn).sum(); sn = (np.cross(d, e) * nn).sum(); c2 = c * c - sn * sn; s2 = 2 * c * sn
            q = 0.
            for c_ in range(C):
                if sca[c_, k] > 0: p, b, _, _ = _m(c_, P, cs, dep); q += sca[c_, k] * (q0 * p + vec * (q1 * c2 + q2 * s2) * b)
            L += q / ext[k] * np.exp(-dep_) / (4 * np.pi)
        w = tot / ext[k]; u = np.random.random() * tot; c_ = 0
        while c_ < C - 1 and u > sca[c_, k]: u -= sca[c_, k]; c_ += 1
        u = np.random.random(); i = min(max(np.searchsorted(cdf[c_], u) - 1, 0), T.THETA.size - 2); f = (u - cdf[c_, i]) / max(cdf[c_, i + 1] - cdf[c_, i], 1e-300); mu = T.MU[i] + f * (T.MU[i + 1] - T.MU[i]); new = T.turn(d, mu, 2 * np.pi * np.random.random())
        nn = np.cross(d, new); l = np.sqrt((nn * nn).sum())
        if l > 1e-9:
            nn /= l; c = (e * nn).sum(); sn = (np.cross(d, e) * nn).sum(); c2 = c * c - sn * sn; s2 = 2 * c * sn; a1 = q1 * c2 + q2 * s2; a2 = -q1 * s2 + q2 * c2; p, b, g, h = _m(c_, P, mu, dep); q1 = vec * w * (q0 * b + a1 * g) / p; q0 = w * (q0 + vec * a1 * b / p); q2 = vec * w * a2 * h / p; e = nn
        d = new
        if q0 < 1e-3: return L
    return L
@njit(parallel=True, cache=True)
def run(r, sca, ext, P, cdf, A, o, D, s, dep, vec, N):
    out = np.zeros((D.shape[0], 32))
    for q in prange(D.shape[0] * 32):
        np.random.seed(9 + q); a = 0.
        for _ in range(N): a += _path(r, sca, ext, P, cdf, A, o, D[q // 32], s, dep, vec)
        out[q // 32, q % 32] = a / N
    return out
if __name__ == '__main__':
    from check import ray; import green as G
    w = air.RECORDS[sys.argv[1] if len(sys.argv) > 1 else 'molecules'](); K = O.king(w.mix); g = 6 * (K - 1) / (3 + 7 * K); dep = (1 - g) / (1 + g / 2)
    V = [(90, 0), (45, 0), (45, 90), (45, 180), (15, 90), (15, 180), (4, 90), (4, 180)]; D = np.array([ray(*v) for v in V]); print('views (el, az)', V)
    for sun in (40., 5., 1.):
        S = []; Es = []
        for l in LAM[1::3]:
            L = W.layers(w, l, 60); q = [run(L.r, L.sca, L.ext, L.phase, T.cdfs(L.phase), L.ground, np.array([0, 0, L.r[0] + 2.]), D, ray(sun, 0), dep, v, 2600) * L.E for v in (1., 0.)]; S.append([a.mean(1) for a in q]); Es.append(np.hypot(*[a.std(1) / 32**.5 / a.mean(1) for a in q]))
        S = np.array(S); lam = LAM[1::3]
        for i, l in enumerate(lam): print(f'star {sun:4.0f} {l:.3f} um: left out / kept - 1, %', ' '.join(f'{100 * (S[i, 1, v] / S[i, 0, v] - 1):+5.1f}' for v in range(len(V))), f'  noise {100 * Es[i].mean():.1f}')
        (a, _), (b, _) = (G.duv(O.to_xyz(S[:, k].T, lam)) for k in (0, 1)); print('          change of Duv x 1000', ' '.join(f'{y - x:+5.1f}' for x, y in zip(a, b)), flush=True)
