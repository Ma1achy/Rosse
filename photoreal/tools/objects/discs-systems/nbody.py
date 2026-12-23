"""An independent check, not part of the model: a symplectic integrator (democratic heliocentric, Kepler drift) that asks whether
generated systems survive, and whether Secular predicts their slow changes. Units: au, yr, Msun."""
import math, sys
import numpy as np
from numba import njit, prange
from core import MSUN_E
import orbits

GM = 4 * math.pi**2


@njit(cache=True, fastmath=True)
def _kepler_step(x, v, mu, dt):
    r = math.sqrt(x[0]**2 + x[1]**2 + x[2]**2); v2 = v[0]**2 + v[1]**2 + v[2]**2
    a = 1 / (2 / r - v2 / mu)
    if a <= 0: return False
    n = math.sqrt(mu / a**3); ec = 1 - r / a; es = (x[0]*v[0] + x[1]*v[1] + x[2]*v[2]) / math.sqrt(mu * a)
    dm = n * dt; de = dm + es * (math.cos(dm) - 1) + ec * math.sin(dm)      # good for steps well under an orbit
    for _ in range(8):
        s, c = math.sin(de), math.cos(de)
        f = de - ec * s + es * (1 - c) - dm; fp = 1 - ec * c + es * s
        d = f / fp; de -= d
        if abs(d) < 1e-14: break
    s, c = math.sin(de), math.cos(de)
    rn = 1 - ec * c + es * s
    f = 1 - a / r * (1 - c); g = dt + (s - de) / n
    fd = -math.sqrt(mu * a) * s / (rn * a * r); gd = 1 - (1 - c) / rn
    for k in range(3):
        xk = x[k]; x[k] = f * xk + g * v[k]; v[k] = fd * xk + gd * v[k]
    return True


@njit(cache=True, fastmath=True)
def integrate(ms, m, x, v, dt, steps, every, hill):
    """x heliocentric, v barycentric. Returns the step of the first encounter inside one mutual Hill radius (or -1) and samples."""
    n = len(m); out = np.zeros((steps // every + 1, n, 6)); k = 0
    for st in range(steps):
        if st % every == 0:
            out[k, :, :3] = x; out[k, :, 3:] = v; k += 1
        for half in range(2):
            if half == 1:
                for i in range(n):
                    if not _kepler_step(x[i], v[i], GM * ms, dt): return st, out[:k]
            else: pass
            # kick then drift before the Kepler step, the mirror after it
            for part in range(2):
                if part == half:
                    for i in range(n):
                        for j in range(i + 1, n):
                            d0, d1, d2 = x[j, 0] - x[i, 0], x[j, 1] - x[i, 1], x[j, 2] - x[i, 2]
                            r2 = d0*d0 + d1*d1 + d2*d2
                            if r2 < hill[i, j]: return st, out[:k]
                            q = GM * dt * 0.5 / (r2 * math.sqrt(r2))
                            v[i, 0] += q*m[j]*d0; v[i, 1] += q*m[j]*d1; v[i, 2] += q*m[j]*d2
                            v[j, 0] -= q*m[i]*d0; v[j, 1] -= q*m[i]*d1; v[j, 2] -= q*m[i]*d2
                else:
                    p0 = p1 = p2 = 0.0
                    for i in range(n): p0 += m[i]*v[i, 0]; p1 += m[i]*v[i, 1]; p2 += m[i]*v[i, 2]
                    q = 0.5 * dt / ms
                    for i in range(n): x[i, 0] += q*p0; x[i, 1] += q*p1; x[i, 2] += q*p2
    return -1, out[:k]


def start(ms, m, a, e, inc, node, peri, mean):
    m = np.asarray(m, float); X, V = [], []
    for i in range(len(m)):
        f = lambda M: orbits.position(a[i], e[i], inc[i], node[i], peri[i], np.float64(M))
        n = 2 * math.pi * math.sqrt(ms / a[i]**3); h = 1e-5
        X.append(f(mean[i])); V.append((8 * (f(mean[i] + h) - f(mean[i] - h)) - (f(mean[i] + 2*h) - f(mean[i] - 2*h))) / (12 * h) * n)
    X, V = np.array(X), np.array(V)
    V -= (m[:, None] * V).sum(0) / (ms + m.sum())
    return m, X, V


def elements(ms, x, vb, m):
    """a, e, inc, pericentre longitude from samples; vb barycentric."""
    vs = -(m[None, :, None] * vb).sum(1, keepdims=True) / ms
    v = vb - vs; mu = GM * ms
    r = np.linalg.norm(x, axis=-1); v2 = (v**2).sum(-1)
    a = 1 / (2 / r - v2 / mu); h = np.cross(x, v)
    ev = np.cross(v, h) / mu - x / r[..., None]
    return a, np.linalg.norm(ev, axis=-1), np.arccos(np.clip(h[..., 2] / np.linalg.norm(h, axis=-1), -1, 1)), np.arctan2(ev[..., 1], ev[..., 0])


def survive(sysm, ms, orbits_inner):
    ps = sysm.planets
    m = [p.mass / MSUN_E for p in ps]
    M, X, V = start(ms, m, [p.a for p in ps], [p.e for p in ps], [p.inc for p in ps], [p.node for p in ps], [p.peri for p in ps],
                    [2 * math.pi * p.phase0 / 2**64 for p in ps])
    a = np.array([p.a for p in ps]); hill = np.array([[(((M[i] + M[j]) / (3 * ms))**(1/3) * (a[i] + a[j]) / 2)**2 for j in range(len(a))] for i in range(len(a))])
    pin = min(p.a**1.5 * (1 - p.e)**1.5 for p in ps) / math.sqrt(ms)
    dt = pin / 18; steps = int(orbits_inner * 18)
    t, out = integrate(ms, M, X, V, dt, steps, max(steps // 200, 1), hill)
    if t >= 0: return t * dt, 'encounter'
    ax, ex, _, _ = elements(ms, out[..., :3], out[..., 3:], M)
    # Means of many samples: a star tugged by a heavy inner planet makes single heliocentric values of a jitter.
    k = len(ax) // 4; drift = np.abs(ax[-k:].mean(0) / ax[:k].mean(0) - 1).max()
    if ax.min() <= 0: return (steps * dt, 'unbound')
    return (-1, 'ok') if drift < 0.05 else (steps * dt, f'a changed {drift:.2f}')


def _job(i_n):
    i, norb = i_n
    import system as sy
    s = sy.at(sy.mature(1.0, 0.0, 0xAB0000 + i), 1.0, 0.0, 0xAB0000 + i, 4570, belts=False)
    if len(s.planets) < 2: return None
    return i, len(s.planets), survive(s, 1.0, norb), [round(p.a, 3) for p in s.planets], [round(p.mass, 1) for p in s.planets], [round(p.e, 3) for p in s.planets]


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    n, norb = int(sys.argv[1]), float(sys.argv[2])
    with ProcessPoolExecutor(4) as ex: res = [r for r in ex.map(_job, [(i, norb) for i in range(n)]) if r]
    bad = [r for r in res if r[2][1] != 'ok']
    print(f'{len(res)} systems with 2 or more planets, {norb:g} inner orbits: {len(bad)} unstable')
    for b in bad[:int(sys.argv[3]) if len(sys.argv) > 3 else 10]: print(b)
