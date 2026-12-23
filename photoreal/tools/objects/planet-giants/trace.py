"""Where did this air come from, and what happened to it on the way?

Points are carried back through stored streamfunctions, plus seeded eddies below the stored grid. On the way each point
gathers a fading memory of its surroundings:  dye = sum of source(X(age)) exp(-age / memory). That is the exact solution
for a dye carried by the flow and slowly renewed by its source, so there is no smearing at any magnification.
EXACT for the given flow up to the time step; the eddies below the grid are APPROXIMATE."""
import os, sys
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
from weather import noise, dnoise, fbm, generations
from flow import pad, unit, DAY

@njit(cache=True, fastmath=True, inline='always')
def _w(t): return ((-.5 * t + 1.) * t - .5) * t, (1.5 * t - 2.5) * t * t + 1., ((-1.5 * t + 2.) * t + .5) * t, (.5 * t - .5) * t * t
@njit(cache=True, fastmath=True, inline='always')
def _d(t): return (-1.5 * t + 2.) * t - .5, (4.5 * t - 5.) * t, (-4.5 * t + 4.) * t + .5, (1.5 * t - 1.) * t

@njit(cache=True, fastmath=True)
def sample(A, g, f):
    """Bilinear, padded by 2."""
    I, J = int(g), int(f); g -= I; f -= J; return (1 - f) * ((1 - g) * A[J, I] + g * A[J, I + 1]) + f * ((1 - g) * A[J + 1, I] + g * A[J + 1, I + 1])

@njit(cache=True, fastmath=True)
def vel(x, y, z, psi, dl, R, waves, t, eddy, amp, seed, fade):
    lon = np.arctan2(y, x) % (2 * np.pi); lat = np.arcsin(min(max(z, -1.), 1.)); cl = max(np.sqrt(x * x + y * y), 2e-3)
    g = lon / dl + 1.5; f = (lat + np.pi / 2) / dl + 1.5; I, J = int(g), int(f); a = _w(g - I); b = _w(f - J); da = _d(g - I); db = _d(f - J); px = py = 0.
    for m in range(4):
        s = d = 0.
        for k in range(4): v = psi[J - 1 + m, I - 1 + k]; s += a[k] * v; d += da[k] * v
        px += b[m] * d; py += db[m] * s
    px /= dl; py /= dl
    for k in range(waves.shape[0]):
        L, wd, A, n, c = waves[k]; e = (lat - L) / wd
        if abs(e) < 4: q = A * np.exp(-.5 * e * e); ph = n * (lon - c * t); px += -n * q * np.sin(ph); py += -e / wd * q * np.cos(ph)
    u, v = -py / R, px / (R * cl); ex, ey = -y / cl, x / cl; vx = u * ex - v * z * ex * 0 - v * z * x / cl; vy = u * ey - v * z * y / cl; vz = v * cl
    for k in range(eddy.shape[0]):
        fr, V, life = eddy[k]; g0 = t / life; gx = gy = gz = 0.
        for h in range(2):
            G = np.floor(g0 + .5 * h); w = fade[k] * np.sin(np.pi * (g0 + .5 * h - G)); _, p, q, r = dnoise(x * fr, y * fr, z * fr, seed + 7919 * (2 * int(G) + h) + 31 * k); gx += w * p; gy += w * q; gz += w * r
        s = V * amp * .55; vx += s * (y * gz - z * gy); vy += s * (z * gx - x * gz); vz += s * (x * gy - y * gx)
    return vx, vy, vz, lat, lon

