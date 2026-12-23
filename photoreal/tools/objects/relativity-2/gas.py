"""Gas feeding the hole, marched along the exact light paths, outside and inside the horizon.

Exact: light paths, the gas's own frequency nu = -p.u on every step, optical depth kappa * nu * Sigma * dMino, the paths of the gas
(circles outside the innermost stable orbit, a free plunge with that orbit's energy and spin momentum inside it).
APPROXIMATE: the gas is grey (glows as a blackbody at its temperature times how opaque it is), off-plane gas moves like the gas in
the plane below it, the temperature law, and all structure, which is noise carried and sheared by the exact flow.

nu needs no Delta either. With A = P - r' and B = K_tot / A (so P + r' = Delta B) for light and for gas,
    Sigma nu = (A_light B_gas + B_light A_gas) / 2 - theta' theta'_gas - (lam - a s^2)(L - a E s^2) / s^2.
"""
import math
import numpy as np
from numba import njit, prange
import hole as H, spectra as S
from noise import noise, fbm, ridge
J = dict(error_model='numpy', cache=True)

BB0, BBN = 1.5, 2400                                         # log10 T table of blackbody XYZ, cd/m2
_t = np.linspace(BB0, 9., BBN); BB = np.log(np.maximum(S.blackbody(10**np.maximum(_t, 2.4)), 1e-300)); BB[_t < 2.4] = -690.


def isco(a):
    z1 = 1 + np.cbrt(1 - a * a) * (np.cbrt(1 + a) + np.cbrt(1 - a)); z2 = math.sqrt(3 * a * a + z1 * z1); return 3 + z2 - math.copysign(math.sqrt((3 - z1) * (3 + z1 + 2 * z2)), a)


class Gas:
    """tau: opacity straight down at the brightest radius. T0: temperature there. A starving hole and a fed
    one differ in this one number (1e-9 against 10)."""
    def __init__(self, a, tau=6., T0=8000., rout=24., thick=.055, seed=5, life=150., inflow=.012):
        self.a = a; self.ri = ri = isco(a); L = H.orbit(ri, a)[1] * .985; E = self._edge(ri, L)
        self.E, self.L = E, L; lo = max(H.rminus(a) * 1.02, .004); r = np.geomspace(ri, lo, 6000); m = np.sqrt(r[1:] * r[:-1]); K = (a * E - L)**2; P = E * (m * m + a * a) - a * L; R = np.sqrt(np.maximum(P * P - (m * m - 2 * m + a * a) * (K + m * m), 1e-9)); A = P + R
        d = -np.diff(r) / R; self.x = np.log(r[::-1]).copy(); f = lambda q: np.concatenate([[0], np.cumsum(q * d)])[::-1]
        self.tab = np.stack([f(a * (L - a * E) + (m * m + a * a) * (K + m * m) / A + R), f(L - a * E + a * (K + m * m) / A)], -1).copy()   # Kerr-Schild time and azimuth since the edge
        self.p = np.array([a, ri, E, L, rout, thick, tau, T0, life, inflow, seed, 1 / math.sqrt(ri**3)])

    def _edge(self, r, L):
        """Energy with which gas of spin momentum L drifts over the edge at 0.4% of the speed of light."""
        a = self.a; lo, hi = .3, 1.2; D = r * r - 2 * r + a * a
        for _ in range(80):
            E = (lo + hi) / 2; P = E * (r * r + a * a) - a * L; R = P * P - D * ((L - a * E)**2 + r * r)
            if R < (4e-3 * r * r)**2: lo = E
            else: hi = E
        return hi


@njit(inline='always', **J)
def gasmove(r, p):
    """Gas energy, spin momentum, A = P - r'."""
    a = p[0]
    if r > p[1]:
        w = r**-1.5; q = 1 / math.sqrt(1 - 3 / r + 2 * a * w); E = (1 - 2 / r + a * w) * q; L = math.sqrt(r) * (1 - 2 * a * w + a * a / (r * r)) * q; return E, L, E * (r * r + a * a) - a * L
    E, L = p[2], p[3]; P = E * (r * r + a * a) - a * L; R = P * P - (r * r - 2 * r + a * a) * ((a * E - L)**2 + r * r); return E, L, P + math.sqrt(max(R, 0.))


