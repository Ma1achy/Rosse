"""Fast passes: a ringed planet with moons, and a space station with long straight edges, lit by a star.

Everything is drawn in the frame where the thing rests, from one event: where and when the camera is. That one picture is what every
camera at that event receives; a moving camera re-aims and slides it (observer.py). So there are two ways to draw a pass:
  A  the camera flies, the thing stands still: boost the ray, then trace.
  B  the camera stands still, the thing flies: for each ray solve for the moment the light left the moving, shortened
     surface (`strike_moving`). Nothing is boosted in B but the answer must be A's; tests/test_flyby.py holds them together.
Exact: rays, delay, frequency. APPROXIMATE: reflectances (rounded PRIOR values), one bounce plus a sky fill, made-up shapes."""
import math
import numpy as np
from numba import njit, prange
import hole as H, observer as O, sky2 as Y, units as U, spectra as S
from noise import noise, fbm, ridge, u01
J = dict(error_model='numpy', cache=True)

# rest wavelength, um -> reflectance: cream cloud, brown cloud, ring ice, moon rock, white paint, foil, solar cell, grey metal, red lamp
_RU = np.array([.03, .1, .2, .3, .4, .47, .55, .65, .75, .89, 1.0, 1.15, 1.3, 1.4, 1.6, 1.75, 2.0, 2.3, 3., 5., 10., 1000.])
_R = np.array([[.02, .15, .25, .34, .50, .60, .70, .74, .70, .25, .62, .22, .50, .12, .42, .06, .22, .02, .02, .05, .02, .02],
               [.02, .10, .15, .16, .22, .30, .43, .52, .50, .18, .47, .17, .38, .09, .33, .05, .18, .02, .02, .04, .02, .02],
               [.01, .04, .08, .30, .48, .56, .62, .65, .66, .66, .64, .60, .58, .45, .30, .48, .15, .30, .02, .03, .05, .1],
               [.03, .04, .05, .07, .10, .12, .14, .16, .17, .18, .19, .21, .23, .24, .26, .27, .28, .30, .20, .15, .08, .08],
               [.03, .04, .05, .08, .75, .84, .86, .86, .85, .84, .82, .78, .74, .70, .66, .50, .45, .35, .10, .08, .07, .1],
               [.05, .10, .25, .35, .38, .45, .78, .92, .95, .96, .97, .97, .97, .97, .98, .98, .98, .98, .98, .98, .98, .98],
               [.05, .06, .07, .06, .07, .06, .035, .03, .03, .04, .10, .25, .30, .30, .28, .26, .22, .18, .1, .08, .08, .1],
               [.10, .15, .30, .42, .46, .48, .50, .52, .53, .52, .56, .60, .62, .64, .66, .68, .70, .72, .76, .8, .85, .9],
               [.02, .03, .03, .03, .03, .03, .05, .60, .75, .8, .8, .8, .8, .8, .7, .7, .6, .5, .2, .1, .05, .05]])
_NL = 700; _l0, _l1 = math.log(.03), math.log(1000.); _lx = np.linspace(_l0, _l1, _NL); REF = np.stack([np.interp(_lx, np.log(_RU), r) for r in _R], -1)
HK = U.H * U.C / 1e-4 / U.KB; BN = 2 * U.H * U.C / 1e-12
LAM = Y.LAM; WE = Y.WE


@njit(inline='always', **J)
def planck(um, T): x = HK / (um * T); return BN / um**3 / (math.exp(x) - 1) if x < 600 else 0.


# ---- the station: distance to the nearest surface --------------------------------------------------------------------------
@njit(inline='always', **J)
def _box(x, y, z, a, b, c): qx, qy, qz = abs(x) - a, abs(y) - b, abs(z) - c; return math.sqrt(max(qx, 0.)**2 + max(qy, 0.)**2 + max(qz, 0.)**2) + min(max(qx, max(qy, qz)), 0.)
@njit(inline='always', **J)
def _rod(a, b, r): return math.sqrt(a * a + b * b) - r


