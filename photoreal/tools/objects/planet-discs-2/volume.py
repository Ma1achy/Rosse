"""Three-dimensional dust of one system on one log-spherical grid centred on the star, from the sublimation front to the parent cloud.

Fields per cell (float32): small grains, few-micron grains (g/cm2 per au), and their columns to the star (g/cm2).
A log-spherical grid is used because every shadow then runs along one axis: the column table is one running sum.
Causes, in the order they are added: flow map (gaps, wakes, vortices, arms: flow.py), tilt and break, corrugation of the midplane,
turbulent lumps sheared for a limited time, heated upper layers, dusty wind, streamers on free-fall paths, ragged envelope with a
cut-out cavity, parent cloud. EXACT: columns, free-fall paths. APPROXIMATE: lump statistics, wind, cloud.
"""
import math
import numpy as np
from numba import njit, prange

NR, NT, NF = 900, 192, 768
LATK = 0.42                                                       # latitude map: lat = pi/2 (k u + (1-k) u^3), finer near the disc


@njit(cache=True, inline='always')
def hsh(i, j, k, s):
    x = (i * 1664525 + 1013904223) & 0xFFFFFFFF; y = (j * 1664525 + 1013904223) & 0xFFFFFFFF; z = ((k + s * 7919) * 1664525 + 1013904223) & 0xFFFFFFFF
    x = (x + y * z) & 0xFFFFFFFF; y = (y + z * x) & 0xFFFFFFFF; z = (z + x * y) & 0xFFFFFFFF
    x ^= x >> 16; y ^= y >> 16; z ^= z >> 16
    return (x + y * z) & 0xFFFFFFFF


@njit(cache=True, inline='always')
def grad(h, a, b, c):
    h &= 15; u = a if h < 8 else b; v = b if h < 4 else (a if h == 12 or h == 14 else c)
    return (u if h & 1 == 0 else -u) + (v if h & 2 == 0 else -v)


@njit(cache=True, fastmath=True)
def gnoise(u, v, w, wrap, s):
    """Gradient noise, periodic in v over `wrap` cells (0: not periodic). Mean 0, about +-0.7."""
    i, j, k = math.floor(u), math.floor(v), math.floor(w); a, b, c = u - i, v - j, w - k; i, j, k = int(i), int(j), int(k)
    fa = a*a*a*(a*(a*6 - 15) + 10); fb = b*b*b*(b*(b*6 - 15) + 10); fc = c*c*c*(c*(c*6 - 15) + 10)
    j1 = j + 1
    if wrap > 0: j %= wrap; j1 %= wrap
    o = 0.0
    for q in range(2):
        cc = c - q; wc = fc if q else 1 - fc; kk = k + q
        o += wc * ((1 - fa) * ((1 - fb) * grad(hsh(i, j, kk, s), a, b, cc) + fb * grad(hsh(i, j1, kk, s), a, b - 1, cc))
                   + fa * ((1 - fb) * grad(hsh(i + 1, j, kk, s), a - 1, b, cc) + fb * grad(hsh(i + 1, j1, kk, s), a - 1, b - 1, cc)))
    return o


@njit(cache=True, fastmath=True)
def lumps(lr, phi, zeta, h, t, o0, o1, seed):
    """Turbulent lumps in a shearing disc, octaves o0..o1-1. Bands in ln r carry patches that are born round, sheared by the true
    rotation for 2.6 radians of orbit, then replaced: two bands and two ages overlap, so nothing winds up and nothing pops.
    t in units where Omega(r=1 au) = 1. Variance about 0.1 for a full sum."""
    D = 0.45; b = lr / D; ib = math.floor(b); LIFE = 2.6; out = 0.0; w2 = 0.0
    for q in range(2):
        B = ib + q; wb = 1 - abs(b - B)
        om = math.exp(-1.5 * B * D); s = t * om / LIFE + (hsh(int(B), 77, 3, seed) % 1000) / 1000.0
        for p in range(2):
            x = s + 0.5 * p; n = math.floor(x); age = (x - n); wp = 1 - abs(2 * age - 1); w = wb * wp
            if w < 1e-3: continue
            f = phi - math.exp(-1.5 * lr) / om * (age - 0.35) * LIFE                 # where this gas was when the patch was round
            amp, k, m, a = 1.0, 0.75 / h, max(int(1.6 / h), 3), 0.0; sd = seed + 31 * int(B) + 17 * (int(n) * 2 + p) + 5
            for o in range(o1):
                if o >= o0: a += amp * gnoise(lr * k + 3.7 * o, f / (2 * math.pi) * m + 0.31 * o, zeta * 0.55 * (1 << o) + 9.1 * o, m, sd + o)
                amp *= 0.72; k *= 2; m *= 2
            out += w * a; w2 += w * w
    return out / math.sqrt(w2)


