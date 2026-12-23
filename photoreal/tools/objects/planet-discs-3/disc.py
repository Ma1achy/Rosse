"""The dust of one system, third version. Same star-centred grid as ../planet-discs-2/volume.py (a shadow is one running sum), with two
levels: the whole system, and a fine wedge that follows the eye. What changed: texture is billows that stand on the layer where light is
last scattered, sheared for less than one turn-over and never wound into rings; rings, arms and crescents come only from the flow map or
from snow lines; no fixed ring noise.
EXACT to the grid: columns, shadows. APPROXIMATE: billow statistics (size about one gas height, PRIOR and simulations of vertical shear)."""
import math, os, sys
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ('../planet-discs-2', '../discs-systems'): sys.path.append(os.path.join(HERE, _d))
import volume as V2
from volume import gnoise, fbm, hsh, map_at, tilted, inner_column, surroundings, lat_of, u_fast, LATK, streamer, coarsen
from volume import (SIG_S, SIG_M, RS, GAM, RD, RIN, H100, FLARE, RMAP, CONTRAST, TURB, CORR, WIND, EDGEW, SEED, TIME, HM, HALO, GAPMIN, ROT, TAIL)

NAMES = V2.NAMES + 'billow bsize snow1 snow2 snow3 snowd dcrop cutr cutw rag'.split(); ID = {n: i for i, n in enumerate(NAMES)}
BILLOW, BSIZE, SNOW1, SNOW2, SNOW3, SNOWD, DCROP, CUTR, CUTW, RAG = range(len(V2.NAMES), len(NAMES))
BASE = dict(sig_s=4e-4, sig_m=3.5e-3, rs=50, gam=1.0, rd=110, rin=0.1, h100=7.5, flare=0.2, rmap=50, contrast=1, turb=0.8, corr=0.10, wind=0.0, cavw=0.9, cavp=0.62, edgew=0.22, seed=1,
            time=0, hm_ratio=0.8, tau_in=1.5e-3, hin=0.06, inner_rag=0.5, env_rag=0.8, halo=0.0008, gapmin=0.02, tail=4.4, fallr=250, billow=0.42, bsize=1.0)


def record(**k): P = np.zeros(len(NAMES)); [P.__setitem__(ID[a], b) for a, b in {**BASE, **k}.items()]; return P


@njit(cache=True, fastmath=True)
def domes(u, v, m, s):
    """Round tops with sharp creases between them: 1 - (distance to the nearest of scattered points)^2, in 2D, periodic in v over m cells. About 0 to 1."""
    i, j = int(math.floor(u)), int(math.floor(v)); best = 0.0
    for a in range(-1, 2):
        for b in range(-1, 2):
            h = hsh(i + a, (j + b) % m, 5, s); x = i + a + 0.5 + ((h & 1023) / 1023.0 - 0.5) * 1.1 - u; y = j + b + 0.5 + (((h >> 10) & 1023) / 1023.0 - 0.5) * 1.1 - v
            d = (x * x + y * y) * (0.75 + 0.7 * ((h >> 20) & 255) / 255.0)                                         # unequal sizes
            best += math.exp(-7.0 * d)
    return max(1.0 + 1.35 / 7.0 * math.log(best + 1e-9), -0.6)


