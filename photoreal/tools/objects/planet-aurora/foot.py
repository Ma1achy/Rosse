"""The footprint: where electrons land, how strong and how energetic, on a flat map at 110 km. x east, y poleward, km.
An arc is a sheet of charge with plasma streaming opposite ways on its two sides. That shear rolls it up. We use Stuart's exact row of vortices
as the flow, trace each map point back through it for a limited time, and read a straight arc there. So folds and curls wind in the true sense,
rays ride with the flow, and any time can be asked for without the ones before (up to the storm clock's own closed form).
EXACT: the vortex flow, the trace (midpoint). APPROXIMATE: growth of the vortices, sum of rows, ray statistics."""
import numpy as np
from numba import njit, prange
@njit(cache=True, fastmath=True)
def _h(i, j, s):
    n = (i * 374761393 + j * 668265263 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff; return ((n ^ (n >> 15)) & 0xffffff) / 16777216.
@njit(cache=True, fastmath=True)
def n2(x, y, s):
    """Value noise -1..1, quintic."""
    i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; f = f*f*f*(f*(f*6 - 15) + 10); g = g*g*g*(g*(g*6 - 15) + 10)
    return 2 * ((_h(i, j, s)*(1 - f) + _h(i+1, j, s)*f)*(1 - g) + (_h(i, j+1, s)*(1 - f) + _h(i+1, j+1, s)*f)*g) - 1

@njit(cache=True, fastmath=True)
def gn(x, y, s):
    """Gradient noise, about -1..1, on a turned grid: no blocks."""
    x, y = .8*x - .6*y, .6*x + .8*y; i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; o = 0.
    for a in range(2):
        for b in range(2):
            th = 6.2831853 * _h(i + a, j + b, s); u, v = f - a, g - b; k = max(0., 1 - u*u) * max(0., 1 - v*v); o += k*k * (np.cos(th)*u + np.sin(th)*v)
    return 1.9 * o

# one arc: row of 14 numbers
# 0 y0 centre km, 1 half-width km, 2 peak flux mW/m^2, 3 energy keV, 4 shear speed km/s, 5 shear half-width km, 6 fold share 0-1, 7 curl share 0-1, 8 ray share 0-1, 9 age s of winding, 10 drift km/s along x, 11 seed, 12 large wander km (whole-planet strips), 13 reach of folds along x km (0 = everywhere)
@njit(cache=True, fastmath=True)
def wander(x, a, t):
    """Slow meander of an arc's centre line, km."""
    s = int(a[11]); return a[0] + (a[12] * (n2(x / 2900. + t / 9000., .5, s + 3) + .5 * n2(x / 1100., .5, s + 4) + .28 * n2(x / 480. - t / 3000., .5, s + 5)) if a[12] > 0 else 0.) + 34 * n2(x / 420. + t / 2400., .5, s) + 9 * n2(x / 130. + t / 900., .5, s + 1) + 2.2 * n2(x / 37. - t / 400., .5, s + 2)
@njit(cache=True, fastmath=True)
def flow(x, y, a, t):
    """Velocity from two rows of Stuart vortices (folds, curls) on one arc: psi = -U d ln(cosh(y/d) - e cos(k x)). Counter-clockwise seen from below in the north."""
    s = int(a[11]); q = y - wander(x, a, t); u = v = 0.
    for lev in range(2):
        d = a[5] if lev == 0 else a[5] * .2; share = a[6] if lev == 0 else a[7]
        if share <= 0 or abs(q) > 9 * d: continue
        L = d * 2 * np.pi; U = a[4] * (1. if lev == 0 else .62); mod = .5 + .5 * n2(x / (L * 2.6) - a[10] * t / (L * 2.6), .3 + t / (9. * L / U), s + 11 + lev); e = share * .82 * mod
        ph = (x - a[10] * t) / d + 2.6 * n2(x / (L * 1.7) - a[10] * t / (L * 1.7), .7, s + 21 + lev); Y = min(abs(q) / d, 30.); ch = np.cosh(Y); D = ch - e * np.cos(ph); w = np.exp(-(q / (6 * d))**2)
        u += U * np.sinh(Y) * np.sign(q) / D * w * e * 1.2; v += -U * e * np.sin(ph) / D * w
    return u, v
@njit(cache=True, fastmath=True)
def rays(s, t, seed, scale):
    """Pencil of ray strengths along the arc, mean 1: two overlapping lives of fresh noise, narrow bright peaks, spacing warped so no comb shows."""
    out = 0.; 
    for k in range(3):
        L = scale * (9., 2.4, .7)[k]; T = (14., 5., 1.8)[k]; p = 0.
        for g in range(2):
            c = t / T + .5 * g; i = int(np.floor(c)); f = c - i; u = s / L; u += .55 * n2(u / 2.7, .61 * i, seed + 90 + k) + .9 * n2(u / 9.1, .43 * i, seed + 95 + k); p += np.sin(np.pi * f) * n2(u, .37 * i, seed + 31 + 7*k + g + 2 * (i % 9973))
        out += p * (.75, .62, .42)[k]
    return np.exp(1.35 * out - .62)

@njit(cache=True, parallel=True, fastmath=True)
def _rows(a, t, h, n, X0, m):
    """What the flow needs that depends on x and time only: centre line, and per row of vortices strength and phase. One 1D table (1 km) per half step."""
    T = np.empty((2 * n + 1, m, 5), np.float32); s = int(a[11]); wide = a[13] > 0
    for k in prange(2 * n + 1):
        tt = t - .5 * h * k
        for i in range(m):
            x = X0 + i; T[k, i, 0] = wander(x, a, tt); env = np.exp(-((x + .15 * a[13]) / a[13])**2) * min(1.2, max(0., .55 + 1.5 * n2(x / 620., .5, s + 6))) if wide else 1.
            for lev in range(2):
                d = a[5] if lev == 0 else a[5] * .2; L = d * 2 * np.pi; U = a[4] * (1. if lev == 0 else .62); T[k, i, 1 + 2*lev] = env * (a[6] if lev == 0 else a[7]) * .82 * (.5 + .5 * n2(x / (L * 2.6) - a[10] * tt / (L * 2.6), .3 + tt / (9. * L / U), s + 11 + lev))
                T[k, i, 2 + 2*lev] = (8. if wide else 2.6) * n2(x / (L * 1.7) - a[10] * tt / (L * 1.7), .7, s + 21 + lev) - a[10] * tt / d
    return T
@njit(cache=True, fastmath=True)
def _vel(x, y, T, k, X0, a):
    fx = min(max(x - X0, 0.), T.shape[1] - 1.001); i = int(fx); f = fx - i; g = 1 - f; q = y - (T[k, i, 0]*g + T[k, i+1, 0]*f); u = v = 0.
    for lev in range(2):
        d = a[5] if lev == 0 else a[5] * .2; Y = abs(q) / d
        if Y > 9: continue
        e = T[k, i, 1+2*lev]*g + T[k, i+1, 1+2*lev]*f; ph = x / d + T[k, i, 2+2*lev]*g + T[k, i+1, 2+2*lev]*f; U = a[4] * (1. if lev == 0 else .62); E = np.exp(Y); ch = .5 * (E + 1/E); sh = .5 * (E - 1/E); w = U * e * np.exp(-Y*Y / 36) / (ch - e * np.cos(ph))
        u += 1.2 * w * (sh if q > 0 else -sh); v -= w * np.sin(ph)
    return u, v
@njit(cache=True, parallel=True, fastmath=True)
def back(nx, ny, x0, y0, dx, a, t):
    """Where each map point was a[9] seconds ago under one arc's flow: along-arc coordinate and distance from the arc's centre line. nan = out of reach."""
    P = np.full((ny, nx, 2), np.nan, np.float32); turn = a[4] / a[5]; n = int(min(26., max(6., a[9] * turn * 1.2))) if a[9] > 0 and (a[6] > 0 or a[7] > 0) else 0
    h = a[9] / max(n, 1); X0 = x0 - 150.; T = _rows(a, t, h, n, X0, int(nx * dx + 302)); r = (4.5 * a[5] if n else 0.) + 5 * a[1] + 3 * dx
    for j in prange(ny):
        for i in range(nx):
            x, y = x0 + i * dx, y0 + j * dx; f = x - X0; c = int(f); f -= c
            if abs(y - (T[0, c, 0]*(1-f) + T[0, c+1, 0]*f)) > r: continue
            for k in range(n):
                u, v = _vel(x, y, T, 2*k, X0, a); u, v = _vel(x - .5*h*u, y - .5*h*v, T, 2*k + 1, X0, a); x -= h*u; y -= h*v
            f = min(max(x - X0, 0.), T.shape[1] - 1.001); c = int(f); f -= c; P[j, i, 0] = x; P[j, i, 1] = y - (T[2*n, c, 0]*(1-f) + T[2*n, c+1, 0]*f)
    return P
@njit(cache=True, parallel=True, fastmath=False)
def lay(M, P, a, t, dx, k):
    """Add one traced arc to the map [ny, nx, 4] = flux, flux x log2(keV), soft flux, (diffuse untouched). Thickness is kept where the sheet is wound."""
    ny, nx = P.shape[:2]; seed = int(a[11])
    for j in prange(ny):
        for i in range(nx):
            s, q = P[j, i, 0], P[j, i, 1]
            if not (s == s): continue
            i0, i1, j0, j1 = max(i - 1, 0), min(i + 1, nx - 1), max(j - 1, 0), min(j + 1, ny - 1); qx = (P[j, i1, 1] - P[j, i0, 1]) / ((i1 - i0) * dx); qy = (P[j1, i, 1] - P[j0, i, 1]) / ((j1 - j0) * dx)
            g = (qx*qx + qy*qy)**.5
            if not (g == g): g = 1.
            q /= min(max(g, .2), 60.); s -= a[10] * t; al = .5 + .5 * n2(s / 260., t / 500., seed + 3); al = .22 + 1.05 * al * al * (1.4 + .6 * n2(s / 55., t / 90., seed + 4)); al *= 1. if a[12] <= 0 else np.exp(1.5 * n2(s / 1500., t / 2000., seed + 7) + .8 * n2(s / 480., t / 900., seed + 8) - .3)
            ray = a[8] * min(1., max(0., .62 + .9 * n2(s / 90., t / 60., seed + 5))); R = (1 - ray) + ray * rays(s, t, seed, 1.) if ray > 0 else 1.
            w = a[1] * (1 - .55 * ray) * (1 + .4 * n2(s / 30., t / 40., seed + 6)); W = (w*w + dx*dx * .5)**.5; q /= W
            if abs(q) > 5: continue
            f = a[2] * al * R * (np.exp(-q*q) if q > 0 else np.exp(-(abs(q) / 1.25)**1.6)) * w / W
            e = np.log2(a[3]) + .55 * np.log2(max(R * al, .08)) * (1 - .5 * ray); soft = ray * (.10 + .30 * _h(0, k, 5)); M[j, i, 0] += f * (1 - soft); M[j, i, 1] += f * (1 - soft) * min(max(e, -.5), 4.8); M[j, i, 2] += f * soft

@njit(cache=True, parallel=True, fastmath=True)
def broad(nx, ny, x0, y0, dx, t, dif, patch, veil, seed):
    """The unsharp part of the map: channel 2 soft red veil, channel 3 diffuse flux with black aurora and pulsating patches.
    dif: (flux, centre y, half-width, black-aurora share). patch: (flux, period s, size km, drift km/s). veil: soft red-line flux over the polar side."""
    M = np.zeros((ny, nx, 4), np.float32)
    for j in prange(ny):
        y = y0 + j * dx
        for i in range(nx):
            x = x0 + i * dx
            Y = y - 22 * gn(x / 300., t / 3000., seed + 1); q = (Y - dif[1]) / dif[2]; D = dif[0] * np.exp(-q*q) * max(.0, 1 + .45 * gn(x / 85. + t / 700., y / 22., seed + 2) + .2 * gn(x / 26. + t / 300., y / 8., seed + 3))
            if dif[3] > 0:
                b = gn(x / 60. + .4 * gn(x / 14., y / 5., seed + 5) - t / 200., y / 5.5 + 1.2 * gn(x / 45. - t / 160., y / 40., seed + 6), seed + 4); D *= 1 - dif[3] * np.exp(-(b / .07)**2) * (gn(x / 90., y / 30., seed + 7) > 0)
            if patch[0] > 0:                                                              # patches keep their shape and drift; each blinks to its own clock
                L = patch[2]; X = x - patch[3] * t; X, YY = X + .35 * L * gn(X / (.6*L), y / (.6*L), seed + 8), y + .35 * L * gn(X / (.6*L), y / (.6*L), seed + 9); ci, cj = int(np.floor(X / L)), int(np.floor(YY / L)); best = 9.; bi = bj = 0; sec = 9.
                for u in range(ci - 1, ci + 2):
                    for v in range(cj - 1, cj + 2):
                        dd = ((X / L - u - _h(u, v, seed + 12))**2 + (YY / L - v - _h(u, v, seed + 13))**2)
                        if dd < best: sec = best; best = dd; bi, bj = u, v
                        elif dd < sec: sec = dd
                P = patch[1] * (.6 + 1.1 * _h(bi, bj, seed + 14)); c = t / P + _h(bi, bj, seed + 15); c -= np.floor(c); on = min(1., max(0., min(c / .1, (.55 - c) / .12))); edge = sec**.5 - best**.5; m = min(1., max(0., edge / .55 - .25)); m = m*m*(3 - 2*m)
                D += patch[0] * m * (.18 + .82 * on) * (.35 + _h(bi, bj, seed + 16)) * np.exp(-((y - dif[1]) / (1.6 * dif[2]))**2) * (1 + .25 * gn(X / 9., YY / 9., seed + 17))
            V = veil * (1 + .5 * gn(x / 170., y / 60. + t / 2000., seed + 18)) / (1 + np.exp(-(y - dif[1]) / 25.)) if veil > 0 else 0.
            M[j, i, 2] = V; M[j, i, 3] = D
    return M

def fill(nx, ny, x0, y0, dx, arcs, t, dif, patch, veil, seed, smooth=True):
    dif, off = np.asarray(dif, float), np.zeros(4)
    M = broad(nx, ny, x0, y0, dx, t, dif, off, float(veil), seed) if smooth else np.zeros((ny, nx, 4), np.float32)
    if patch[0] > 0:                                                                      # pulsating patches: hard electrons (25 keV), so a thin low layer with crisp edges
        P = broad(nx, ny, x0, y0, dx, t, np.array([0., dif[1], dif[2], 0.]), np.asarray(patch, float), 0., seed)[..., 3]; M[..., 0] += P; M[..., 1] += P * 4.64
    for k, a in enumerate(arcs): lay(M, back(nx, ny, x0, y0, dx, a, t), a, t, dx, k)
    return M

def storm_arcs(phase, seed=1, y0=0., n=5):
    """Arc table from the storm clock (`wind.substorm`): quiet arcs move equatorward in growth, the lowest brightens, folds and spreads poleward."""
    rng = np.random.default_rng([seed, 3]); p = phase; A = []
    for k in range(n):
        young = k == 0; y = y0 + k * rng.uniform(28, 55) - 40 * p['growth'] * (1 - .4 * k / n) + p['expand'] * (30 + 95 * k * rng.uniform(.5, 1)); b = p['bright']
        flux = (17. if young else rng.uniform(1.5, 6)) * (1 + b * (12 if young else rng.uniform(5, 16))) * (1 - .85 * p['end']); act = p['fold'] * (1. if young else rng.uniform(.4, 1))
        A.append([y, rng.uniform(5., 9.) * (1 - .82 * b), flux, 4. + 13 * b * rng.uniform(.6, 1), .35 + 3.0 * act, rng.uniform(5, 9) * (1 + .9 * act), act * .95, min(1., .15 + act), min(.95, .12 + .85 * b), min(max(p['minutes'], 0) * 60, 1.) * (18 + 34 * act), rng.uniform(-.5, .5) - 1.4 * act, seed * 100 + k * 13, 0., 0.])
    return np.array(A, float)