@njit(parallel=True, cache=True, fastmath=True)
def _trace(P, t, n, stops, psi, src, t0, dtf, table, dlt, R, dl, waves, wsrc, eddy, mem, seed):
    """table[lat] = (cloud, dye, eddy strength); src[frame] = (fresh storm cloud, turning). Returns dyes[n, 6], origins."""
    N = P.shape[0]; out = np.zeros((N, 6), np.float32); X = np.empty((N, stops.size, 3), np.float32); h = dtf
    for q in prange(N):
        x, y, z = P[q]; wsum = 0.; a = 0; fade = np.empty(eddy.shape[0])
        for i in range(n):
            for k in range(eddy.shape[0]): fade[k] = np.exp(-((i + .5) * h / (1.2 * eddy[k, 2]))**2)          # small eddies fold only recent history
            tm = t - (i + .5) * h; fr = (tm - t0) / dtf; k = min(max(int(np.floor(fr + .5)), 0), psi.shape[0] - 1)
            f = (np.arcsin(min(max(z, -1.), 1.)) + np.pi / 2) / dlt; J = min(int(f), table.shape[0] - 2); f -= J; am = table[J, 2] * (1 - f) + table[J + 1, 2] * f
            vx, vy, vz, lat, lon = vel(x, y, z, psi[k], dl, R, waves, tm, eddy, am, seed, fade); e = .5 * h / R
            a1, b1, c1 = x - vx * e, y - vy * e, z - vz * e; m = 1 / np.sqrt(a1 * a1 + b1 * b1 + c1 * c1)
            vx, vy, vz, lat, lon = vel(a1 * m, b1 * m, c1 * m, psi[k], dl, R, waves, tm, eddy, am, seed, fade)
            f = (lat + np.pi / 2) / dlt; J = min(int(f), table.shape[0] - 2); f -= J; w = np.exp(-(i + .5) * h / mem[0]); w2 = np.exp(-(i + .5) * h / mem[1])
            clear = 0.
            for v in range(waves.shape[0]):
                if wsrc[v] != 0.: g = (lat - waves[v, 0] - .1 * waves[v, 1]) / (.62 * waves[v, 1]); lc = lon - waves[v, 4] * tm; clear += wsrc[v] * np.exp(-.5 * g * g) * max(0., np.cos(waves[v, 3] * lc))**3 * max(0., .62 + .38 * np.sin(3 * lc + 1.) + .3 * np.sin(4 * lc + 4.))
            g = lon / dl + 1.5; ff = (lat + np.pi / 2) / dl + 1.5
            out[q, 0] += w * (table[J, 0] * (1 - f) + table[J + 1, 0] * f); out[q, 1] += w * (table[J, 1] * (1 - f) + table[J + 1, 1] * f)
            fresh = sample(src[k, 0], g, ff); turn = sample(src[k, 1], g, ff)
            out[q, 2] += w2 * fresh; out[q, 3] += w2 * turn; out[q, 4] += w2 * clear; wsum += w
            if i == 0: out[q, 5] = turn
            e = h / R; x -= vx * e; y -= vy * e; z -= vz * e; m = 1 / np.sqrt(x * x + y * y + z * z); x *= m; y *= m; z *= m
            while a < stops.size and stops[a] == i + 1: X[q, a, 0] = x; X[q, a, 1] = y; X[q, a, 2] = z; a += 1
        s2 = mem[1] / h * (1 - np.exp(-n * h / mem[1])); out[q, 0] /= wsum; out[q, 1] /= wsum; out[q, 2] /= s2; out[q, 3] /= s2; out[q, 4] /= s2
    return out, X

@njit(cache=True)
def _spots(F, dl, rows):
    ny, nx = F.shape
    for r in rows:
        cx, cy, cz, a, A = r; J0 = int((np.arcsin(cz) - 3 * a + np.pi / 2) / dl); J1 = int((np.arcsin(cz) + 3 * a + np.pi / 2) / dl) + 1
        for j in range(max(J0, 0), min(J1, ny)):
            la = -np.pi / 2 + (j + .5) * dl; c = np.cos(la)
            for i in range(nx):
                lo = (i + .5) * dl; d = 2 - 2 * (c * np.cos(lo) * cx + c * np.sin(lo) * cy + np.sin(la) * cz)
                if d < 9 * a * a: F[j, i] += A * np.exp(-d / (a * a))