@njit(**J)
def body(r, z, ph, t, px, p, X, tab):
    """Opacity per unit length (times unknown scale 1) and temperature. px: size of the smallest wanted detail."""
    a, ri, rout, th, T0, life, seed = p[0], p[1], p[4], p[5], p[7], p[8], int(p[10]); lr = math.log(r)
    if r < ri:
        x = (lr - X[0]) / (X[-1] - X[0]) * (len(X) - 1); i = min(max(int(x), 0), len(X) - 2); f = min(max(x - i, 0.), 1.); t0 = t - (tab[i, 0] * (1 - f) + tab[i + 1, 0] * f); ph = ph - (tab[i, 1] * (1 - f) + tab[i + 1, 1] * f); rl = ri; dr = 0.
    else: t0 = t; rl = r; dr = lr - math.log(ri)
    om = 1 / (rl**1.5 + a); H0 = th * r * (1. if r > ri else (r / ri)**.6) * (1 + .25 * min(r / 12, 1.)); u = z / H0
    if abs(u) > 4.2: return 0., 0.
    dens = 0.; oc = min(max(math.log2(.6 * r / max(px, 1e-4)), 1.), 7.)
    for k in range(2):
        q = t0 / life + .5 * k; n = math.floor(q); age = (q - n - .5) * life; w = math.sin(math.pi * (q - n))**2
        if w < 1e-3: continue
        A = (ph - om * age - 1.9 * dr) / (2 * math.pi); y = dr * 3.2 + p[9] * t0 * 1.; sd = seed + 977 * (int(n) * 2 + k)
        g1 = noise(A * 3, y * 1.3, .15 * u, sd, 3); wx = A + .035 * g1; wy = y + .22 * noise(A * 4, y * 2.1, 4., sd + 3, 4)
        big = fbm(wx * 5, wy * 1.6, .2 * u, sd + 5, min(oc, 4.), .62, 5); th1 = ridge(wx * 9, wy * 3.1, .35 * u, sd + 11, int(min(oc, 6.)), .70, 9); fine = fbm(wx * 22, wy * 11, .8 * u, sd + 19, min(oc, 5.), .68, 22)
        sp = .5 + .5 * math.cos(2 * (ph - om * age) + 5.2 * dr + 1.3 * g1)                                    # two loose waves of shocked gas
        dens += w * math.exp(.62 * big + .42 * fine - .5) * (.10 + 2.6 * th1**2.2) * (.45 + 1.1 * sp**2)
    puff = 1 + .55 * noise(ph * 6 / (2 * math.pi) * 1. , lr * 7, t0 * .02, seed + 71, 6)
    v = u / puff; prof = math.exp(-.5 * v * v) + .035 * math.exp(-abs(v) * 1.1)
    edge = 1 / (1 + math.exp((r - rout * .80) / (rout * .075))); s = (r / ri)**-.9 if r > ri else (r / ri)**1.1
    heat = (r / ri)**-.75 * (1 - .28 * math.exp(-(r / ri - 1) * 1.2)) if r > ri else .72 * (r / ri)**-.12
    return dens * prof * edge * s / (2.5 * H0), T0 * heat * (.80 + .20 * min(dens, 3.)**.6 * 1.05) * (1 + .10 * min(abs(v), 2.))


@njit(inline='always', **J)
def bbx(T, k):
    x = (math.log10(max(T, 1.)) - BB0) / (9. - BB0) * (BBN - 1)
    if x <= 0: return 0.
    i = min(int(x), BBN - 2); f = x - i; return math.exp(BB[i, k] * (1 - f) + BB[i + 1, k] * f)