@njit(cache=True, fastmath=True)
def fbm(x, y, z, o0, o1, s):
    a = 0.0; amp = 1.0; f = 1.0
    for o in range(o1):
        if o >= o0: a += amp * gnoise(x * f + 5.2 * o, y * f + 1.3 * o, z * f + 7.7 * o, 0, s + o)
        amp *= 0.58; f *= 2.03
    return a


@njit(cache=True, inline='always')
def lat_of(j, nt):
    u = 2 * (j + 0.5) / nt - 1; return math.pi / 2 * (LATK * u + (1 - LATK) * u * u * u)


@njit(cache=True, fastmath=True)
def u_of(lat):
    """Inverse of the latitude map: Cardano for k u + (1-k) u^3 = y."""
    y = lat / (math.pi / 2); p = LATK / (1 - LATK); q = y / (1 - LATK); d = math.sqrt(q * q / 4 + p * p * p / 27)
    a = q / 2 + d; b = q / 2 - d
    return (a**(1 / 3) if a > 0 else -(-a)**(1 / 3)) + (b**(1 / 3) if b > 0 else -(-b)**(1 / 3))


_UT = np.array([u_of((i / 2048 - 1) * math.pi / 2) for i in range(4097)])


@njit(cache=True, fastmath=True)
def u_fast(lat):
    a = (lat / (math.pi / 2) + 1) * 2048; i = min(max(int(a), 0), 4095); return _UT[i] + (a - i) * (_UT[i + 1] - _UT[i])


# Parameters, one flat array (this is the record a shader would read).
NAMES = ('sig_s sig_m rs gam rd rin h100 flare rmap contrast turb corr wind rbreak tiltin tiltnode warp env cavw cavp cloud edgew seed time '
         'hm_ratio tau_in hin inner_rag inner_tilt inner_node env_rag halo gapmin rot tail fallr').split()
ID = {n: i for i, n in enumerate(NAMES)}
(SIG_S, SIG_M, RS, GAM, RD, RIN, H100, FLARE, RMAP, CONTRAST, TURB, CORR, WIND, RBREAK, TILTIN, TILTNODE, WARP, ENV, CAVW, CAVP, CLOUD, EDGEW, SEED, TIME,
 HM, TAU_IN, HIN, INRAG, INTILT, INNODE, ENVRAG, HALO, GAPMIN, ROT, TAIL, FALLR) = range(len(NAMES))


@njit(cache=True, fastmath=True)
def map_at(M, lr, phi):
    """Bilinear read of a flow map [ln r, phi]; rows span ln 0.2 .. ln 5."""
    n, m = M.shape; a = (lr + 1.6094379) / 3.2188758 * n - 0.5; f = (phi / (2 * math.pi)) % 1.0 * m - 0.5
    if a <= 0 or a >= n - 1: return 1.0
    i = int(a); j = int(math.floor(f)); a -= i; f -= j; j0 = j % m; j1 = (j + 1) % m
    return (1 - a) * ((1 - f) * M[i, j0] + f * M[i, j1]) + a * ((1 - f) * M[i + 1, j0] + f * M[i + 1, j1])


@njit(cache=True, fastmath=True)
def tilted(P, r, x, y, z):
    """Turn a point into the local disc frame: an inner part broken off at RBREAK, and a slow warp outside."""
    a = 0.0
    if P[RBREAK] > 0: a = P[TILTIN] / (1 + math.exp((r / P[RBREAK] - 1) / 0.05))
    a += P[WARP] * math.log(max(r / P[RS], 1.0)); n = P[TILTNODE]
    if abs(a) < 1e-4: return x, y, z
    c, s = math.cos(n), math.sin(n); u, v = x * c + y * s, -x * s + y * c; ca, sa = math.cos(a), math.sin(a)
    v, z = v * ca + z * sa, -v * sa + z * ca
    return u * c - v * s, u * s + v * c, z


