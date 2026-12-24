"""Planets of lens stars: which would show? Each trial puts one planet of mass ratio q at separation s beside the lens of a drawn event and
compares the light with the same event without it. The law of planets is applied afterwards, so one run serves any law."""
import base, numpy as np
import galaxy as G, multi, single, survey as V, observe as O
from units import *

SEEN = 160.                                           # chi2 above the single-lens curve, as in the Roman forecasts


def suzuki(lq, s):
    """Planets per star per unit log q per unit log s (Suzuki and others 2016, broken power law; PRIOR)."""
    q = 10**lq; return .61 * np.where(q > 1.7e-4, (q / 1.7e-4)**-.93, (q / 1.7e-4)**.6) * s**.49


def cassan(M, s, flat=2.):
    """dN / dlog M dlog a: 0.24 (M/95)^-0.73, level at 2 below 5.2 Earth masses: the fiducial law of the 2019 Roman forecast (PRIOR)."""
    return np.minimum(.24 * (M / 95.)**-.73, flat)


def disc_light(z, rho, zl, el, k=3, m=8):
    """Mean over a star's face with limb darkening 0.3: centre + k rings of m rays, equal area. APPROXIMATE near a caustic, where multi.fill is
    exact; the error averages out over a crossing and is well below the choice of threshold."""
    r = np.sqrt((np.arange(k) + .5) / k); P = (r[:, None] * np.exp(1j * (np.arange(m) + .5 * (np.arange(k)[:, None] % 2)) * 2 * np.pi / m)).ravel(); mu = np.repeat(np.sqrt(1 - r * r), m); w = 1 - .3 * (1 - 1.5 * mu); w /= w.sum()
    return sum(a * multi.magnify(z + rho * p, zl[None], el)[0] for p, a in zip(P, w))


def trial(ev, k, lq, ls, al, t, sv):
    """chi2 of a planet's mark at the epochs t, after rescaling the single-lens curve in light and base (two free numbers)."""
    zl, el = multi.binary(10**ls, 10**lq); s = 10**ls; z = multi.track(t, ev['t0'][k], ev['u0'][k], ev['te'][k], al)
    rho = ev['rho'][k]; A = multi.magnify(z, zl[None], el)[0]; A0 = single.amp(np.abs(z)); bad = np.abs(A / A0 - 1) > .003
    # finite source where it can matter: near the planet's own marks and near the peak
    near = (np.abs(z - (zl[1] - 1 / np.conj(zl[1] - zl[0]))) < 6 * rho + 4 * np.sqrt(el[1])) | (np.abs(z) < 4 * rho) | bad
    if near.any(): A[near] = disc_light(z[near], rho, zl, el); A0[near] = V.light(np.abs(z[near]), rho)
    ins = sv.ins; fs = O.rate(ins, ev['mag'][k, ins.band]); fb = ev['blend'][k]; f = fs * A + fb; n = O.pixels(ins); b = (10**(-.4 * (ins.sky - ins.zp)) * ins.pixel**2 + ins.dark + ev['back']) + ins.read**2 / ins.texp
    e = np.sqrt((f + n * b) / ins.texp + (ins.floor * f)**2); e = np.where(f * ins.texp * O.psf(ins).max() > ins.full, np.inf, e); d = fs * (A - A0); w = 1 / e**2
    M = np.stack([A0, np.ones_like(A0)], -1); N = (M * w[:, None]).T @ M + 1e-12 * np.eye(2); c = np.linalg.solve(N, (M * w[:, None]).T @ d); return float((w * (d - M @ c)**2).sum()), A, A0


def run(sv, n=1500, seed=3, field=0, LQ=(-6.5, -1.5), LS=(-.6, .6), points=1200):
    """n trials: even in log q and log s, on found events with a star as lens. Returns the event table with q, s and chi2 of the mark."""
    ev = V.draw_events(sv, 3 * n, seed, 1., [G.STAR, G.BD, G.WD], field); V.found(ev, sv, seed); rng = np.random.default_rng([seed, 21]); idx = np.arange(3 * n)[:n]
    lq, ls, al = rng.uniform(*LQ, n), rng.uniform(*LS, n), rng.uniform(0, 2 * np.pi, n); c2 = np.zeros(n); T = V.epochs(sv, np.random.default_rng([seed, 12]))
    for j in idx:
        if ev['chi2'][j] < V.DCHI: continue
        i0, i1 = np.searchsorted(T, [ev['t0'][j] - 3 * ev['te'][j], ev['t0'][j] + 3 * ev['te'][j]]); t = T[i0:i1]
        if len(t) < 10: continue
        # find where the planet matters on a thin set, then keep every epoch there
        st = max(len(t) // points, 1); c, A, A0 = trial(ev, j, lq[j], ls[j], al[j], t[::st], sv); c2[j] = c * st
        if st > 1 and c * st > 5: hot = np.where(np.abs(A / A0 - 1) > .002)[0] * st; c2[j] = _full(ev, j, lq[j], ls[j], al[j], t, hot, st, sv, c2[j])
    r = {k: v[:n] if isinstance(v, np.ndarray) and len(v) == 3 * n else v for k, v in ev.items()}; r.update(lq=lq, ls=ls, mark=c2, per=ev['per'] * 3, M=10**lq * r['m'] / MEARTH, area=(LQ[1] - LQ[0]) * (LS[1] - LS[0])); return r


def _full(ev, j, lq, ls, al, t, hot, st, sv, c):
    lo, hi = max(hot.min() - st, 0) if len(hot) else 0, (hot.max() + st) if len(hot) else 0
    if hi - lo < 5 or hi - lo > 6000: return c
    return max(trial(ev, j, lq, ls, al, t[lo:hi], sv)[0], 0.)


def yields(r, sv, law, field=0):
    """Expected number of planets in one field over the survey: weight of each trial, and whether it shows."""
    w = law(r) * r['area'] * r['per'] * sv.fields[field][2] * r['span']; return w, r['mark'] > SEEN
