"""The weather layer of a banded giant, solved once per planet on a sphere.

One moving layer over deep steady jets:   q = lap(psi) - (psi - psi_deep) / Ld^2 + f,   Dq/Dt = storms - drag,
with Ld a set length, wider at the equator. q is carried by a semi-Lagrangian step (cubic, clamped to its neighbours), psi comes
from q by a Fourier transform in longitude and one tridiagonal solve per wavenumber. The zonal mean is pulled to the jets.
APPROXIMATE: quasi-geostrophic, one layer. Order-free: every result is the same for any number of threads.
Units: metres, seconds. Eastward u = -dpsi/dlat / R, northward v = dpsi/dlon / (R cos lat)."""
import os, sys, hashlib
from dataclasses import dataclass, field
import numpy as np
from numba import njit, prange
from scipy.fft import rfft, irfft

DAY = 86400.
CACHE = os.environ.get('ROSSE_GIANT_CACHE', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'rosse-giant')); os.makedirs(CACHE, exist_ok=True)

@dataclass
class Flow:
    """Everything the solver needs. Vortex rows: lon, lat (deg), half-height (m), stretch, edge speed (m/s, + anticyclone), shield."""
    name: str
    R: float; spin: float                       # m, rad/s
    jets: np.ndarray                            # [[lat deg, m/s]]
    Ld: float = 1.6e6                           # m, at mid latitudes and poles
    hold: float = .5                           # days; pull of listed vortices to their tracks (0: they are free)
    storms: float = 30.                         # births per day over the planet
    storm_r: tuple = (6e5, 1.4e6)               # m
    storm_q: float = 1.2                        # strength over f at 45 degrees
    storm_life: float = .8                      # days
    storm_lat: np.ndarray = None                # [[lat, weight]]
    cyclones: float = .3                        # share of storms that spin the cyclonic way
    vortices: list = field(default_factory=list)
    wakes: list = field(default_factory=list)   # extra storms: [lon, spread, lat, spread, births per day]
    pull: float = 12.; drag: float = 90.        # days
    spinup: float = 30.; keep: float = 9.      # days
    seed: int = 5; ny: int = 1024; dt: float = 5400.; smooth: float = .7

@njit(parallel=True, cache=True)
def invert_modes(F, lat, dl, k2, R):
    """lap(psi) - k2 psi = F for every zonal wavenumber (columns)."""
    ny, nm = F.shape; out = np.empty_like(F); R2 = R * R * dl * dl
    cc = np.cos(lat); cn = np.cos(lat + .5 * dl); cs = np.cos(lat - .5 * dl); cn[-1] = 0.; cs[0] = 0.
    for m in prange(nm):
        cp = np.empty(ny); dp = np.empty(ny, np.complex128)
        s = (2 * np.sin(np.pi * m / (2 * ny)) / (np.pi / ny))**2 * dl * dl          # the finite-difference wavenumber
        for j in range(ny):
            a = cs[j] / cc[j] / R2; c = cn[j] / cc[j] / R2; b = -(a + c) - s / (cc[j]**2 * R2) - k2[j]
            if j == 0: cp[0] = c / b; dp[0] = F[0, m] / b
            else:
                w = 1 / (b - a * cp[j - 1]); cp[j] = c * w; dp[j] = (F[j, m] - a * dp[j - 1]) * w
        out[ny - 1, m] = dp[ny - 1]
        for j in range(ny - 2, -1, -1): out[j, m] = dp[j] - cp[j] * out[j + 1, m]
    return out

def pad(A, n=2):
    """Ghost rows across the poles, ghost columns round the date line."""
    h = A.shape[1] // 2; A = np.concatenate([np.roll(A[:n][::-1], h, 1), A, np.roll(A[-n:][::-1], h, 1)]); return np.concatenate([A[:, -n:], A, A[:, :n]], 1)

@njit(cache=True, fastmath=True, inline='always')
def _cr(t):
    """Catmull-Rom weights."""
    return ((-.5 * t + 1.) * t - .5) * t, (1.5 * t - 2.5) * t * t + 1., ((-1.5 * t + 2.) * t + .5) * t, (.5 * t - .5) * t * t

