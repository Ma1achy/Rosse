"""Saturn-like rings as seen with their planet: light, shadow both ways, and ringshine. A stand-in until cloud/rings-small-bodies is pushed.
Depth against radius PRIOR (Cassini occultations, smoothed); fine ringlets are seeded. APPROXIMATE: single scattering plus a depth-dependent gain."""
import numpy as np
from weather import fbm
from numba import njit
_P = np.array([[1.10, 0], [1.235, .03], [1.30, .06], [1.40, .10], [1.50, .16], [1.525, .25], [1.53, 1.0], [1.58, .9], [1.63, 1.1], [1.66, 2.4], [1.75, 3.2], [1.84, 3.0], [1.87, 1.8], [1.93, 1.9], [1.948, 1.5], [1.951, .05], [1.965, .10], [1.99, .12], [2.02, .10], [2.025, .9], [2.05, .75], [2.12, .5], [2.2, .55], [2.265, .6], [2.2695, .5], [2.271, 0], [2.4, 0]])
@njit(cache=True)
def _grain(r):
    o = np.empty(r.size)
    for i in range(r.size): o[i] = .6 * fbm(r[i] * 40., .5, .5, 11, 6, .75) + .5 * fbm(r[i] * 9., 3.5, .5, 12, 3, .6)
    return o
class Rings:
    def __init__(s):
        s.r = np.linspace(1.1, 2.4, 8192); t = np.interp(s.r, _P[:, 0], _P[:, 1]); g = _grain(s.r); amp = np.interp(s.r, [1.2, 1.5, 1.53, 1.94, 1.951, 2.02, 2.03, 2.27], [.35, .35, .6, .6, .7, .7, .16, .16])
        t = t * np.exp(amp * g); t *= 1 - np.exp(-((s.r - 2.2142) / .0028)**2 / 2) * (abs(s.r - 2.2142) < .008); t *= 1 - .9 * (abs(s.r - 2.263) < .0007); s.t = np.maximum(t, 0); s.cum = np.cumsum(s.t) * (s.r[1] - s.r[0])
        s.col = np.interp(s.r, [1.2, 1.5, 1.56, 1.95, 2.0, 2.27], [.26, .34, .80, .95, .50, .70]) * (1 + .16 * np.clip(g, -2, 2) * (abs(s.r - 1.75) < .2) + .05 * g)                    # ring particle albedo in the red
    def tau(s, r, dr=None): return np.interp(r, s.r, s.t, 0, 0) if dr is None else np.maximum(np.interp(r + dr / 2, s.r, s.cum) - np.interp(r - dr / 2, s.r, s.cum), 0) / dr
    def trans(s, r, mu, dr): return np.mean([np.exp(-s.tau(r + k * dr, dr / 3) / mu) for k in (-.33, 0, .33)], 0)
    def cover(s, u, v, C):
        p = C @ np.array([0, 0, 1.]); z = -(u * p[0] + v * p[1]) / p[2]; return 1 - np.exp(-s.tau(np.sqrt(u * u + v * v + z * z)) / max(abs(p[2]), .02))
    def light(s, r, dr, mu, mu0, same, cosa, lam):
        """I/F of the ring at radius r for a face lit from the same side, or the other."""
        t = s.tau(r, dr); a = np.interp(r, s.r, s.col)[:, None] * np.interp(lam, [.4, .48, .56, .64, .69], [.56, .74, .90, 1., 1.02]); al = np.arccos(np.clip(cosa, -1, 1)); P = 8 / (3 * np.pi) * (np.sin(al) + (np.pi - al) * np.cos(al)) + .35 * np.exp(-al / .02)
        k = mu0 / (mu + mu0) * (1 - np.exp(-t * (1 / mu + 1 / mu0))) if same else mu0 / max(abs(mu0 - mu), 1e-3) * np.abs(np.exp(-t / max(mu, mu0)) - np.exp(-t / min(mu, mu0)))
        ms = 1 + .9 * a * (1 - np.exp(-t))[:, None]; return a * P / 4 * k[:, None] * ms
    def shade_planet(s, L, X, N, sun, C, lam):
        p = C @ np.array([0, 0, 1.]); ms = sun @ p; h = X @ p; t = -h / ms; Q = X + t[:, None] * sun; r = np.linalg.norm(Q, axis=1); T = np.where(t > 0, s.trans(r, abs(ms), .004), 1.); L = L * T[:, None]
        # ringshine: lit ring area seen from each latitude band and longitude, on a coarse mesh
        rr = np.linspace(1.25, 2.26, 10); ph = np.arange(36) * 2 * np.pi / 36; e1 = np.cross(p, sun); e1 /= np.linalg.norm(e1); e2 = np.cross(p, e1); G = np.concatenate([a * (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2) for a in rr]); ra = np.repeat(rr, 36); dA = ra * (rr[1] - rr[0]) * ph[1]
        b = G @ sun; lit = (b > 0) | (np.linalg.norm(G - b[:, None] * sun, axis=1) > .97); f = s.light(ra, .1, .5, abs(ms), True, .6, np.array([.56]))[:, 0] * lit; k = np.linspace(0, len(X) - 1, min(len(X), 3000)).astype(int); W = G[None] - X[k, None]; d2 = (W**2).sum(-1)
        side = np.sign(X[k] @ p) * np.sign(ms); c0 = np.maximum((W * N[k, None]).sum(-1), 0) / np.sqrt(d2); c1 = np.abs(W @ p) / np.sqrt(d2); E = (f * c0 * c1 / d2 * dA).sum(1) * np.where(side > 0, 1., .25) / np.pi * np.pi
        from scipy.interpolate import NearestNDInterpolator, LinearNDInterpolator
        F = LinearNDInterpolator(X[k, :2], E, 0.)(X[:, :2]); from optics import sun_irradiance
        return L + F[:, None] * .5 / np.pi * sun_irradiance(lam) / 9.58**2
    def draw(s, out, u, v, z, sun, C, g, rgb, px):
        p = C @ np.array([0, 0, 1.]); Z = -(u * p[0] + v * p[1]) / p[2]; r = np.sqrt(u * u + v * v + Z * Z); k = (r > 1.2) & (r < 2.29) & (Z > z); Q = np.stack([u[k], v[k], Z[k]], -1); mu, mu0 = abs(p[2]), abs(sun @ p); same = p[2] * (sun @ p) > 0
        import columns as Cc; from optics import sun_irradiance
        dr = np.maximum(px * np.abs((u[k] * 1 + v[k]) * 0 + 1) * np.maximum(1, np.sqrt(1 / mu**2 * ((v[k] / np.maximum(r[k], 1e-3))**2) + 0) * .6), .0006); I = s.light(r[k], dr, mu, mu0, same, sun[2], Cc.LAM)
        q = 1 / (1 - g.flat)**2 - 1; op = Q @ p; sp = sun @ p; A = 1 + q * sp * sp; b = Q @ sun + q * op * sp; c = (Q * Q).sum(1) + q * op * op - 1; D = b * b - A * c; soft = .5 * (1 - np.clip(D / .004, -1, 1)); lit = np.where(b < 0, soft, 1.)
        L = I * lit[:, None] * sun_irradiance(Cc.LAM) / g.au**2 / np.pi * 1.; out[k] = out[k] * np.exp(-s.tau(r[k], dr) / mu)[:, None] + rgb(L); return out