@njit(cache=True, fastmath=True)
def disc_at(P, M, HT, x, y, z, r, o0, o1):
    """(small, medium) of the disc itself at a point, g/cm2 per au."""
    x, y, z = tilted(P, r, x, y, z); R = math.sqrt(x*x + y*y) + 1e-9
    if R < P[RIN] * 0.9 or R > P[RD] * 7: return 0.0, 0.0
    h = P[H100] * (R / 100)**P[FLARE] / 100 ; H = h * R; ze = z / H
    if abs(ze) > 11: return 0.0, 0.0
    phi = math.atan2(y, x); lr = math.log(R); lm = lr - math.log(P[RMAP]); ph = phi - P[ROT]; sd = int(P[SEED])
    # High above the midplane waves push gas to and fro by a share of its height, so rings lean and blur and never stand as pillars.
    hi = min(abs(ze) / 4.5, 1.0); sh = 0.0
    if hi > 0.1: sh = h * abs(ze) * (0.14 + 0.26 * gnoise(lr / (2.2 * h), phi / (2 * math.pi) * 6 + lr * 1.5, ze * 0.35, 6, sd + 60))
    q = map_at(M, lm - sh, ph) if P[CONTRAST] > 0 else 1.0
    q = max(q, P[GAPMIN])**(P[CONTRAST] * (1 - 0.35 * hi * hi))
    if HT.shape[0] > 1: ze /= math.sqrt(min(max(map_at(HT, lm, ph), 0.6), 3.0))
    # The outer edge is torn, not ruled.
    e = gnoise(lr * 3.1, ph / (2 * math.pi) * 5 + lr * 2, 0.0, 5, sd + 900) + 0.5 * gnoise(lr * 7.1, ph / (2 * math.pi) * 14 + lr * 5, 0.0, 14, sd + 901)
    X = R / P[RD] * (1 + P[EDGEW] * e)
    s = (R / P[RS])**-P[GAM] * math.exp(-X**1.5) + P[HALO] * (R / P[RS])**-2.2 * math.exp(-(R / (P[RD] * 3))**2)
    s *= q / (1 + math.exp(-(R / P[RIN] - 1.25) / 0.09))
    if s < 1e-9: return 0.0, 0.0
    # Corrugation: the midplane itself moves up and down in rings that break into arcs.
    # Slow swells of the layer's height, a few round the disc: they make one side of the surface stand taller and shade what lies behind.
    ze /= 1 + P[CORR] * 0.9 * (gnoise(lr * 1.6, ph / (2 * math.pi) * 3 + lr * 1.2, 0.5, 3, sd + 50) + 0.6 * gnoise(lr * 4.1, ph / (2 * math.pi) * 8 + lr * 3.5, ze * 0.15, 8, sd + 51))
    ze -= P[CORR] * (gnoise(lr / (1.7 * h), phi / (2 * math.pi) * 3 + lr * 0.8, 3.3, 3, sd + 40) * 1.6 + 0.6 * gnoise(lr / (0.8 * h), phi / (2 * math.pi) * 7 + lr * 2, 8.3, 7, sd + 41))
    az = abs(ze); up = min(max((az - 0.8) / 2.6, 0.0), 1.0); up = up * up * (3 - 2 * up); hh = P[H100] / 100
    if az > P[TAIL] + 2.5 and P[SIG_S] * s / H < 1e-9: return 0.0, 0.0
    n = lumps(lr, phi, ze, hh, P[TIME], o0, o1, sd) if P[TURB] > 0 else 0.0
    sg = P[TURB] * (0.35 + 1.5 * up); lum = math.exp(sg * n * 2.2 - 0.25 * sg * sg)
    # Isothermal layer up to xt scale heights, then the hot upper air: a slower, exponential fall.
    xt = P[TAIL]; g = -0.5 * az * az if az < xt else -0.5 * xt * xt - 0.62 * xt * (az - xt)
    k = s * lum / (2.5066 * H); zm = az / P[HM]; gm = -0.5 * zm * zm
    return P[SIG_S] * k * math.exp(g) + P[SIG_S] * P[WIND] * s / (2.5066 * H) * math.exp(-az / 3.5) * max(1 + 1.6 * n, 0.05) * up, P[SIG_M] * k / P[HM] * math.exp(gm)