@njit(**J)
def _truss(x, y, z, L, w, p, r):
    """Square lattice girder along x: half length L, half width w, bay p, rod radius r."""
    b = _box(x, y, z, L + r, w + r * 2, w + r * 2)
    if b > .4 * w: return b
    e = min(abs(abs(y) - w), 9.); d = _rod(abs(y) - w, abs(z) - w, r * 1.5); n = round(x / p); n = min(max(n, -round(L / p)), round(L / p)); q = x - n * p
    d = min(d, max(_rod(q, abs(y) - w, r), abs(z) - w), max(_rod(q, abs(z) - w, r), abs(y) - w)); m = x / p - math.floor(x / p); s = 1. if int(math.floor(x / p)) % 2 == 0 else -1.; g = math.sqrt(p * p + 4 * w * w)
    d = min(d, max(_rod(((m - .5) * p * 2 * w - s * y * p) / g, abs(z) - w, r * .8), abs(y) - w), max(_rod(((m - .5) * p * 2 * w - s * z * p) / g, abs(y) - w, r * .8), abs(z) - w)); return max(d, abs(x) - L - r)


@njit(**J)
def station(x, y, z):
    """Lengths in units of 10 m. Flight and main girder along x; panels spread along z."""
    m = 7; d = _truss(x, y, z, 9., .22, .5, .018)
    for s in (-1., 1.):
        for k in range(2):
            c = (3.6 + 3.2 * k); X = x - s * c; b = _box(X, y, abs(z) - 2.65, 1.12, .02, 1.95); t = b
            if b < .3:
                gx = abs(X / .28 - round(X / .28)) * .28; gz = abs(z / .195 - round(z / .195)) * .195; t = max(b, -max(-9., .0)); fr = max(_box(X, y, abs(z) - 2.65, 1.15, .035, 1.98), -_box(X, y, abs(z) - 2.65, 1.09, .2, 1.92))
                if fr < d: d = fr; m = 7
            if t < d: d = t; m = 6
            q = _truss(z, X, y, 4.65, .06, .24, .010)
            if q < d: d = q; m = 7
    # modules: drums across the girder, with bands and a docking cone; a turning wheel is left out so that all is at rest
    for k in range(3):
        X = x - (k - 1) * 1.02; r = math.sqrt(X * X + (z) * z); e = max(r - .42 - .012 * (abs(y * 4 - round(y * 4)) < .08), abs(y + .9 * (k - 1) * (k - 1) * 0 - .95) - .72 - .18 * (k == 1)); e2 = max(r - .42 + .5 * max(abs(y - .95) - .6, 0.), abs(y - .95) - .92)
        if e < d: d = e; m = 4 if k != 1 else 5
        if e2 < d: d = e2; m = 7
    b = _box(x, y + .62, z, 2.3, .30, .52); b = max(b, -_box(abs(x) - 1.2, y + .62, z - .55, .8, .16, .12))
    if b < d: d = b; m = 4
    b = _box(x, y + 1.12, z, .5, .24, .5)
    if b < d: d = b; m = 5
    for s in (-1., 1.):                                      # radiators, white, edge on to the light; dishes at the ends
        b = _box(x - s * 1.9, y + 1.7, z, .35, .75, .015)
        if b < d: d = b; m = 4
        X = x - s * 9.25; r = math.sqrt(X * X + z * z + (y - .75)**2); b = max(abs(r - .62) - .012, y - .52)
        if b < d: d = b; m = 4
        b = max(_rod(X, z, .03), abs(y - .3) - .35)
        if b < d: d = b; m = 7
        b = math.sqrt((x - s * 9.1)**2 + (y + .33)**2 + z * z) - .07
        if b < d: d = b; m = 8
    return d, m


@njit(**J)
def march_station(o, d, tmax):
    b = o[0] * d[0] + o[1] * d[1] + o[2] * d[2]; c = o[0]**2 + o[1]**2 + o[2]**2 - 10.6**2; q = b * b - c
    if q < 0: return -1., 0
    t = max(-b - math.sqrt(q), 0.); tmax = min(tmax, -b + math.sqrt(q)); m = 0
    for k in range(260):
        h, m = station(o[0] + t * d[0], o[1] + t * d[1], o[2] + t * d[2])
        if h < 2.5e-4 * (1 + .15 * t): return t, m
        t += h * .92
        if t > tmax: return -1., 0
    return -1., 0


# ---- the planet: ball, rings, moons ----------------------------------------------------------------------------------------
@njit(inline='always', **J)
def _ball(o, d, cx, cy, cz, r):
    x, y, z = o[0] - cx, o[1] - cy, o[2] - cz; b = x * d[0] + y * d[1] + z * d[2]; px, py, pz = x - b * d[0], y - b * d[1], z - b * d[2]; q = r * r - (px * px + py * py + pz * pz)
    if q < 0: return -1.
    t = -b - math.sqrt(q); return t if t > 1e-6 else -1.


