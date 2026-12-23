"""Weather as a function of (place, time, seed). No history is stored: every call works from the clock alone.

A parcel now at x was elsewhere some time ago. We trace it back along a wind that is a curl on the sphere, so air
neither piles up nor thins out, and read slow properties (latitude band, moisture, dye) and noise at the origin.
 - Zonal fields use one fixed window W: each instant asks "where was this air W ago". Smooth in time, never resets.
 - Noise uses two overlapping generations with new seeds, weights sin and cos, so its variance never changes.
APPROXIMATE everywhere: a kinematic picture of weather, not a solution of the equations of motion."""
import numpy as np
from numba import njit, prange

DAY = 86400.

# ------------------------------------------------------------------- noise
@njit(cache=True, inline='always')
def _hash(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 1440662683 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 15)) * 2246822519) & 0xffffffff; h = ((h ^ (h >> 13)) * 3266489917) & 0xffffffff
    return h ^ (h >> 16)

_G = np.array([[1, 1, 0], [-1, 1, 0], [1, -1, 0], [-1, -1, 0], [1, 0, 1], [-1, 0, 1], [1, 0, -1], [-1, 0, -1], [0, 1, 1], [0, -1, 1], [0, 1, -1], [0, -1, -1]], float)

@njit(cache=True, fastmath=True)
def noise(x, y, z, s):
    """Gradient noise, zero mean, variance about 1."""
    fi, fj, fk = np.floor(x), np.floor(y), np.floor(z); i, j, k = int(fi), int(fj), int(fk); x -= fi; y -= fj; z -= fk
    u = x * x * x * (x * (x * 6 - 15) + 10); v = y * y * y * (y * (y * 6 - 15) + 10); w = z * z * z * (z * (z * 6 - 15) + 10); r = 0.
    for a in range(2):
        for b in range(2):
            for c in range(2):
                g = _hash(i + a, j + b, k + c, s) % 12
                r += (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w) * (_G[g, 0] * (x - a) + _G[g, 1] * (y - b) + _G[g, 2] * (z - c))
    return r * 3.75

@njit(cache=True, fastmath=True)
def dnoise(x, y, z, s):
    """The same noise with its gradient."""
    fi, fj, fk = np.floor(x), np.floor(y), np.floor(z); i, j, k = int(fi), int(fj), int(fk); x -= fi; y -= fj; z -= fk
    u = x * x * x * (x * (x * 6 - 15) + 10); v = y * y * y * (y * (y * 6 - 15) + 10); w = z * z * z * (z * (z * 6 - 15) + 10)
    du = 30 * x * x * (x * (x - 2) + 1); dv = 30 * y * y * (y * (y - 2) + 1); dw = 30 * z * z * (z * (z - 2) + 1); n = gx = gy = gz = 0.
    for a in range(2):
        A = u if a else 1 - u; dA = du if a else -du
        for b in range(2):
            B = v if b else 1 - v; dB = dv if b else -dv
            for c in range(2):
                C = w if c else 1 - w; dC = dw if c else -dw; g = _hash(i + a, j + b, k + c, s) % 12
                q = _G[g, 0] * (x - a) + _G[g, 1] * (y - b) + _G[g, 2] * (z - c); t = A * B * C
                n += t * q; gx += t * _G[g, 0] + dA * B * C * q; gy += t * _G[g, 1] + A * dB * C * q; gz += t * _G[g, 2] + A * B * dC * q
    return n * 3.75, gx * 3.75, gy * 3.75, gz * 3.75

@njit(cache=True, fastmath=True)
def fbm(x, y, z, s, octaves, gain=.5, lac=2.03):
    """Sum of octaves scaled to unit variance whatever their number."""
    a = 1.; v = 0.; r = 0.
    for o in range(octaves):
        r += a * noise(x, y, z, s + 101 * o); v += a * a; a *= gain; x, y, z = lac * x + 17.3, lac * y - 5.1, lac * z + 9.7
    return r / np.sqrt(v)

