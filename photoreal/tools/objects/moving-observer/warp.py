"""Light through an Alcubierre bubble, traced exactly. HYPOTHETICAL space-time: it needs energy density below zero.

    ds2 = -dt2 + (dx - v f dt)2 + dy2 + dz2,   f = 1 inside, 0 outside, v(t) the bubble's speed (any value).

A photon's energy for observers at rest outside is |p|, and h = |p| + v f p_x is its Hamiltonian in t, so
    dx/dt = p/|p| + v f x_hat,    dp_i/dt = -v p_x df/dx_i.
Nothing is approximated but the step (fourth order). The crew at the centre float freely and their clock runs with t.

Exact results used as tests, constant v, crew at the centre, theta from straight ahead on the sky:
    g = 1 + v cos(theta_sky)                       (h - v p_x is conserved)
    light from exactly 90 degrees is neither moved nor shifted
    for v >= 1 light from sky angles beyond arccos(-1/v) never arrives: a black cap behind the ship.
"""
import math
import numpy as np
from numba import njit, prange


@njit(inline='always')
def shape(r, R, s): return (math.tanh(s * (r + R)) - math.tanh(s * (r - R))) / (2 * math.tanh(s * R))
@njit(inline='always')
def slope(r, R, s): return s * (1 / math.cosh(min(s * (r + R), 300.))**2 - 1 / math.cosh(min(abs(s * (r - R)), 300.))**2) / (2 * math.tanh(s * R))


@njit
def history(t, H):
    """(bubble position, speed) at time t from a uniform table H = [t0, dt, x..., v...]; held at constant speed outside it."""
    n = (len(H) - 2) // 2; u = (t - H[0]) / H[1]
    if u <= 0: return H[2] + H[2 + n] * (t - H[0]), H[2 + n]
    if u >= n - 1: return H[1 + n] + H[1 + 2 * n] * (t - H[0] - (n - 1) * H[1]), H[1 + 2 * n]
    i = int(u); f = u - i; h = H[1]; a, b, p, q = H[2 + i], H[3 + i], H[2 + n + i], H[3 + n + i]
    return a + f * h * (p + f * (q - p) / 2) + f * f * (3 - 2 * f) * (b - a - h * (p + q) / 2), p + f * (q - p)


@njit
def deriv(t, y, H, R, s, o):
    xs, v = history(t, H); X = y[0] - xs; r = math.sqrt(X * X + y[1] * y[1] + y[2] * y[2]) + 1e-12; w = math.sqrt(y[3]**2 + y[4]**2 + y[5]**2)
    f = shape(r, R, s); k = -v * y[3] * slope(r, R, s) / r
    o[0] = y[3] / w + v * f; o[1] = y[4] / w; o[2] = y[5] / w; o[3] = k * X; o[4] = k * y[1]; o[5] = k * y[2]
    return r, v, f


@njit
def trace(t, x, d, H, R, s, reach, dark, out):
    """Backwards from (t, x) along view direction d. out = sky direction (3), g, time, steps. g = 0: nothing arrives.
    The step is a fraction of the wall's width near it and grows with distance from it."""
    y = np.empty(6); k = np.empty((4, 6)); z = np.empty(6); n = 0
    r, v, f = deriv(t, np.array([x[0], x[1], x[2], 1., 0., 0.]), H, R, s, k[0])
    for i in range(3): y[i] = x[i]; y[i + 3] = -d[i]
    while n < 60000:
        r, v, f = deriv(t, y, H, R, s, k[0]); w = math.sqrt(y[3]**2 + y[4]**2 + y[5]**2)
        if w > dark: out[3] = 0.; out[4] = t; out[5] = n; return
        if r > reach:                                     # clear of the bubble and it can no longer catch the ray up
            xs, vv = history(t, H); X = y[0] - xs; rr = X * (y[3] / w - vv) + y[1] * y[4] / w + y[2] * y[5] / w
            if rr < 0 or r > 60 * R: break
        h = -(.07 / s + .06 * abs(r - R)) / (1 + v)
        for i in range(6): z[i] = y[i] + h / 2 * k[0, i]
        deriv(t + h / 2, z, H, R, s, k[1])
        for i in range(6): z[i] = y[i] + h / 2 * k[1, i]
        deriv(t + h / 2, z, H, R, s, k[2])
        for i in range(6): z[i] = y[i] + h * k[2, i]
        deriv(t + h, z, H, R, s, k[3])
        for i in range(6): y[i] += h / 6 * (k[0, i] + 2 * k[1, i] + 2 * k[2, i] + k[3, i])
        t += h; n += 1
    w = math.sqrt(y[3]**2 + y[4]**2 + y[5]**2)
    for i in range(3): out[i] = -y[3 + i] / w
    out[3] = 1 / w; out[4] = t; out[5] = n


@njit(parallel=True)
def _many(t, x, D, H, R, s, reach, dark):
    o = np.zeros((D.shape[0], 6))
    for i in prange(D.shape[0]): trace(t, x, D[i], H, R, s, reach, dark, o[i])
    return o


def steady(v): return np.array([-1., 1., -v, 0., v, v])


def ramp(speed, t0, t1, n=2000):
    """History from a speed function v(t); the bubble is at x = 0 at t = 0."""
    t = np.linspace(t0, t1, n); v = np.array([speed(u) for u in t]); h = t[1] - t[0]; x = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * h)])
    x -= np.interp(0, t, x) if t0 <= 0 <= t1 else 0; return np.concatenate([[t0, h], x, v])


def view(d, H, R=1., s=8., t=0., x=None, dark=1e4):
    """View directions -> (sky directions, g, black?). x: camera position; None = the bubble's centre at t."""
    d = np.asarray(d, float); x = np.array([history(t, H)[0], 0., 0.]) if x is None else np.asarray(x, float)
    o = _many(t, x, d.reshape(-1, 3), H, R, s, R + 14 / s, dark); sh = d.shape[:-1]
    return o[:, :3].reshape(d.shape), o[:, 3].reshape(sh), (o[:, 3] == 0).reshape(sh)


def bridge_table(H, R=1., s=8., t=0., n=1024, dark=1e4):
    """The bridge view is round about the flight axis: 1D table over the ship angle -> sky angle, g. All a GPU needs."""
    a = np.linspace(0, np.pi, n); d = np.stack([np.cos(a), np.sin(a), 0 * a], -1); q, g, b = view(d, H, R, s, t, dark=dark)
    return a, np.arctan2(q[:, 1], q[:, 0]), g, b