@njit(cache=True, fastmath=True)
def puffs(lr, phi, ze, h, t, o0, o1, seed):
    """Billows on billows. Patches are born round, sheared by the true rotation for 1.1 radians, replaced; two radial bands and two ages overlap,
    so nothing winds up and nothing pops. Mean near 0, spread near 0.35. Octaves o0..o1-1, the first about 1.6 gas heights across."""
    D = 0.5; b = lr / D; ib = math.floor(b); LIFE = 1.1; out = 0.0; w1 = 0.0
    for q in range(2):
        B = ib + q; wb = 1 - abs(b - B); wb = wb * wb * (3 - 2 * wb)
        om = math.exp(-1.5 * B * D); s = t * om / LIFE + (hsh(int(B), 77, 3, seed) % 1000) / 1000.0
        for p in range(2):
            x = s + 0.5 * p; n = math.floor(x); age = x - n; wp = 1 - abs(2 * age - 1); w = wb * wp * wp
            if w < 0.02: continue
            f = (phi - math.exp(-1.5 * lr) / om * (age - 0.3) * LIFE) / 6.2831853; f -= math.floor(f); k = 0.62 / h; m = max(int(6.2831853 * 0.5 / h), 3); amp = 1.0; a = 0.0; sd = seed + 31 * int(B) + 17 * (int(n) * 2 + p) + 5
            e_ = min(8 * min(f, 1 - f), 1.0); wx = e_ * (0.9 * gnoise(lr * k * 0.6, f * m * 0.5, ze * 0.45, 0, sd + 91) + 0.45 * gnoise(lr * k * 1.9, f * m * 1.7, ze * 0.9, 0, sd + 93)); wy = e_ * (0.9 * gnoise(lr * k * 0.6 + 40, f * m * 0.5, ze * 0.45, 0, sd + 92) + 0.45 * gnoise(lr * k * 1.9 + 40, f * m * 1.7, ze * 0.9, 0, sd + 94))
            for o in range(o1):
                e = 1 << o
                if o >= o0:                                                                                     # each octave leans its own way, so rows never line up
                    ur = lr * k; lean = 0.83 - 1.31 * ((o + q + p) % 3); a += amp * (0.36 * (domes((ur + wx) * e + 3.7 * o + ze * 0.35, (f * m + wy + lean * ur) * e, m * e, sd + o) - 0.52) + 0.85 * gnoise((ur * 1.17 + 0.7 * wx) * e + 5.1 * o, (f * m + 0.7 * wy - lean * ur) * e, ze * 0.6 * e, m * e, sd + 40 + o))
                amp *= 0.52
            out += w * a; w1 += w
    return out / max(w1, 1e-6)


@njit(cache=True, fastmath=True)
def front(R, phi, c, i, depth, sd):
    """What the i-th ice front does to the dust: a gap where grains break or stick, a ridge just outside. Unequal, soft, not quite round."""
    w = 1 + 0.012 * math.cos(phi - 2.0 * i) + 0.030 * gnoise(3.3 * i, phi / 6.2831853 * 5, 0.5, 5, sd + 300) + 0.016 * gnoise(3.3 * i + 9, phi / 6.2831853 * 17, 0.5, 17, sd + 301)
    u = (R * w / c - 1) / (0.10 + 0.045 * i); v = 1 - depth * (0.86 + 0.07 * i) * math.exp(-0.5 * abs(u)**2.6); return v * v + 0.5 * depth * math.exp(-0.5 * ((u - 2.3) / 0.9)**2)