@njit(parallel=True, cache=True, fastmath=True)
def velocity(psi, lat, dl, R):
    """Cartesian velocity on the grid from padded psi."""
    ny, nx = psi.shape[0] - 4, psi.shape[1] - 4; V = np.empty((ny + 4, nx + 4, 3), np.float32)
    for j in prange(ny):
        sl, cl = np.sin(lat[j]), np.cos(lat[j])
        for i in range(nx):
            a, b = j + 2, i + 2; lo = (i + .5) * dl; u = -(8 * (psi[a + 1, b] - psi[a - 1, b]) - (psi[a + 2, b] - psi[a - 2, b])) / (12 * dl * R)
            v = (8 * (psi[a, b + 1] - psi[a, b - 1]) - (psi[a, b + 2] - psi[a, b - 2])) / (12 * dl * R * cl); s, c = np.sin(lo), np.cos(lo)
            V[a, b, 0] = -u * s - v * sl * c; V[a, b, 1] = u * c - v * sl * s; V[a, b, 2] = v * cl
    for j in range(2):
        for i in range(nx):
            k = (i + nx // 2) % nx + 2; V[1 - j, i + 2] = V[2 + j, k]; V[ny + 2 + j, i + 2] = V[ny + 1 - j, k]
    for j in range(ny + 4):
        for i in range(2): V[j, i] = V[j, nx + i]; V[j, nx + 2 + i] = V[j, 2 + i]
    return V

@njit(parallel=True, cache=True, fastmath=True)
def advect(q, V, lat, dl, dt, R):
    """q (padded) at the departure points of grid nodes, three midpoint iterations in V (padded, mid-time)."""
    ny, nx = q.shape[0] - 4, q.shape[1] - 4; out = np.empty((ny, nx), np.float64)
    for j in prange(ny):
        sl, cl = np.sin(lat[j]), np.cos(lat[j])
        for i in range(nx):
            lo = (i + .5) * dl; x, y, z = cl * np.cos(lo), cl * np.sin(lo), sl; vx, vy, vz = V[j + 2, i + 2]; h = .5 * dt / R
            for it in range(3):
                a, b, c = x - vx * h, y - vy * h, z - vz * h; n = 1 / np.sqrt(a * a + b * b + c * c); a *= n; b *= n; c *= n
                if it == 2: break
                g = (np.arctan2(b, a) % (2 * np.pi)) / dl + 1.5; f = (np.arcsin(c) + np.pi / 2) / dl + 1.5; I, J = int(g), int(f); g -= I; f -= J
                w0, w1, w2, w3 = (1 - f) * (1 - g), (1 - f) * g, f * (1 - g), f * g
                vx = w0 * V[J, I, 0] + w1 * V[J, I + 1, 0] + w2 * V[J + 1, I, 0] + w3 * V[J + 1, I + 1, 0]
                vy = w0 * V[J, I, 1] + w1 * V[J, I + 1, 1] + w2 * V[J + 1, I, 1] + w3 * V[J + 1, I + 1, 1]
                vz = w0 * V[J, I, 2] + w1 * V[J, I + 1, 2] + w2 * V[J + 1, I, 2] + w3 * V[J + 1, I + 1, 2]
            p = x * a + y * b + z * c; a, b, c = 2 * p * a - x, 2 * p * b - y, 2 * p * c - z          # the far end of the arc
            g = (np.arctan2(b, a) % (2 * np.pi)) / dl + 1.5; f = (np.arcsin(min(max(c, -1.), 1.)) + np.pi / 2) / dl + 1.5; I, J = int(g), int(f)
            wx = _cr(g - I); wy = _cr(f - J); r = 0.; lo_, hi_ = 1e30, -1e30
            for m in range(4):
                s = 0.
                for k in range(4):
                    v = q[J - 1 + m, I - 1 + k]; s += wx[k] * v
                    if 0 < m < 3 and 0 < k < 3: lo_ = min(lo_, v); hi_ = max(hi_, v)
                r += wy[m] * s
            out[j, i] = min(max(r, lo_), hi_)
    return out

def unit(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat); return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])

@njit(parallel=True, cache=True, fastmath=True)
def stamp(q, lat, dl, rows):
    """Add patches: rows (x, y, z, half-height rad, stretch, amount, shield)."""
    ny, nx = q.shape
    for j in prange(ny):
        sl, cl = np.sin(lat[j]), np.cos(lat[j])
        for k in range(rows.shape[0]):
            cx, cy, cz, a, st, A, sh = rows[k]
            if abs(sl - cz) > 4 * a and abs(np.arcsin(cz) - lat[j]) > 4 * a: continue
            cc = max(np.sqrt(cx * cx + cy * cy), 1e-6)
            for i in range(nx):
                lo = (i + .5) * dl; x, y = cl * np.cos(lo), cl * np.sin(lo)
                if x * cx + y * cy + sl * cz < 0: continue
                e = (-cy * x + cx * y) / cc; n = (sl - (x * cx + y * cy + sl * cz) * cz) / cc
                r2 = (e / st)**2 + n * n; r2 /= a * a
                if r2 < 16: q[j, i] += A * (np.exp(-r2 * r2) - sh * r2 * np.exp(-.55 * r2))