@njit(cache=True, fastmath=True)
def surroundings(P, ST, x, y, z, r, o1):
    """Small grains outside the disc: streamers, envelope with a cavity, parent cloud."""
    out = 0.0; sd = int(P[SEED]); R = math.sqrt(x*x + y*y) + 1e-9
    ux, uy, uz = x / r, y / r, z / r
    for k in range(ST.shape[0]):                                                        # one direction per radius and streamer
        a = math.log(max(r / ST[k, 0, 3], 1.0)) / 0.06; i = int(a)
        if r < ST[k, 0, 3] or i >= ST.shape[1] - 2: continue
        f = a - i; dx = ST[k, i, 0] * (1 - f) + ST[k, i+1, 0] * f; dy = ST[k, i, 1] * (1 - f) + ST[k, i+1, 1] * f; dz = ST[k, i, 2] * (1 - f) + ST[k, i+1, 2] * f
        w = ST[k, 1, 3] * (r / 300.0)**-0.35                                             # angular half width: opens slowly outward in au
        # True distance to the path: where it runs sideways (near its lowest point) the offset along it counts less.
        tx, ty, tz = (ST[k, i+1, 0] - ST[k, i, 0]) / 0.06, (ST[k, i+1, 1] - ST[k, i, 1]) / 0.06, (ST[k, i+1, 2] - ST[k, i, 2]) / 0.06; T2 = tx*tx + ty*ty + tz*tz + 1e-9
        ex, ey, ez = ux - dx, uy - dy, uz - dz; al = (ex*tx + ey*ty + ez*tz)**2 / T2; c = math.sqrt(max(ex*ex + ey*ey + ez*ez - al, 0.0) + al / (1 + T2)) / w
        if c > 4: continue
        n = fbm(math.log(r) * 2.2 + 3 * k, ux * 5, (uy + uz) * 5, 0, 3, sd + 60 + k)
        fd = min(max((r / ST[k, 0, 3] - 1.02) / 0.35, 0.0), 1.0)                          # it lands: lost in the disc
        out += fd * ST[k, 2, 3] * (r / 300.0)**-1.2 * math.exp(-0.5 * (c * (1 + 1.2 * n))**2) * math.exp(2.4 * n)
    if P[ENV] > 0 or P[CLOUD] > 0:
        s = 1.0 / 900; qx = gnoise(x * s, y * s, z * s, 0, sd + 80); qy = gnoise(x * s + 9, y * s, z * s, 0, sd + 81)
        lr = math.log(r + 1.0)                                                    # lumps grow with distance, equally long in every direction
        n = fbm(ux * 2.0 + 1.5 * lr + 0.9 * qx, uy * 2.0 - 0.7 * lr + 0.9 * qy, uz * 2.0 + 1.1 * lr, 0, o1, sd + 70)
        # Thin bright sheets seen edge-on, as in the threads of young envelopes: ridges of a warped noise at two sizes.
        a = ux * 3.1 + 2.0 * lr + 1.3 * n + qx; b = uy * 3.1 - 1.1 * lr + 0.9 * n; c = uz * 3.1 + 1.4 * lr - 1.1 * n + qy
        fil = max(1 - 4.5 * abs(gnoise(a, b, c, 0, sd + 75)), -0.6) + 0.7 * max(1 - 4.5 * abs(gnoise(2.7 * a, 2.7 * b + 4, 2.7 * c, 0, sd + 76)), -0.6)
        wall = P[CAVW] * (abs(z) / 1000.0)**P[CAVP] * 1000.0 * max(1 + P[ENVRAG] * 0.8 * n, 0.3) if abs(z) > 1 else 0.0
        cav = 1 / (1 + math.exp(-(R / max(wall, 1.0) - 1) / 0.10)); cav = 0.012 + 0.988 * cav
        if P[ENV] > 0:
            fall = P[FALLR]; e = P[ENV] * (r / 1000.0)**-1.5 / (1 + (fall / r)**2.5) * math.exp(-(r / 7000.0)**2)
            out += e * cav * math.exp(P[ENVRAG] * (2.6 * n + 1.1 * fil) - 0.5)
        if P[CLOUD] > 0:
            g = 1 / (1 + (1200.0 / r)**3); m = fbm(x / 2600 + qx, y / 2600 + qy, z / 2600, 0, o1, sd + 90)
            out += P[CLOUD] * g * cav * math.exp(3.2 * m + 1.2 * n + 0.7 * fil - 0.6)
    return out