@njit(cache=True, fastmath=True)
def disc_at(P, M, HT, x, y, z, r, o0, o1):
    """(small, medium) grains of the disc at a point, g/cm2 per au."""
    x, y, z = tilted(P, r, x, y, z); R = math.sqrt(x*x + y*y) + 1e-9
    if R < P[RIN] * 0.9 or R > P[RD] * 5: return 0.0, 0.0
    hh = P[H100] / 100; h = hh * (R / 100)**P[FLARE]; H = h * R; ze = z / H; az = abs(ze)
    if az > 6.6: return 0.0, 0.0                                              # under 1e-9 of the middle layer
    phi = math.atan2(y, x); lr = math.log(R); lm = lr - math.log(P[RMAP]); ph = phi - P[ROT]; sd = int(P[SEED]); tp = 6.2831853
    hi = min(az / 4.5, 1.0)
    nw = 0.0
    if P[RAG] > 0 and lm > -1.3 and lm < 0.55 and az < 4.0:                                # walls of gaps are eaten into by the same billows, at every height
        nw = puffs(lr, phi, ze * 0.8 + 90.0, h, P[TIME], o0, o1, sd + 5)
    if P[CONTRAST] > 0:
        q = map_at(M, max(lm - 0.10 * h * az + P[RAG] * 1.5 * h * nw, -1.58), ph + P[RAG] * 0.8 * h * nw); u = min(max((lm + 1.75) / 0.40, 0.0), 1.0); u = u * u * (3 - 2 * u); q = 1 - u + u * q
    else: q = 1.0
    q = min(max(q, P[GAPMIN]), 1.5 if P[CONTRAST] > 2.5 else 3.5)**(P[CONTRAST] * (1 - 0.3 * hi * hi))
    if P[SNOWD] > 0:                                                       # snow lines: grains stick or break at three radii of their own; unequal, soft, slightly off-centre
        for i in range(3):
            c = P[SNOW1 + i]
            if c > 0: q *= front(R, phi, c, i, P[SNOWD], sd)
    if HT.shape[0] > 1: ze /= math.sqrt(min(max(map_at(HT, lm, ph), 0.6), 3.0))
    e = gnoise(lr * 2.1, ph / tp * 3 + lr, 0.0, 3, sd + 900) + 0.5 * gnoise(lr * 5.1, ph / tp * 9 + lr * 3, 0.0, 9, sd + 901)
    X = R / P[RD] * (1 + P[EDGEW] * e); s = (R / P[RS])**-P[GAM] * math.exp(-X**(2.2)) + P[HALO] * (R / P[RS])**-2.2 * math.exp(-(R / (P[RD] * 2.5))**2)
    s *= q / (1 + math.exp(-(R / P[RIN] - 1.25) / 0.09))
    if P[DCROP] > 0: s *= 8e-6 + (1 - 8e-6) / (1 + math.exp(-(R / P[DCROP] - 1) / 0.07))                          # sand and dust held back at the wall: the inside is nearly clear
    if P[CUTR] > 0: s *= 1 / (1 + math.exp((R / P[CUTR] - 1) / P[CUTW]))
    if s < 1e-9: return 0.0, 0.0
    # Slow swells, two or three round the disc, unlike in every quarter: one side stands taller and shades what lies behind it.
    ze /= 1 + P[CORR] * (gnoise(lr * 1.3, ph / tp * 2 + lr * 0.7, 0.5, 2, sd + 50) * 1.3 + 0.9 * gnoise(lr * 3.3, ph / tp * 7 + lr * 2.0, 1.5, 7, sd + 51)); az = abs(ze)
    if az > 5.9: return 0.0, 0.0
    up = min(max((az - 0.6) / 1.8, 0.0), 1.0); up = up * up * (3 - 2 * up); n = 0.0
    if up > 0 and P[BILLOW] > 0:
        side = 40.0 if ze > 0 else 0.0
        act = min(max(0.7 + 1.8 * gnoise(lr * 2.4, ph / tp * 6 + lr * 1.1, side, 6, sd + 57), 0.08), 1.7) * min(max(R / 38.0 - 0.15, 0.06), 1.0)      # stirred and calm regions; close in the gas cools too slowly to be stirred (PRIOR)
        n = puffs(lr, phi, az + side, h * P[BSIZE], P[TIME], o0, o1, sd) * act; az = max(az - P[BILLOW] * n * up, 0.0)
    top = min(max((az - 2.6) / 1.4, 0.0), 1.0); lum = math.exp(P[TURB] * n * (0.5 + up + 3.0 * top)) if P[TURB] > 0 else 1.0; lum *= math.exp(1.6 * P[RAG] * nw * (1 - up))     # near sonic at the top: contrasts of several times
    xt = P[TAIL]; g = -0.5 * az * az if az < xt else -0.5 * xt * xt - 0.9 * xt * (az - xt)
    k = s * lum / (2.5066 * H); zm = az / P[HM]
    return P[SIG_S] * k * (math.exp(g) + P[WIND] * math.exp(-az / 3.0) * up), P[SIG_M] * k / P[HM] * math.exp(-0.5 * zm * zm)


@njit(cache=True, parallel=True, fastmath=True)
def build(P, M, HT, ST, G, r0, dl, octaves, rout, around):
    """Whole system: G[nr, nt, nf, 4] = small, medium, and their columns to the star."""
    nr, nt, nf = G.shape[:3]
    for jk in prange(nt * nf):
        j, k = jk // nf, jk % nf; lat = lat_of(j, nt); cl, sl = math.cos(lat), math.sin(lat); phi = 2 * math.pi * (k + 0.5) / nf; cx, sx = math.cos(phi) * cl, math.sin(phi) * cl
        n0 = inner_column(P, lat, phi); n1 = 0.3 * n0; so = 0.0
        for i in range(nr):
            r = r0 * math.exp(dl * (i + 0.5)); x, y, z = r * cx, r * sx, r * sl; a = b = 0.0
            if r < rout: a, b = disc_at(P, M, HT, x, y, z, r, 0, octaves)
            if around and r > 12:
                if i % 2 == 0: e = 1.0 if so == 0 else 0.5; sn = surroundings(P, ST, x, y, z, r, 5); a += e * sn + (1 - e) * so; so = sn
                else: a += so
            d = r * dl; n0 += 0.5 * d * a; n1 += 0.5 * d * b
            G[i, j, k, 0] = a; G[i, j, k, 1] = b; G[i, j, k, 2] = n0; G[i, j, k, 3] = n1
            n0 += 0.5 * d * a; n1 += 0.5 * d * b