@njit(parallel=True, cache=True, fastmath=True)
def nudge(q, lat, dl, rows, q0, k):
    """Pull q toward each held vortex inside its rim; clear like-signed debris just outside."""
    ny, nx = q.shape
    for j in prange(ny):
        sl, cl = np.sin(lat[j]), np.cos(lat[j])
        for v in range(rows.shape[0]):
            cx, cy, cz, a, st, A, sh = rows[v]
            if abs(np.arcsin(cz) - lat[j]) > 1.6 * a: continue
            cc = max(np.sqrt(cx * cx + cy * cy), 1e-6)
            for i in range(nx):
                lo = (i + .5) * dl; x, y = cl * np.cos(lo), cl * np.sin(lo); d = x * cx + y * cy + sl * cz
                if d < 0: continue
                e = (-cy * x + cx * y) / cc; n = (sl - d * cz) / cc; r2 = ((e / st)**2 + n * n) / (a * a)
                if 2.2 <= r2 < 14 and sh == 0. and (q[j, i] - q0[j]) * A > .25 * A * A: q[j, i] += k * (q0[j] - q[j, i])
                if r2 < 2.2: q[j, i] += k * np.exp(-r2 * r2 * r2) * (q0[j] + A * np.exp(-r2 * r2) - q[j, i])

def drift(F, idx, t):
    """Degrees moved east by held vortices: slow and closed-form. Mid-latitude ovals ride a quarter of the local jet."""
    out = []
    for k in np.atleast_1d(idx):
        lo, la, a, st, v, sh = F.vortices[k]; u = 0. if abs(la) > 80 else -3.5 if abs(la) < 25 else float(np.interp(la, F.jets[:, 0], F.jets[:, 1])) * .25
        out.append((-.12 if la < -80 else .05 if la > 80 else 0.) * t / DAY + np.degrees(u * t / (F.R * np.cos(np.radians(min(abs(la), 80))))))
    return np.array(out)

def storm_rows(F, t0, t1, rng_seed):
    """Births between two times. One generator per day, so any day can be made alone."""
    out = []
    for d in range(int(np.floor(t0 / DAY)), int(np.ceil(t1 / DAY))):
        g = np.random.default_rng([rng_seed, d + 100000]); n = g.poisson(F.storms); L = np.linspace(-89.5, 89.5, 360)
        w = np.cos(np.radians(L)) * (np.ones(360) if F.storm_lat is None else np.interp(L, *np.array(F.storm_lat, float).T)); cdf = np.cumsum(w) / w.sum()
        for _ in range(n):
            u = g.uniform(size=6); la = np.interp(u[0], cdf, L); r = F.storm_r[0] * (F.storm_r[1] / F.storm_r[0])**(u[2]**1.6)
            sign = 1. if u[3] > F.cyclones else -1.; out.append([(d + u[4]) * DAY, u[1] * 360, la, r, sign, .5 + u[5]])
        for lo, dlo, la, dla, rate in F.wakes:
            for _ in range(g.poisson(rate)): u = g.uniform(size=4); out.append([(d + u[0]) * DAY, lo + dlo * (2 * u[1] - 1), la + dla * (2 * u[2] - 1), F.storm_r[0] * (1 + u[3]), 1. if g.uniform() > .5 else -1., .8 + .5 * u[3]])
    o = np.array(out).reshape(-1, 6); return o[(o[:, 0] >= t0) & (o[:, 0] < t1)]