@njit(cache=True, fastmath=True)
def inner_column(P, lat, phi):
    """Column of small grains between star and grid: the puffed, ragged, perhaps tilted inner rim that throws long shadows."""
    sd = int(P[SEED]); a = 0.0
    for o in range(5):
        m = 2 << o; a += 0.62**o * gnoise(0.37 * o + P[TIME] * 0.03 * (o + 1), phi / (2 * math.pi) * m, lat * 1.5 * m, m, sd + 500 + o)
    c = lat - P[INTILT] * math.sin(phi - P[INNODE]) ; w = P[HIN] * (1 + P[INRAG] * 1.5 * a)
    return P[TAU_IN] * math.exp(-0.5 * (c / max(w, 0.004))**2)


@njit(cache=True, parallel=True, fastmath=True)
def build(P, M, HT, ST, G, r0, dl, octaves, rout_disc):
    """Fill G[nr, nt, nf, 4]."""
    nr, nt, nf = G.shape[:3]
    for j in prange(nt):
        lat = lat_of(j, nt); cl, sl = math.cos(lat), math.sin(lat)
        for k in range(nf):
            phi = 2 * math.pi * (k + 0.5) / nf; cx, sx = math.cos(phi) * cl, math.sin(phi) * cl
            n0 = inner_column(P, lat, phi); n1 = 0.3 * n0
            so = 0.0
            for i in range(nr):
                r = r0 * math.exp(dl * (i + 0.5)); x, y, z = r * cx, r * sx, r * sl; a = b = 0.0
                if r < rout_disc: a, b = disc_at(P, M, HT, x, y, z, r, 0, octaves)
                if r > 12:                                                            # soft outside: every second shell, the mean between
                    if i % 2 == 0: e = 1.0 if so == 0 else 0.5; sn = surroundings(P, ST, x, y, z, r, 5); a += e * sn + (1 - e) * so; so = sn
                    else: a += so
                d = r * dl; n0 += 0.5 * d * a; n1 += 0.5 * d * b
                G[i, j, k, 0] = a; G[i, j, k, 1] = b; G[i, j, k, 2] = n0; G[i, j, k, 3] = n1
                n0 += 0.5 * d * a; n1 += 0.5 * d * b


@njit(cache=True, parallel=True)
def coarsen(G, fr, ft, ff):
    """Cell averages (weights by solid angle) of the two densities for the many-scatterings solve."""
    nr, nt, nf = G.shape[0] // fr, G.shape[1] // ft, G.shape[2] // ff; out = np.zeros((nr, nt, nf, 2))
    for i in prange(nr):
        for j in range(nt):
            for k in range(nf):
                a = b = w = 0.0
                for q in range(ft):
                    c = math.cos(lat_of(nt * ft - 1 - (j * ft + q), nt * ft))             # theta from the pole: reversed latitude
                    for p in range(fr):
                        for s in range(ff):
                            a += c * G[i * fr + p, nt * ft - 1 - (j * ft + q), k * ff + s, 0]; b += c * G[i * fr + p, nt * ft - 1 - (j * ft + q), k * ff + s, 1]; w += c
                out[i, j, k, 0] = a / w; out[i, j, k, 1] = b / w
    return out


def streamer(land, phase, tilt, width, dens, sense=1.0, spread=1.0, n=130):
    """A parabolic free-fall path (zero energy) that touches the disc plane at distance `land` au. Rows: unit direction at radii land e^(0.06 i),
    4th column holds (land, width in rad at 300 au, density at 300 au)."""
    r = land * 0.75 * np.exp(0.06 * np.arange(n)); p = land * 0.75; nu = sense * np.arccos(np.clip(2 * p / r - 1, -1, 1)) * spread
    x, y = np.cos(phase - nu), np.sin(phase - nu); c, s = math.cos(tilt), math.sin(tilt); n_ = phase + 0.9
    u, v = x * math.cos(n_) + y * math.sin(n_), -x * math.sin(n_) + y * math.cos(n_); z = v * s; v = v * c
    d = np.stack([u * math.cos(n_) - v * math.sin(n_), u * math.sin(n_) + v * math.cos(n_), z, np.zeros(n)], 1); d[0, 3], d[1, 3], d[2, 3] = r[0], width, dens
    return d