@njit(**J)
def ring_depth(r):
    if r < 1.24 or r > 2.36: return 0.
    n = fbm(r * 26, 0., .3, 5, 6, .72); f = fbm(r * 190, 0., 1.3, 9, 3, .7); b = .08 + 1.7 / (1 + math.exp(-(r - 1.53) / .012)) - 1.15 / (1 + math.exp(-(r - 1.96) / .008)); g = 1 - .97 * math.exp(-((r - 1.985) / .030)**4) - .9 * math.exp(-((r - 2.24) / .007)**4); e = 1 / (1 + math.exp(-(r - 1.25) / .006)) / (1 + math.exp((r - 2.33) / .004)); return max(b * math.exp(.42 * n + .16 * f) * g * e, 0.)


MOONS = np.array([[-3.1, .55, .10, .13], [2.9, -1.1, -.10, .085], [.7, 3.6, .02, .055]])
TILT = np.array([[1, 0, 0], [0, math.cos(.42), -math.sin(.42)], [0, math.sin(.42), math.cos(.42)]]) @ np.array([[math.cos(.2), 0, math.sin(.2)], [0, 1, 0], [-math.sin(.2), 0, math.cos(.2)]])   # rows: body axes in the scene


@njit(**J)
def _sunny(p, L, skip):
    """Share of starlight that reaches p past the ball, the rings and the moons (body axes)."""
    s = 1.
    if skip != 0 and _ball(p, L, 0., 0., 0., 1.) > 0: return 0.
    for k in range(3):
        if skip != k + 2 and _ball(p, L, MOONS[k, 0], MOONS[k, 1], MOONS[k, 2], MOONS[k, 3]) > 0: s = 0.
    if skip != 1 and L[2] != 0:
        t = -p[2] / L[2]
        if t > 0: s *= math.exp(-ring_depth(math.sqrt((p[0] + t * L[0])**2 + (p[1] + t * L[1])**2)) / max(abs(L[2]), .05))
    return s