def sources(run, F, plume=.5):
    """Per stored frame: fresh storm cloud, and turning over f45 (+ anticyclonic). Padded."""
    psi = run['psi']; n, ny, nx = psi.shape; dl = np.pi / ny; lat = -np.pi / 2 + (np.arange(ny) + .5) * dl; out = np.zeros((n, 2, ny + 4, nx + 4), np.float32); B = run['births']; f45 = 2 * F.spin * np.sin(np.pi / 4)
    c = np.cos(lat)[:, None]; cn = np.cos(lat + .5 * dl)[:, None]; cs = np.cos(lat - .5 * dl)[:, None]; life = F.storm_life * DAY; ul = np.linspace(-np.pi / 2, np.pi / 2, len(run['u']))
    for k in range(n):
        p = run['psi'][k]; q = pad(p, 1); z = ((np.roll(p, 1, 1) + np.roll(p, -1, 1) - 2 * p) / np.maximum(c, .03)**2 + (cn * (q[2:, 1:-1] - p) - cs * (p - q[:-2, 1:-1])) / c) / (dl * R_(F))**2
        z = z - z.mean(1, keepdims=True); turn = np.clip(-z * np.sign(lat)[:, None] / f45, -1.5, 1.5); t = run['t'][k]
        b = B[(B[:, 0] <= t) & (B[:, 0] > t - life)]; G = np.zeros((ny, nx), np.float32)
        if len(b):
            u = np.interp(np.radians(b[:, 2]), ul, run['u']); lo = b[:, 1] + np.degrees(u * (t - b[:, 0]) / (F.R * np.cos(np.radians(b[:, 2])))); P = unit(lo, b[:, 2]).T
            _spots(G, dl, np.stack([*P.T, plume * b[:, 3] / F.R, np.sin(np.pi * (t - b[:, 0]) / life) * b[:, 5]], 1))
        out[k, 0] = pad(G); out[k, 1] = pad(turn.astype(np.float32))
    return out
def R_(F): return F.R

class Weather:
    """Stored flow of one planet, ready to be asked for any point and time inside its kept window."""
    def __init__(s, F, table, waves=(), wave_clear=(), eddies=(), memory=(4., 1.2), window=8.):
        import flow; s.F = F; r = flow.run(F); s.run = r; s.psi = np.stack([pad(p) for p in r['psi']]).astype(np.float32); s.src = sources(r, F); s.dl = np.pi / r['psi'].shape[1]; s.window = window
        L = np.linspace(-90, 90, 1441); T = np.array(table, float); s.table = np.stack([np.interp(L, T[:, 0], T[:, i]) for i in (1, 2, 3)], 1); s.dlt = np.pi / 1440
        s.waves = np.array(waves, float).reshape(-1, 5); s.wsrc = np.array(list(wave_clear) or [0.] * len(s.waves), float); s.eddies = [(F.R / a, v, l * DAY) for a, v, l in eddies]; s.mem = np.array(memory) * DAY; s.t0 = r['t'][0]; s.dtf = r['t'][1] - r['t'][0]; s.t1 = r['t'][-1]
    def __call__(s, P, t=None, px_km=80., lives=(6., 2.5, .8), scale=1.):
        """P unit vectors. Returns dict: cloud, dye, fresh, turn, clear, now, and noise at three scales."""
        t = s.t1 if t is None else t; n = int(s.window * DAY / s.dtf); assert t - n * s.dtf >= s.t0 - 1, 'time outside the stored window'
        E = np.array([e for e in s.eddies if s.F.R / e[0] / 1e3 > 1.5 * px_km] or np.zeros((0, 3))).reshape(-1, 3); gens = [generations(t, l * DAY) for l in lives]
        st = [max(1, min(n, int(round(g[1] / s.dtf)))) for G in gens for g in G]; stops = np.unique(st)
        d, X = _trace(np.ascontiguousarray(P, np.float64), t, n, stops, s.psi, s.src, s.t0, s.dtf, s.table, s.dlt, s.F.R, s.dl, s.waves, s.wsrc, E, s.mem, s.F.seed)
        out = dict(zip(('cloud', 'dye', 'fresh', 'turn', 'clear', 'now'), d.T)); i = 0; out['n'] = []
        for k, (G, size) in enumerate(zip(gens, (4.5e6, 1.6e6, 5e5))):
            size = size * scale; v = 0; oc = int(np.clip(np.log2(size / 1e3 / px_km), 1, 7))
            for g in G: v = v + g[2] * _noise(X[:, np.searchsorted(stops, st[i])], s.F.R / size, s.F.seed + 5003 * g[0] + 97 * k, oc, (.62, .55, .5)[k]); i += 1
            out['n'].append(v)
        return out
@njit(parallel=True, cache=True, fastmath=True)
def _noise(X, fr, seed, oc, gain):
    o = np.empty(X.shape[0], np.float32)
    for q in prange(X.shape[0]): o[q] = fbm(X[q, 0] * fr, X[q, 1] * fr, X[q, 2] * fr * 1.5, seed, oc, gain)
    return o