@njit(cache=True, fastmath=True)
def read(G, r0, dl, r, lat, phi, out, nc):
    """Trilinear read of the whole-system grid."""
    nr, nt, nf = G.shape[:3]; a = math.log(r / r0) / dl - 0.5; b = (u_fast(lat) + 1) * 0.5 * nt - 0.5; c = phi / (2 * math.pi) * nf - 0.5
    if c < 0: c += nf
    a = min(max(a, 0.0), nr - 1.001); b = min(max(b, 0.0), nt - 1.001); i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k; k %= nf; k1 = k + 1 if k + 1 < nf else 0
    w00, w01, w10, w11 = (1-a)*(1-b), (1-a)*b, a*(1-b), a*b
    for n in range(nc):
        out[n] = ((1-c) * (w00 * G[i, j, k, n] + w01 * G[i, j+1, k, n] + w10 * G[i+1, j, k, n] + w11 * G[i+1, j+1, k, n])
                  + c * (w00 * G[i, j, k1, n] + w01 * G[i, j+1, k1, n] + w10 * G[i+1, j, k1, n] + w11 * G[i+1, j+1, k1, n]))


@njit(cache=True, parallel=True, fastmath=True)
def build_wedge(P, M, HT, G, r0, dl, W, w0, octaves):
    """Fine wedge W[nr, nt, nf, 4]; w0 = (inner radius, step in ln r, half opening in latitude, middle azimuth, half width). Columns start from the whole grid."""
    nr, nt, nf = W.shape[:3]; rw, dw, la, pm, pw = w0
    for jk in prange(nt * nf):
        g = np.empty(4); j, k = jk // nf, jk % nf; lat = la * (2 * (j + 0.5) / nt - 1); phi = pm + pw * (2 * (k + 0.5) / nf - 1); cl, sl = math.cos(lat), math.sin(lat); cx, sx = math.cos(phi) * cl, math.sin(phi) * cl
        read(G, r0, dl, rw, lat, phi % 6.283185307179586, g, 4); n0, n1 = g[2], g[3]
        for i in range(nr):
            r = rw * math.exp(dw * (i + 0.5)); a, b = disc_at(P, M, HT, r * cx, r * sx, r * sl, r, 0, octaves); d = r * dw; n0 += 0.5 * d * a; n1 += 0.5 * d * b
            W[i, j, k, 0] = a; W[i, j, k, 1] = b; W[i, j, k, 2] = n0; W[i, j, k, 3] = n1; n0 += 0.5 * d * a; n1 += 0.5 * d * b


@njit(cache=True, fastmath=True)
def read_wedge(W, w0, r, lat, phi, out):
    """Trilinear read; returns the share of the wedge (0 outside, 1 inside, a soft edge between)."""
    nr, nt, nf = W.shape[:3]
    if nr < 3: return 0.0
    d = phi - w0[3]; d -= 6.283185307179586 * math.floor(d / 6.283185307179586 + 0.5); a = math.log(r / w0[0]) / w0[1] - 0.5; b = (lat / w0[2] + 1) * 0.5 * nt - 0.5; c = (d / w0[4] + 1) * 0.5 * nf - 0.5
    if a < 0 or b < 0 or c < 0 or a >= nr - 1 or b >= nt - 1 or c >= nf - 1: return 0.0
    s = min(a / 24, (nr - 1 - a) / 24, b / 12, (nt - 1 - b) / 12, c / 24, (nf - 1 - c) / 24, 1.0); i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k; w00, w01, w10, w11 = (1-a)*(1-b), (1-a)*b, a*(1-b), a*b
    for n in range(4):
        v = ((1-c) * (w00 * W[i, j, k, n] + w01 * W[i, j+1, k, n] + w10 * W[i+1, j, k, n] + w11 * W[i+1, j+1, k, n]) + c * (w00 * W[i, j, k+1, n] + w01 * W[i, j+1, k+1, n] + w10 * W[i+1, j, k+1, n] + w11 * W[i+1, j+1, k+1, n]))
        out[n] = out[n] * (1 - s) + v * s
    return s