@njit(**J)
def shade(kind, o, d, L, px, lam, spin, E, I):
    """Light at rest wavelengths lam (um) along a ray, in the frame of the thing. E: starlight strength (share of the Sun at 1 au).
    Returns the share of background let through."""
    n = lam.shape[0]; al = np.zeros(9); T = 0.; amb = .012; let = 1.; dif = 0.; spec = 0.; I[:] = 0.; Rg = np.zeros((n, 9))
    for k in range(n):
        x = min(max((math.log(lam[k]) - _l0) / (_l1 - _l0) * (_NL - 1), 0.), _NL - 1.001); i = int(x); x -= i
        for m in range(9): Rg[k, m] = REF[i, m] * (1 - x) + REF[i + 1, m] * x
    def_ = 6.8e-5 * E / math.pi
    if kind == 1:
        t, m = march_station(o, d, 1e4)
        if t < 0: return 1.
        p = o + t * d; e = max(2e-3, t * px * .5); g = np.empty(3); h0 = station(p[0], p[1], p[2])[0]
        g[0] = station(p[0] + e, p[1], p[2])[0] - station(p[0] - e, p[1], p[2])[0]; g[1] = station(p[0], p[1] + e, p[2])[0] - station(p[0], p[1] - e, p[2])[0]; g[2] = station(p[0], p[1], p[2] + e)[0] - station(p[0], p[1], p[2] - e)[0]; g /= math.sqrt((g * g).sum()) + 1e-12
        mu = (g * L).sum(); s = 0.
        if mu > 0: s = 1. if march_station(p + g * 8e-3, L, 40.)[0] < 0 else 0.
        ao = 1.
        for k in range(1, 4): h = .09 * k * k; ao -= .5 / k * max(h - station(p[0] + g[0] * h, p[1] + g[1] * h, p[2] + g[2] * h)[0], 0.) / h
        ao = max(ao, .05); w = L - d; w /= math.sqrt((w * w).sum()); nh = max((g * w).sum(), 0.); sh = 60. if m in (6, 7, 5) else 12.; spec = s * mu * nh**sh * (sh + 8) / 8 * (.5 if m in (5, 7) else .10 if m == 6 else .03) if mu > 0 else 0.
        tex = 1.
        if m == 4: a, b, c = p * 3.3; tex = .80 + .20 * u01(int(math.floor(a)), int(math.floor(b)), int(math.floor(c)), 3); tex *= 1 - .45 * (min(abs(a - round(a)), abs(b - round(b)) if abs(g[1]) < .7 else 1., abs(c - round(c)) if abs(g[2]) < .7 else 1.) < .018)
        if m == 5: tex = .75 + .45 * max(noise(p[0] * 14, p[1] * 14, p[2] * 14, 8) * .5 + .3, 0.); spec *= .4 + 1.2 * abs(noise(p[0] * 21, p[1] * 21, p[2] * 21, 4))
        if m == 6: tex = 1. if min(abs(p[0] / .28 - round(p[0] / .28)), abs(p[2] / .195 - round(p[2] / .195))) > .045 else 5.; T = 255.
        else: T = 285. if m == 4 else 230.
        for k in range(n):
            R = min(Rg[k, m] * tex, 1.); B = planck(lam[k], 5772.); I[k] = B * def_ * (R * (max(mu, 0.) * s + .05 * ao * (1 + g[0] * L[0])) + spec * (R if m == 5 else .6)) + (1 - R) * planck(lam[k], T) * (.6 + .4 * ao)
            if m == 8: I[k] += planck(lam[k], 2400.) * 1e-9 * E * 3e4 * (Rg[k, 8] > .3)
        return 0.
    if kind == 2:                                             # a star: cells of hot gas, spots, darker edge; its own light only
        t = _ball(o, d, 0., 0., 0., 1.)
        if t < 0: return 1.
        g = o + t * d; mv = max(-(g * d).sum(), .02); oc = min(max(math.log2(.05 / max(t * px / mv**.5, 1e-5)), 1.), 6.); c = fbm(g[0] * 42, g[1] * 42, g[2] * 42, 70, oc, .55); la = abs(math.asin(min(max(g[2], -1.), 1.))); w = fbm(g[0] * 5, g[1] * 5, g[2] * 5, 77, min(oc + 2, 6.), .62); sp = 1 / (1 + math.exp(-(w - 2.05 - 14 * (la - .38)**2 * 1.) / .10)); pen = 1 / (1 + math.exp(-(w - 1.75 - 14 * (la - .38)**2) / .08)); net = ridge(g[0] * 9, g[1] * 9, g[2] * 9, 90, 5, .7)
        T = 5150 * (.52 + .48 * mv)**.27 * (1 + .022 * c) * (1 - .12 * pen) * (1 - .22 * sp) * (1 + .03 * max(net - .6, 0.) * (1.5 - mv) * 3)
        for k in range(n): I[k] = planck(lam[k], T) + (lam[k] < .16) * planck(lam[k], 9000.) * 3e-3 * (.3 + 3 * net**3) * (1.6 - mv)
        return 0.
    # planet, body axes (z the pole)
    tb = _ball(o, d, 0., 0., 0., 1.); hit = 1e30; who = -1
    if tb > 0: hit = tb; who = 0
    for k in range(3):
        t = _ball(o, d, MOONS[k, 0], MOONS[k, 1], MOONS[k, 2], MOONS[k, 3])
        if 0 < t < hit: hit = t; who = k + 2
    tr = -o[2] / d[2] if d[2] != 0 else -1.; dep = 0.
    if 0 < tr < hit: x, y = o[0] + tr * d[0], o[1] + tr * d[1]; rr = math.sqrt(x * x + y * y); dep = ring_depth(rr)
    if who >= 0:
        p = o + hit * d; let = 0.
        if who == 0: g = p / math.sqrt((p * p).sum()); q = g
        else: q = p - MOONS[who - 2, :3]; g = q / MOONS[who - 2, 3]; q = g * 1.
        mu = (g * L).sum(); s = _sunny(p, L, who) if mu > -.05 else 0.; mv = max(-(g * d).sum(), 1e-3); lod = max(hit * px / (1. if who == 0 else MOONS[who - 2, 3]) / mv**.5, 1e-4); oc = min(max(math.log2(.35 / lod), 1.), 9.)
        if who == 0:
            la = math.asin(min(max(g[2], -1.), 1.)); lo = math.atan2(g[1], g[0]) + spin; cl = max(math.cos(la), .05); X, Y_ = math.cos(lo) * cl, math.sin(lo) * cl
            jet = math.sin(la * 23) * .5 + math.sin(la * 11 + 1.) * .5; w1 = fbm(X * 2.2 + jet * .15, Y_ * 2.2, g[2] * 5, 3, min(oc, 5.), .6); sh = lo + .30 * jet; X2, Y2 = math.cos(sh) * cl, math.sin(sh) * cl; w2 = fbm(X2 * 5 + .5 * w1, Y2 * 5, g[2] * 17 + .8 * w1, 14, min(oc, 8.), .62); cu = ridge(X2 * 7 + .4 * w2, Y2 * 7, g[2] * 20 + .5 * w2, 21, int(min(oc, 7.)), .66)
            v = la + .020 * w1 + .014 * w2; band = .5 + .26 * math.sin(v * 21 + .6) + .20 * math.sin(v * 37 + 2.) + .10 * math.sin(v * 71) + .13 * w2 + .24 * (cu - .35); so = ((lo - 1.1 + math.pi) % (2 * math.pi) - math.pi) * cl / .24; sv = (la + .36) / .11; st = so * so + sv * sv; band = band * (1 - math.exp(-st**2 * .5)) + (.02 + .25 * math.sin(6 * math.sqrt(st) + 2 * math.atan2(sv, so) + w2 * .6)) * math.exp(-st**2 * .5); band = min(max(band, 0.), 1.); dk = 1 - .35 * max(abs(la) - .9, 0.)
            al[0] = band * dk; al[1] = (1 - band) * dk; T = 125.; mu_ = max(mu, 0.); dif = s * mu_ * (1.15 * (mu_ * mv)**.12); soft = 1 / (1 + math.exp(-mu / .015)); dif *= soft; amb = .004 + .03 * max(L[2] * -g[2] * 1., 0.) * abs(L[2])
        else:
            e = .002 + lod; h = lambda x, y, z: 0.
            v = 0.; gx = np.zeros(3)
            for a in range(3):
                q1 = q.copy(); q1[a] += e; q2 = q.copy(); q2[a] -= e; gx[a] = (_crater(q1, who, oc) - _crater(q2, who, oc)) / (2 * e)
            gx -= (gx * g).sum() * g; gg = g - gx * .9; gg /= math.sqrt((gg * gg).sum()); mu = (gg * L).sum() if mu > 0 else 0.; f = .8 + .35 * fbm(q[0] * 3, q[1] * 3, q[2] * 3, 40 + who, min(oc, 6.), .6) * .5; al[3] = f * (1. if who != 3 else .4); al[2] = 0. if who != 3 else .7; dif = s * max(mu, 0.) * 2 / (1 + max(mu, 0.) / mv * .5) * .75; T = 150.; amb = .002
        for k in range(n):
            R = 0.
            for m in range(9): R += al[m] * Rg[k, m]
            I[k] = planck(lam[k], 5772.) * def_ * R * (dif + amb) + (1 - min(R, 1.)) * planck(lam[k], T)
    if dep > 0:
        p = np.array([o[0] + tr * d[0], o[1] + tr * d[1], 0.]); s = _sunny(p, L, 1); a = math.exp(-dep / max(abs(d[2]), .02)); front = L[2] * -d[2] > 0; m0 = max(abs(L[2]), .02); mv = max(abs(d[2]), .02); u = (L * d).sum(); ph = .9 + 2.2 * max(u, 0.)**12
        br = (1 - math.exp(-dep * (1 / m0 + 1 / mv))) * m0 / (m0 + mv) if front else (math.exp(-dep / m0) - math.exp(-dep / mv)) * m0 / (m0 - mv) if abs(m0 - mv) > 1e-3 else dep / m0 * math.exp(-dep / m0)
        for k in range(n): I[k] = I[k] * a + planck(lam[k], 5772.) * def_ * Rg[k, 2] * (.75 + .25 * min(dep, 1.)) * ph * (br * s * .9 + .003) + (1 - a) * planck(lam[k], 90.) * (1 - Rg[k, 2])
        let *= a
    return let