@njit(**J)
def march(s, d, a, geo, N, o, C, p, X, tab, pix, sw, jit, ref):
    """hole.trace with gas on the way. o: sky direction, E, steps, light let through; C: XYZ of the gas.
    sw = (colour, beaming) switches of the observer's own motion; ref: 0 use the far-away frequency, 1 the falling one."""
    r, f, l, dr, uh = geo; E, L, td, rr, c, sn, cp, sp = H.begin(s, d, a, f, l, dr, r); o[3] = 0.; o[4] = 0.; o[5] = 1.; C[:] = 0.; dark = False
    A2 = a * a
    if E <= 0: dark = True
    # a ray with E <= 0 still crosses gas inside: march with E kept as it is, everything below is written for any E
    K = td * td + (a * E * sn - L / sn)**2; q = K + 2 * a * E * L - A2 * E * E; eta = K - (L - a * E)**2; c1 = A2 * E * E - q; pc = E * A2 - a * L
    if r < 1 / uh and E + pc * uh * uh <= 0: dark = True
    u = 1 / r; v = rr / (r * r); x, y, z = sn * cp, sn * sp, c; f1 = L / sn; mx, my, mz = -(td * c * cp - f1 * sp), -(td * c * sp + f1 * cp), td * sn; ph = 0.; t = s[0, 0]; Tr = 1.; path = 0.; ui, uo = 1 / (p[1] * 1.0), 1 / (p[4] * 1.35)
    for n in range(4000):
        h = 2 / N / math.sqrt(E * E / (1 + u * u) + q / 4 + 4.5 * K * u + 1e-12)
        a1 = u * (c1 + 3 * K * u - 2 * A2 * eta * u * u); w = q + 2 * A2 * E * E * z * z; bx, by, bz = -w * x, -w * y, -w * z + A2 * E * E * z
        ua = u + h / 2 * v + h * h / 8 * a1; xa, ya, za = x + h / 2 * mx + h * h / 8 * bx, y + h / 2 * my + h * h / 8 * by, z + h / 2 * mz + h * h / 8 * bz
        a2 = ua * (c1 + 3 * K * ua - 2 * A2 * eta * ua * ua); w = q + 2 * A2 * E * E * za * za; cx, cy, cz = -w * xa, -w * ya, -w * za + A2 * E * E * za
        ub = u + h * v + h * h / 2 * a2; xb, yb, zb = x + h * mx + h * h / 2 * cx, y + h * my + h * h / 2 * cy, z + h * mz + h * h / 2 * cz
        a3 = ub * (c1 + 3 * K * ub - 2 * A2 * eta * ub * ub); w = q + 2 * A2 * E * E * zb * zb; ex, ey, ez = -w * xb, -w * yb, -w * zb + A2 * E * E * zb
        u1 = u + h * v + h * h / 6 * (a1 + 2 * a2); v1 = v + h / 6 * (a1 + 4 * a2 + a3); end = u1 <= 0; g = h
        if end:
            w = u / (u - u1)
            for _ in range(5):
                H0 = u + w * (h * v + w * (3 * (u1 - u) - h * (2 * v + v1) + w * (2 * (u - u1) + h * (v + v1)))); H1 = h * v + w * (2 * (3 * (u1 - u) - h * (2 * v + v1)) + 3 * w * (2 * (u - u1) + h * (v + v1))); w -= H0 / H1
            g = h * w; u1 = 0.; v1 = -E
        nx, ny, nz = x + h * mx + h * h / 6 * (bx + 2 * cx), y + h * my + h * h / 6 * (by + 2 * cy), z + h * mz + h * h / 6 * (bz + 2 * cz)
        px, py, pz = mx + h / 6 * (bx + 4 * cx + ex), my + h / 6 * (by + 4 * cy + ey), mz + h / 6 * (bz + 4 * cz + ez)
        um = .5 * (u + u1) + g / 8 * (v - v1); vm = 1.5 * (u1 - u) / g - .25 * (v + v1); d0, dm, d1 = _bl(u, -v, E, pc, K, A2), _bl(um, -vm, E, pc, K, A2), _bl(u1, -v1, E, pc, K, A2); dph = -g / 6 * a * (d0 + 4 * dm + d1 - 6 * E)
        # gas
        if Tr > 1e-4 and max(u, u1) > uo and not end:
            hz = p[5] * 1.25 * 5.
            if min(abs(z), abs(nz)) < hz or z * nz < 0:
                # the part of the step inside the slab |cos| < hz
                fa, fb = 0., 1.
                if abs(z) > hz: fa = (abs(z) - hz) / max(abs(z) - (nz if z > 0 else -nz), 1e-12)
                if abs(nz) > hz: fb = 1 - (abs(nz) - hz) / max(abs(nz) - (z if nz > 0 else -z), 1e-12)
                m = 1 + int(min(abs(nz - z) * (fb - fa) / (p[5] * .38) + abs(u1 - u) / max(u, u1) * 9 * (fb - fa) + math.sqrt(q) * h * (fb - fa) * 5, 40.)); dw = (fb - fa) / m
                for j in range(m):
                    w = fa + (j + jit) * dw; uu = H.her(u, v, u1, v1, h, w)
                    if uu <= uo: continue
                    rr_ = 1 / uu; X_, Y_, Z_ = H.her(x, mx, nx, px, h, w), H.her(y, my, ny, py, h, w), H.her(z, mz, nz, pz, h, w); zz = Z_ * rr_
                    vv = v + (v1 - v) * w; k0 = _bl(uu, -vv, E, pc, K, A2); tt = t - w * h * .5 * (_tm(u, -v, d0, E, L, a, z) + _tm(uu, -vv, k0, E, L, a, Z_)); pp = math.atan2(Y_, X_) + ph + dph * w
                    dn, T = body(rr_, zz, pp, tt, max((path + abs(1 / u - rr_)) * pix, rr_ * .004), p, X, tab)
                    if dn <= 0: continue
                    Eg, Lg, Ag = gasmove(rr_, p); s2 = max(1 - Z_ * Z_, 1e-6); Kg = (a * Eg - Lg)**2 + rr_ * rr_; Al = E * rr_ * rr_ + pc - vv * rr_ * rr_
                    # Al = P - r' with r' forwards = +vv r^2 (vv is the backwards slope of u); Bl = (P + r') / Delta = r^2 k0
                    Bl = rr_ * rr_ * k0 * uu * uu; nu = (Al * (Kg / Ag) + Bl * Ag) / 2 - (L - a * E * s2) * (Lg - a * Eg * s2) / s2
                    if nu <= 0: continue
                    x_ = dn * p[6] * nu * h * dw; fr = 1 - math.exp(-x_) if x_ > 1e-6 else x_
                    base = E * (1 - ref) + ref; base = base if base > 1e-9 else 1e-9; go = 1 / base; gs = base / nu; gc = gs * go**sw[0]; ga = go**(4 * (sw[1] - sw[0]))   # hole and gas keep their own shift; the switches act on the observer's part
                    for k in range(3): C[k] += Tr * fr * ga * bbx(gc * T, k)
                    Tr *= 1 - fr
        if not end: t -= g / 6 * (_tm(u, -v, d0, E, L, a, z) + 4 * _tm(um, -vm, dm, E, L, a, za) + _tm(u1, -v1, d1, E, L, a, nz)) if max(u, u1) > uo * .5 else 0.
        path += abs(1 / u - 1 / u1) if not end else 0.; ph += dph
        if end:
            w = g / h; x, y, z = H.her(x, mx, nx, px, h, w), H.her(y, my, ny, py, h, w), H.her(z, mz, nz, pz, h, w); w = 1 / math.sqrt(x * x + y * y + z * z); cp, sp = math.cos(ph), math.sin(ph); o[4] = n + 1; o[5] = Tr
            if not dark: o[0] = (cp * x - sp * y) * w; o[1] = (sp * x + cp * y) * w; o[2] = z * w; o[3] = E
            return
        u, v, x, y, z, mx, my, mz = u1, v1, nx, ny, nz, px, py, pz
        if (v > 0 and u >= uh) or (dark and abs(u - uh) < 2e-4 * uh) or u > 1e5 or Tr < 1e-4: o[4] = n + 1; o[5] = 0. if Tr < 1e-4 else Tr; o[3] = 0.; return