# -------------------------------------------------------------------- wind
@njit(cache=True, fastmath=True)
def wind(px, py, pz, t, R, jet, vort, eddy, wave, seed):
    """Velocity (m/s) at a unit vector. jet: [lat rad, east m/s, eddy strength 0-1] on an even latitude grid;
    vort: rows (cx, cy, cz, radius rad, speed m/s + = anticlockwise from above, tail exponent, core stretch);
    eddy: rows (cells per radian, speed m/s, life s, drift rad/s); wave: (lat rad, width, amplitude rad, number, rad/s)."""
    lat = np.arcsin(min(max(pz, -1.), 1.)); cl = max(np.sqrt(px * px + py * py), 1e-6); ex, ey = -py / cl, px / cl
    vx = vy = vz = 0.; L = lat; mer = 0.
    if wave[2] != 0.:                                     # a standing meander: the jet follows a wavy latitude
        lon = np.arctan2(py, px); q = np.exp(-.5 * ((lat - wave[0]) / wave[1])**2); ph = wave[3] * (lon - wave[4] * t)
        L = lat - wave[2] * np.cos(ph) * q; mer = wave[2] * wave[3] * np.sin(ph) * q / cl
    f = (L - jet[0, 0]) / (jet[1, 0] - jet[0, 0]); i = min(max(int(f), 0), jet.shape[0] - 2); f -= i
    u = jet[i, 1] * (1 - f) + jet[i + 1, 1] * f; amp = jet[i, 2] * (1 - f) + jet[i + 1, 2] * f
    # north unit vector is (-pz*ey', ...) = p x e
    nx, ny, nz = -pz * ey, pz * ex, px * ey - py * ex
    vx += u * ex - u * mer * nx; vy += u * ey - u * mer * ny; vz -= u * mer * nz
    for k in range(vort.shape[0]):
        cx, cy, cz, a, V, tail = vort[k, 0], vort[k, 1], vort[k, 2], vort[k, 3], vort[k, 4], vort[k, 5]
        c = px * cx + py * cy + pz * cz
        if c < .5 or c < 1 - 98 * (a * vort[k, 6])**2: continue
        ax, ay, az = cy * pz - cz * py, cz * px - cx * pz, cx * py - cy * px     # c x p, length sin(d)
        if vort[k, 6] != 1.:                              # oval: shrink east-west offsets
            cc = max(np.sqrt(cx * cx + cy * cy), 1e-6); e = (-cy * px + cx * py) / cc; n = (pz - c * cz) / max(np.sqrt(1 - cz * cz), 1e-6); st = vort[k, 6]
            x = np.sqrt((e / st)**2 + n * n) / a
            if x > 14: continue
            g = V * (x * np.exp(.5 * (1 - x * x)) if x < 1 else x**-tail * np.exp(-.03 * x * x)); s = max(x * a, 1e-9)
            vx += g * (-n * ex + e / st**2 * nx) / s; vy += g * (-n * ey + e / st**2 * ny) / s; vz += g * (e / st**2 * nz) / s
            continue
        s = np.sqrt(ax * ax + ay * ay + az * az); x = s / a
        if x > 14 or s < 1e-9: continue
        g = V * (x * np.exp(.5 * (1 - x * x)) if x < 1 else x**-tail * np.exp(-.03 * x * x)) / s
        vx += g * ax; vy += g * ay; vz += g * az
    for k in range(eddy.shape[0]):
        fr, V, life, dr = eddy[k]; c, s = np.cos(dr * t), np.sin(dr * t); qx, qy = (c * px + s * py) * fr, (-s * px + c * py) * fr; g0 = t / life; gx = gy = gz = 0.
        for h in range(2):
            G = np.floor(g0 + .5 * h); w = np.sin(np.pi * (g0 + .5 * h - G))
            _, a, b, d = dnoise(qx, qy, pz * fr, seed + 7919 * int(G) * 2 + 7919 * h + 31 * k); gx += w * a; gy += w * b; gz += w * d
        gx, gy = c * gx - s * gy, s * gx + c * gy; q = V * amp * .55
        vx += q * (py * gz - pz * gy); vy += q * (pz * gx - px * gz); vz += q * (px * gy - py * gx)
    return vx, vy, vz