@njit(**J)
def _crater(q, seed, oc):
    """Height of cratered ground at a point of a unit ball."""
    h = .05 * fbm(q[0] * 4, q[1] * 4, q[2] * 4, 60 + seed, min(oc, 7.), .55); f = 3.
    for o in range(int(min(oc, 5.))):
        x, y, z = q[0] * f + 7 * o, q[1] * f, q[2] * f; a, b, c = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
        for i in range(-1, 2):
            for j in range(-1, 2):
                for k in range(-1, 2):
                    A, B, C = a + i, b + j, c + k; r = .20 + .28 * u01(A, B, C, 80 + seed)**2; D = math.sqrt((A + u01(A, B, C, 81) - x)**2 + (B + u01(A, B, C, 82) - y)**2 + (C + u01(A, B, C, 83) - z)**2) / r
                    if D < 1.6: h += r / f * (.55 * (min(D, 1.)**2 - 1) + .28 * math.exp(-((D - 1) / .16)**2)) * .8
        f *= 2.1
    return h


@njit(parallel=True, **J)
def _render(kind, o, D, L, px, LA, spin, E):
    n = len(D); I = np.empty((n, LA.shape[1])); A = np.empty(n)
    for i in prange(n): A[i] = shade(kind, o, D[i], L, px, LA[i], spin, E, I[i])
    return I, A