@njit(inline='always', **J)
def _bl(u, v, E, pc, K, A2):
    """(P + r') / Delta for light of energy E; v is u' forwards."""
    p = E + pc * u * u; return K * u * u / (p + v) if v > 0 else (p - v) / (1 - 2 * u + A2 * u * u)
@njit(inline='always', **J)
def _tm(u, v, k, E, L, a, z):
    """Kerr-Schild time per Mino time, forwards: a (L - a E s^2) + (r^2 + a^2)(P + r')/Delta - r'."""
    r2 = 1 / (u * u); return a * (L - a * E * (1 - z * z)) + (r2 + a * a) * k + v * r2


@njit(parallel=True, **J)
def _many(s, D, a, N, uh, p, X, tab, pix, sw, jit, ref):
    n = D.shape[0]; o = np.empty((n, 6)); C = np.empty((n, 3)); r, f, l, _, _, dr = H.ks(s[0, 1], s[0, 2], s[0, 3], a)
    for i in prange(n): march(s, D[i], a, (r, f, l, dr, uh), N, o[i], C[i], p, X, tab, pix, sw, jit[i], ref)
    return o, C


def look(s, d, G, N=40, pix=1e-3, colour=1., beaming=1., seed=0, ref=0., still=None):
    """-> sky directions, g, dark, light let through, gas light (XYZ, cd/m2)."""
    d = np.asarray(d, float); sh = d.shape[:-1]; D = d.reshape(-1, 3); j = np.random.default_rng(seed).random(len(D)); o, C = _many(s, D, G.a, N, 1 / H.rplus(G.a), G.p, G.x, G.tab, pix, np.array([colour, beaming]), j, ref); E = o[:, 3].reshape(sh); k = E <= 0
    return o[:, :3].reshape(d.shape), np.where(k, 0, 1 / np.where(k, 1, E)), k, o[:, 5].reshape(sh), C.reshape(sh + (3,))