def tracks(vort, drift, times, ages):
    """Every vortex at every step: rows as in wind, moved by a turn about the pole and a poleward creep; weaker before it matured."""
    c, s = np.cos(np.outer(times, drift[:, 0])), np.sin(np.outer(times, drift[:, 0])); V = np.repeat(vort[None], len(times), 0)
    V[..., 0], V[..., 1] = c * vort[:, 0] - s * vort[:, 1], s * vort[:, 0] + c * vort[:, 1]; V[..., 2] = vort[:, 2] + np.outer(times, drift[:, 1])
    V[..., :3] /= np.linalg.norm(V[..., :3], axis=-1, keepdims=True)
    V[..., 4] *= np.maximum(0, 1 - np.maximum(ages[:, None] - drift[:, 2], 0) / np.maximum(drift[:, 3], 1.)); return V

def trace(P, t, ages, dt, R, jet, vort, drift, eddy, wave, seed):
    """Origins of parcels P[n, 3] at each of the ascending ages (s). Midpoint steps of at most dt."""
    h, stop, s = [], [], 0.
    for a in ages:
        n = max(1, int(np.ceil((a - s) / dt - 1e-9))); h += [(a - s) / n] * n; stop.append(len(h)); s = a
    h = np.array(h); mid = np.cumsum(h) - .5 * h
    return _trace(np.ascontiguousarray(P), t, h, mid, np.array(stop), R, jet, tracks(vort, drift, -mid, mid), eddy, wave, seed)

@njit(parallel=True, cache=True, fastmath=True)
def _trace(P, t, hs, mid, stop, R, jet, V, eddy, wave, seed):
    out = np.empty((P.shape[0], stop.size, 3), np.float32)
    for q in prange(P.shape[0]):
        x, y, z = P[q]; i = 0
        for a in range(stop.size):
            while i < stop[a]:
                h = hs[i]; tm = t - mid[i]; vx, vy, vz = wind(x, y, z, tm, R, jet, V[i], eddy, wave, seed); e = .5 * h / R
                xm, ym, zm = x - vx * e, y - vy * e, z - vz * e; m = 1 / np.sqrt(xm * xm + ym * ym + zm * zm)
                vx, vy, vz = wind(xm * m, ym * m, zm * m, tm, R, jet, V[i], eddy, wave, seed); e = h / R
                x -= vx * e; y -= vy * e; z -= vz * e; m = 1 / np.sqrt(x * x + y * y + z * z); x *= m; y *= m; z *= m; i += 1
            out[q, a, 0] = x; out[q, a, 1] = y; out[q, a, 2] = z
    return out

def generations(t, life):
    """The two living generations: (index, age, weight); weights squared sum to one."""
    g = t / life; out = []
    for h in range(2):
        G = np.floor(g + .5 * h); a = g + .5 * h - G; out.append((int(2 * G + h), a * life, float(np.sin(np.pi * a))))
    return out

@njit(cache=True)
def gauss_cut(c):
    """Threshold a unit Gaussian exceeds with probability c (Hastings, error below 3e-3)."""
    c = min(max(c, 1e-5), 1 - 1e-5); p = min(c, 1 - c); q = np.sqrt(-2 * np.log(p)); x = q - (2.30753 + .27061 * q) / (1 + .99229 * q + .04481 * q * q); return x if c < .5 else -x

# ------------------------------------------------------ circulation rules
def rhines_jets(radius, omega, speed):
    """Jets per hemisphere: a quarter circumference over the Rhines half-wavelength pi sqrt(U / beta), beta at 45 degrees."""
    beta = 2 * omega * np.cos(np.pi / 4) / radius; return np.pi / 2 * radius / (np.pi * np.sqrt(speed / beta)) / 1.0
def hadley_edge(radius, omega, g=9.81, H=12e3, dT=1 / 3):
    """Held-Hou width (rad) for a fractional pole-to-equator heating contrast dT, capped at the pole. Earth: 31 degrees (seen: about 30)."""
    return min(np.sqrt(5 / 3 * g * H * dT / (omega * radius)**2), np.pi / 2)

def lonlat_grid(w, h):
    lon = (np.arange(w) + .5) / w * 2 * np.pi - np.pi; lat = np.pi / 2 - (np.arange(h) + .5) / h * np.pi; Lo, La = np.meshgrid(lon, lat)
    return np.stack([np.cos(La) * np.cos(Lo), np.cos(La) * np.sin(Lo), np.sin(La)], -1).reshape(-1, 3), Lo, La
def unit(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat); return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