# ---- the two ways -------------------------------------------------------------------------------------------------------------
def strike_moving(ball, v, t, d, R=1.):
    """Way B, written without any boost: camera still at the origin at time t, looking along d; a ball whose centre is at ball + v t'
    flies by, shortened along v. Light met at distance s left at t - s. Solved along the ray in the camera's own time.
    Returns distance s (nan = miss) and the struck point in the ball's own, unshortened axes."""
    d = np.asarray(d, float); v = np.asarray(v, float); b2 = v @ v; ga = 1 / math.sqrt(1 - b2); ax = v / math.sqrt(b2) if b2 else np.array([1., 0, 0])
    def own(s): q = d * s[:, None] - (ball + v * (t - s)[:, None]); return q + ((ga - 1) * (q @ ax))[:, None] * ax
    z = np.zeros(len(d)); a = own(z); b = own(z + 1) - a                         # the ball's own axes see a straight line in s: first root of |a + b s| = R
    A, B_, C_ = (b * b).sum(1), (a * b).sum(1), (a * a).sum(1) - R * R; q = B_ * B_ - A * C_; s = np.where(q >= 0, (-B_ - np.sqrt(np.maximum(q, 0))) / A, np.nan); s = np.where(s > 0, s, np.nan); return s, own(s)


def view(kind, cam, eye, beta, L, on=(1., 1., 1.), sky=None, ss=4, E=3e-7, spin=0., own_sky=True):
    """XYZ picture. eye: camera at its event, in the frame of the thing. beta: camera velocity there (way A; way B is the same event with the
    thing's velocity -beta). on = aberration, colour, beaming. own_sky: the stars rest with the thing (A) or with the camera (B)."""
    beta = np.asarray(beta, float); B = TILT if kind == 0 else np.eye(3); acc = np.zeros((cam.h * cam.w, 3)); let = np.zeros(cam.h * cam.w); L_ = B @ O.unit(L); e = B @ np.asarray(eye, float)
    for k in range(ss):
        d, _ = cam.grid(1, ((k + .5) / ss, ((k * .618) % 1 + .5 / ss) % 1)); d = d.reshape(-1, 3); q, g = O.to_stars(d, beta * on[0]); g = g if on[0] == 1 else O.to_ship(q, beta)[1]; gc = g**on[1]; gain = g**(4 * on[2]) / gc
        I, A = _render(kind, e, np.ascontiguousarray(q @ B.T), L_, cam.pix * .6, LAM[None] * gc[:, None], spin, E); acc += (I * gain[:, None]) @ WE.T / ss; let += A / ss
    x = acc.reshape(cam.h, cam.w, 3)
    if sky is not None:
        bs = beta if own_sky else beta * 0
        def f(d, k): q, g = O.to_stars(d, bs * on[0]); g = g if on[0] == 1 else O.to_ship(q, bs)[1]; return q, g, np.zeros(g.shape, bool), np.ones(g.shape), np.zeros(d.shape)
        x = x + Y.view(sky, cam, f, on[1], on[2]) * let.reshape(cam.h, cam.w, 1)
    return x


def eye_at(t, miss, beta, cam_moves=True):
    """Event for a straight pass at closest distance `miss` (3-vector): t is the camera's own time before (-) or after closest approach."""
    b = np.asarray(beta, float); return np.asarray(miss, float) + b * t * O.gamma(b)