class Solver:
    def __init__(s, F):
        s.F = F; ny = F.ny; s.dl = np.pi / ny; s.lat = -np.pi / 2 + (np.arange(ny) + .5) * s.dl; s.f = 2 * F.spin * np.sin(s.lat); s.beta = 2 * F.spin * np.cos(s.lat) / F.R
        S = np.sin(s.lat)**2; s.k2 = (S + .025) / (S + .15) / F.Ld**2;                    # Ld level outside the tropics, wider at the equator
        s.Ld = 1 / np.sqrt(s.k2)
        u = np.interp(np.degrees(s.lat), F.jets[:, 0], F.jets[:, 1]); w = F.smooth / np.degrees(s.dl); k = np.exp(-.5 * (np.arange(-int(4 * w), int(4 * w) + 1) / w)**2); k /= k.sum()
        s.u = np.convolve(np.pad(u, len(k) // 2, mode='edge'), k, 'valid') * np.minimum(1, np.cos(s.lat) / np.cos(np.radians(86)))
        s.psid = -np.concatenate([[0], np.cumsum(.5 * (s.u[1:] + s.u[:-1]))]) * s.dl * F.R; s.psid -= np.average(s.psid, weights=np.cos(s.lat))
        c = np.cos(s.lat); cn = np.cos(s.lat + .5 * s.dl); cn[-1] = 0; g = np.append(np.diff(s.psid), 0) * cn; s.zeta = (g - np.append(0, g[:-1])) / (c * s.dl**2 * F.R**2)
        s.q0 = s.zeta + s.f; s.q = np.repeat(s.q0[:, None], 2 * ny, 1); s.t = 0.; s.V = None
        f45 = 2 * F.spin * np.sin(np.pi / 4); s.f45 = f45; rows = []
        for lo, la, a, st, v, sh in F.vortices:
            Ld = np.interp(np.radians(la), s.lat, s.Ld); amp = 2.1 * v / min(Ld, a) * (1 + .3 * min(Ld, a) / max(Ld, a)); rows.append([*unit(lo, la), a / F.R, st, -np.sign(la) * amp, sh])
        if rows: stamp(s.q, s.lat, s.dl, np.array(rows))
        g = np.random.default_rng(F.seed); s.held = np.array([k for k, v in enumerate(F.vortices) if v[2] > 1.4e6 or abs(v[1]) > 80], int); s.vrows = np.array(rows).reshape(-1, 7); s.births = storm_rows(F, -DAY * F.storm_life * 3, DAY * (F.spinup + F.keep + 1), F.seed)
    def psi(s):
        F = s.q - (s.f + s.psid * s.k2)[:, None]; return irfft(invert_modes(rfft(F, axis=1, workers=4), s.lat, s.dl, s.k2, s.F.R), 2 * s.F.ny, axis=1, workers=4)
    def step(s):
        F = s.F; dt = F.dt; p = s.psi(); V = velocity(pad(p), s.lat, s.dl, F.R); M = V if s.V is None else 1.5 * V - .5 * s.V; s.V = V
        q = advect(pad(s.q), M.astype(np.float32), s.lat, s.dl, dt, F.R); m = q.mean(1); e = q - m[:, None]
        q = e * (1 - dt / (F.drag * DAY)) + (m + (s.q0 - m) * dt / (F.pull * DAY))[:, None]
        life = F.storm_life * DAY; B = s.births[(s.births[:, 0] <= s.t) & (s.births[:, 0] > s.t - life)]
        if len(B):
            u = np.interp(np.radians(B[:, 2]), s.lat, s.u); lo = B[:, 1] + np.degrees(u * (s.t - B[:, 0]) / (F.R * np.cos(np.radians(B[:, 2])))); P = unit(lo, B[:, 2]).T
            amp = -np.sign(B[:, 2]) * B[:, 4] * B[:, 5] * F.storm_q * s.f45 * dt / life * np.minimum(1, np.abs(np.sin(np.radians(B[:, 2]))) / .3)
            stamp(q, s.lat, s.dl, np.stack([*P.T, B[:, 3] / F.R, np.ones(len(B)) * 1.3, amp, np.full(len(B), .12)], 1))
        if F.hold and len(s.held):
            r = s.vrows[s.held].copy(); lo = np.degrees(np.arctan2(r[:, 1], r[:, 0])) + drift(F, s.held, s.t); la = np.degrees(np.arcsin(r[:, 2])); r[:, :3] = unit(lo, la).T; nudge(q, s.lat, s.dl, r, s.q0, dt / (F.hold * DAY))
        s.q = q; s.t += dt; return p

def run(F, every=1, verbose=True):
    """Stored frames of psi: dict(psi [n, ny, 2 ny] float32 at half size, t, births, ...). Cached by content."""
    key = hashlib.sha1(repr((F, np.asarray(F.jets).tolist(), 7)).encode()).hexdigest()[:12]; fn = f'{CACHE}/{F.name}-{key}.npz'
    if not os.path.exists(fn):
        import time; t0 = time.time(); s = Solver(F); out = []; ts = []; n0 = int(F.spinup * DAY / F.dt); n = int((F.spinup + F.keep) * DAY / F.dt)
        for i in range(n + 1):
            t = s.t; p = s.step()
            if i >= n0 and (i - n0) % every == 0:
                h = F.ny // 2 if F.ny > 600 else F.ny; k = F.ny // h; out.append(p.reshape(h, k, 2 * h, k).mean((1, 3)).astype(np.float32)); ts.append(t)
            if verbose and i % 200 == 0:
                u = -np.gradient(p, s.dl, axis=0) / F.R; print(f'{F.name} day {t / DAY:.1f} u {u.min():.0f} {u.max():.0f} eddy {np.sqrt(np.mean((u - u.mean(1, keepdims=True))**2)):.1f} m/s  {time.time() - t0:.0f} s', flush=True)
        np.savez(fn[:-4] + '.tmp.npz', psi=np.array(out), t=np.array(ts), births=s.births, u=s.u, lat=s.lat, k2=s.k2, R=F.R, q=s.q.astype(np.float32), psid=s.psid); os.replace(fn[:-4] + '.tmp.npz', fn)
    z = np.load(fn); return {k: (float(z[k]) if z[k].ndim == 0 else z[k]) for k in z.files}
