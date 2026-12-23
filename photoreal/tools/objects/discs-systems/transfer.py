"""Light in a disc.

Truth here is Monte Carlo on a spherical grid (dust temperature, and light scattered two or more times) plus a direct march of
every camera ray for starlight scattered once, thermal light and absorption. EXACT up to noise and grid: single scattering,
absorption, energy balance. APPROXIMATE: multiply scattered light is stored as mean intensity and flux only (as one smooth lobe
per cell); both grain sizes share one temperature; a slab formula gives millimetre self-scattering.
"""
import glob
import math
import os
import numpy as np
from numba import njit, prange

def _drop_stale_cache():
    # Numba's disk cache sees changes in this file only, but `dens` from field.py is compiled into these functions.
    here = os.path.dirname(os.path.abspath(__file__)); new = os.path.getmtime(os.path.join(here, 'field.py'))
    for f in glob.glob(os.path.join(here, '__pycache__', 'transfer.*.nb[ic]')):
        if os.path.getmtime(f) < new: os.remove(f)


_drop_stale_cache()
from field import dens, step_size, surface, AUCM, H100, FLARE, HL, RIN, ROUT, RC, WT, WR, WWID, RHOENV, NOISE
import dust
from core import H, KB, C, SB, LSUN, RSUN, AU, TSUN

HK = H / KB


@njit(cache=True, inline='always')
def planck(nu, t):
    """erg/s/cm2/Hz/sr."""
    x = HK * nu / t
    if x > 500: return 0.0
    return 1.4745e-47 * nu**3 / math.expm1(x)


class Grid:
    """Cell-averaged densities on (r, theta, phi), refined at the inner edge and at the midplane."""

    def __init__(self, F, nr=150, nt=96, nf=1, samples=6):
        P = F[0]; self.F = F
        a = P[RIN] * 0.75; b = P[ROUT]
        n1 = nr // 5
        inner = a + (P[RIN] * 2 - a) * np.linspace(0, 1, n1 + 1); outer = np.geomspace(P[RIN] * 2, b, nr - n1 + 1)
        self.r = np.concatenate([inner, outer[1:]])
        hr = P[H100] * (P[RC] * 0.3 / 100)**P[FLARE] / (P[RC] * 0.3)
        u = np.linspace(-1, 1, nt + 1); k = np.arcsinh(math.pi / 2 / (0.35 * hr))
        self.th = math.pi / 2 + 0.35 * hr * np.sinh(k * u); self.th[0], self.th[-1] = 0, math.pi
        self.ph = np.linspace(0, 2 * math.pi, nf + 1)
        self.rho = _fill(*F, self.r, self.th, self.ph, samples)

    @property
    def shape(self): return self.rho.shape[:3]


@njit(cache=True, parallel=True)
def _fill(P, GAP, SPI, ARC, CPD, r, th, ph, ns):
    nr, nt, nf = len(r) - 1, len(th) - 1, len(ph) - 1
    out = np.zeros((nr, nt, nf, 2))
    for i in prange(nr):
        for j in range(nt):
            for k in range(nf):
                a = b = 0.0
                for q in range(ns * ns):
                    ra = r[i] + (r[i + 1] - r[i]) * ((q % ns) + 0.5) / ns; t = th[j] + (th[j + 1] - th[j]) * ((q // ns) + 0.5) / ns
                    f = ph[k] + (ph[k + 1] - ph[k]) * ((q * 0.618034) % 1.0)
                    u, v = dens(P, GAP, SPI, ARC, CPD, ra * math.sin(t) * math.cos(f), ra * math.sin(t) * math.sin(f), ra * math.cos(t))
                    a += u; b += v
                out[i, j, k, 0] = a / ns**2; out[i, j, k, 1] = b / ns**2
    return out


@njit(cache=True)
def _walk(r, th, ct2, ph, x, y, z, dx, dy, dz, i, j, k):
    """Distance to the next cell wall and the cell beyond it. ct2 = sign(cos) cos^2 of the theta walls."""
    nr, nt, nf = len(r) - 1, len(th) - 1, len(ph) - 1
    b = x*dx + y*dy + z*dz; rr = x*x + y*y + z*z
    best = 1e30; ni, nj, nk = i, j, k
    c = rr - r[i + 1]**2; d = b*b - c
    if d > 0:
        t = -b + math.sqrt(d)
        if t < best and t > 0: best = t; ni, nj, nk = i + 1, j, k
    if b < 0:
        c = rr - r[i]**2; d = b*b - c
        if d > 0:
            t = -b - math.sqrt(d)
            if 0 < t < best: best = t; ni, nj, nk = i - 1, j, k
    for s in range(2):
        jj = j + s
        if jj == 0 or jj == nt: continue
        w = ct2[jj]
        if abs(w) < 1e-12:
            if dz != 0:
                t = -z / dz
                if 1e-13 * r[i + 1] < t < best: best = t; ni, nj, nk = i, j + (1 if s else -1), k
            continue
        m = abs(w); A = dz*dz - m; B = z*dz - m*b; Q = z*z - m*rr
        D = B*B - A*Q
        if D < 0 or A == 0: continue
        D = math.sqrt(D)
        for sg in range(2):
            t = (-B + (D if sg else -D)) / A
            if 1e-12 * r[i + 1] < t < best and (z + t*dz) * w > 0: best = t; ni, nj, nk = i, j + (1 if s else -1), k
    if nf > 1:
        for s in range(2):
            p = ph[k + s]; cs, sn = math.cos(p), math.sin(p)
            de = dy*cs - dx*sn
            if de != 0:
                t = (x*sn - y*cs) / de
                if 1e-12 * r[i + 1] < t < best and (x + t*dx)*cs + (y + t*dy)*sn > 0: best = t; ni, nj, nk = i, j, (k + (1 if s else -1)) % nf
    return best, ni, nj, nk


@njit(cache=True)
def _locate(r, th, ph, x, y, z):
    rr = math.sqrt(x*x + y*y + z*z)
    i = np.searchsorted(r, rr) - 1; j = np.searchsorted(th, math.acos(max(-1.0, min(1.0, z / rr)))) - 1
    k = int((math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * (len(ph) - 1))
    return min(max(i, 0), len(r) - 2), min(max(j, 0), len(th) - 2), min(k, len(ph) - 2)


@njit(cache=True)
def _turn(dx, dy, dz, g):
    """New direction after a Henyey-Greenstein scattering."""
    u = np.random.random()
    c = 2*u - 1 if abs(g) < 1e-4 else (1 + g*g - ((1 - g*g) / (1 - g + 2*g*u))**2) / (2*g)
    c = max(-1.0, min(1.0, c)); s = math.sqrt(1 - c*c); f = 2 * math.pi * np.random.random(); cf, sf = math.cos(f), math.sin(f)
    if abs(dz) > 0.99999: return s*cf, s*sf, c * (1 if dz > 0 else -1)
    q = math.sqrt(1 - dz*dz)
    return s * (dx*dz*cf - dy*sf) / q + dx*c, s * (dy*dz*cf + dx*sf) / q + dy*c, -s*cf*q + dz*c


@njit(cache=True, parallel=True)
def scatter_mc(rho, r, th, ph, opt, packets, threads, seed):
    """Light scattered at least once: mean intensity and flux per cell for a star of unit luminosity (per 4 pi au^2).
    opt rows: k_abs, k_sca, g per grain population. Returns J and H (r, theta, phi parts)."""
    nr, nt, nf = rho.shape[:3]
    acc = np.zeros((threads, nr, nt, nf, 4)); ct2 = np.cos(th) * np.abs(np.cos(th))
    esc = np.zeros(threads); sky = np.zeros((threads, 20))               # escaped scattered light by cos(view angle)
    for q in prange(threads):
        np.random.seed(seed + q)
        for n in range(packets // threads):
            # Stratified start: half the packets aim at the dense half of the disc, with weights.
            if np.random.random() < 0.5: mu = 2 * np.random.random() - 1
            else: mu = 0.5 * (2 * np.random.random() - 1)
            w = 1 / (0.5 + (1.0 if abs(mu) < 0.5 else 0.0))
            f = 2 * math.pi * np.random.random(); s = math.sqrt(1 - mu*mu)
            dx, dy, dz = s * math.cos(f), s * math.sin(f), mu
            e = r[0] * 1.0000001; x, y, z = e*dx, e*dy, e*dz
            i, j, k = _locate(r, th, ph, x, y, z); order = 0
            # First flight: force an interaction so thin parts are sampled too.
            tau = 0.0; ii, jj, kk, xx, yy, zz = i, j, k, x, y, z
            while True:
                t, a, b, c = _walk(r, th, ct2, ph, xx, yy, zz, dx, dy, dz, ii, jj, kk)
                tau += t * AUCM * (rho[ii, jj, kk, 0] * (opt[0, 0] + opt[0, 1]) + rho[ii, jj, kk, 1] * (opt[1, 0] + opt[1, 1]))
                xx += t*dx; yy += t*dy; zz += t*dz; ii, jj, kk = a, b, c
                if ii >= nr or ii < 0 or tau > 60: break
            if tau < 1e-9: esc[q] += w; continue
            p = -math.expm1(-tau); esc[q] += w * (1 - p); w *= p
            need = -math.log1p(-np.random.random() * p)
            while True:
                es, el = rho[i, j, k, 0] * AUCM, rho[i, j, k, 1] * AUCM
                ks, kl = es * (opt[0, 0] + opt[0, 1]), el * (opt[1, 0] + opt[1, 1]); kt = ks + kl
                t, a, b, c = _walk(r, th, ct2, ph, x, y, z, dx, dy, dz, i, j, k)
                hit = kt * t >= need
                if hit: t = need / kt
                if order > 0:
                    mx, my, mz = x + 0.5*t*dx, y + 0.5*t*dy, z + 0.5*t*dz
                    R = math.sqrt(mx*mx + my*my) + 1e-30; rr = math.sqrt(R*R + mz*mz)
                    dr = (mx*dx + my*dy + mz*dz) / rr; df = (my*dx - mx*dy) / -R; dt = ((mx*dx + my*dy) * mz / R - R*dz) / rr
                    # Deposit the exact mean along the path, not the end value.
                    acc[q, i, j, k, 0] += w*t; acc[q, i, j, k, 1] += w*t*dr; acc[q, i, j, k, 2] += w*t*dt; acc[q, i, j, k, 3] += w*t*df
                x += t*dx; y += t*dy; z += t*dz
                if hit:
                    ss, sl = es * opt[0, 1], el * opt[1, 1]
                    w *= (ss + sl) / kt; order += 1
                    if w < 0.02:
                        if np.random.random() < 0.25: w *= 4
                        else: break
                    g = opt[0, 2] if np.random.random() * (ss + sl) < ss else opt[1, 2]
                    dx, dy, dz = _turn(dx, dy, dz, g); need = -math.log(np.random.random())
                else:
                    need -= kt * t; i, j, k = a, b, c
                    if i >= nr:
                        esc[q] += w
                        if order > 0: sky[q, min(int((dz + 1) * 10), 19)] += w
                        break
                    if i < 0:                                                # across the empty centre
                        bb = x*dx + y*dy + z*dz; t = -2*bb
                        x += t*dx; y += t*dy; z += t*dz; m = 1.0000001 * r[0] / math.sqrt(x*x + y*y + z*z); x *= m; y *= m; z *= m
                        i, j, k = _locate(r, th, ph, x, y, z)
    tot = acc.sum(0)
    for i in prange(nr):
        for j in range(nt):
            v = (r[i+1]**3 - r[i]**3) / 3 * (math.cos(th[j]) - math.cos(th[j+1])) * (2 * math.pi / nf)
            tot[i, j] /= v * packets
    return tot, esc.sum() / packets, sky.sum(0) / packets * 10             # per unit cos, for unit luminosity


@njit(cache=True, parallel=True)
def temperature_mc(rho, r, th, lam_nu, dnu, kabs, ksca, gg, star_cdf, tgrid, em_tab, cdf_tab, lstar, T0, packets, threads, seed):
    """One Lucy (1999) iteration with absorption and re-emission at the current temperatures. kabs[pop, nu]. Axisymmetric.
    Returns absorbed power per gram-weighted cell as a new temperature."""
    nr, nt = rho.shape[:2]; nn = len(lam_nu)
    ab = np.zeros((threads, nr, nt)); hits = np.zeros((threads, nr, nt)); ct2 = np.cos(th) * np.abs(np.cos(th)); ph = np.array([0.0, 2 * math.pi])
    cell = np.zeros((nr, nt, 2))
    for q in prange(threads):
        np.random.seed(seed + q)
        for n in range(packets // threads):
            mu = 2 * np.random.random() - 1; s = math.sqrt(1 - mu*mu); f = 2 * math.pi * np.random.random()
            dx, dy, dz = s*math.cos(f), s*math.sin(f), mu; e = r[0] * 1.0000001; x, y, z = e*dx, e*dy, e*dz
            i, j, k = _locate(r, th, ph, x, y, z); u = np.searchsorted(star_cdf, np.random.random()); u = min(u, nn - 1)
            need = -math.log(np.random.random()); hops = 0
            while hops < 20000:
                es, el = rho[i, j, 0, 0] * AUCM, rho[i, j, 0, 1] * AUCM
                ka = es * kabs[0, u] + el * kabs[1, u]; ks = es * ksca[0, u] + el * ksca[1, u]; kt = ka + ks
                t, a, b, c = _walk(r, th, ct2, ph, x, y, z, dx, dy, dz, i, j, 0)
                hit = kt * t >= need
                if hit: t = need / kt
                ab[q, i, j] += ka * t; hits[q, i, j] += 1
                x += t*dx; y += t*dy; z += t*dz
                if hit:
                    hops += 1
                    if np.random.random() * kt < ka:                          # absorbed: leaves again with the local spectrum
                        it = min(max(np.searchsorted(tgrid, T0[i, j]) - 1, 0), len(tgrid) - 2)
                        pop = 0 if np.random.random() * (es * em_tab[0, it] + el * em_tab[1, it]) < es * em_tab[0, it] else 1
                        u = min(np.searchsorted(cdf_tab[pop, it], np.random.random()), nn - 1)
                        dx, dy, dz = _turn(dx, dy, dz, 0.0)
                    else:
                        g = gg[0, u] if np.random.random() * ks < es * ksca[0, u] else gg[1, u]
                        dx, dy, dz = _turn(dx, dy, dz, g)
                    need = -math.log(np.random.random())
                else:
                    need -= kt * t; i, j = a, b
                    if i >= nr: break
                    if i < 0:
                        bb = x*dx + y*dy + z*dz; t = -2*bb
                        x += t*dx; y += t*dy; z += t*dz; m = 1.0000001 * r[0] / math.sqrt(x*x + y*y + z*z); x *= m; y *= m; z *= m
                        i, j, k = _locate(r, th, ph, x, y, z)
    tot = ab.sum(0); T = np.zeros((nr, nt)); lum = lstar * 3.828e33 / packets
    for i in prange(nr):
        for j in range(nt):
            v = 2 * math.pi * (r[i+1]**3 - r[i]**3) / 3 * (math.cos(th[j]) - math.cos(th[j+1])) * AUCM**3
            a, b = rho[i, j, 0, 0], rho[i, j, 0, 1]
            if a + b <= 0: continue
            want = tot[i, j] * lum / v                                        # erg/s/cm3 = 4 pi sum rho k B
            lo, hi = 0, len(tgrid) - 1
            while hi - lo > 1:
                m = (lo + hi) // 2
                if a * em_tab[0, m] + b * em_tab[1, m] < want: lo = m
                else: hi = m
            l0, l1 = a * em_tab[0, lo] + b * em_tab[1, lo], a * em_tab[0, hi] + b * em_tab[1, hi]
            f = min(max((want - l0) / (l1 - l0), 0.0), 1.0)
            T[i, j] = tgrid[lo] * (tgrid[hi] / tgrid[lo])**f
    return T, hits.sum(0)


class Thermal:
    """Dust temperature from starlight by iteration. `grid` must have one azimuth cell."""

    def __init__(self, grid, lum, teff, a_max=1000.0, packets=400000, rounds=4, floor=8.0, seed=5, keep=None):
        lam = np.geomspace(0.12, 3000, 46); nu = C * 1e6 / lam
        opt = np.array([dust.optics(l, a_max) for l in lam])                  # [nu, pop, 3]
        ka, ks, g = opt[:, :, 0].T.copy(), opt[:, :, 1].T.copy(), opt[:, :, 2].T.copy()
        dnu = np.abs(np.gradient(nu)); T = np.geomspace(2.7, 2000, 260)
        B = np.array([[planck(n, t) for n in nu] for t in T])
        em = np.array([4 * math.pi * (B * ka[p] * dnu).sum(1) for p in range(2)])
        cdf = np.array([np.cumsum(B * ka[p] * dnu, 1) / (B * ka[p] * dnu).sum(1)[:, None] for p in range(2)])
        s = np.array([planck(n, teff) for n in nu]) * dnu; star = np.cumsum(s) / s.sum()
        rm = np.sqrt(grid.r[1:] * grid.r[:-1])
        self.T = np.repeat(np.clip(200 * lum**0.25 * rm**-0.5, 10, 1500)[:, None], grid.rho.shape[1], 1)
        self.history = []
        for k in range(rounds):
            n = packets * (4 if k == rounds - 1 else 1)
            new, hits = temperature_mc(grid.rho, grid.r, grid.th, nu, dnu, ka, ks, g, star, T, em, cdf, lum, self.T, n, 4, seed + 100 * k)
            self.history.append(float(np.median(np.abs(new[new > 3] / self.T[new > 3] - 1))))
            # A passive disc carries no net flux deep inside, so below the last well-sampled layer T is constant (diffusion limit).
            mid = new.shape[1] // 2
            for j in range(1, mid):
                bad = hits[:, j] < 60; new[bad, j] = new[bad, j - 1]
                bad = hits[:, -1 - j] < 60; new[bad, -1 - j] = new[bad, -j]
            self.T = np.maximum(new, floor)
        self.grid = grid

    def smooth(self):
        """Average neighbours where few packets went. A 5 x 5 mean in log T."""
        from scipy.ndimage import uniform_filter
        return np.exp(uniform_filter(np.log(self.T), (3, 5), mode='nearest'))


def slab_t(r, z, h, lum, floor=8.0):
    """The cheap version: midplane 88 L^1/4 r^-0.41 K under a skin at 300 L^1/4 r^-0.37 K. Fitted to `Thermal` (see cost.py for the
    error left). The common 150 r^-1/2 midplane runs 27 to 54 % hotter than the Monte Carlo result."""
    mid = np.maximum(88 * lum**0.25 * r**-0.41, floor); top = np.maximum(300 * lum**0.25 * r**-0.37, floor)
    q = np.clip((np.abs(z) / h - 1.2) / 3.2, 0, 1)
    return mid + (top - mid) * np.sin(0.5 * np.pi * q)**2


@njit(cache=True, parallel=True)
def star_columns(P, GAP, SPI, ARC, CPD, r, th, nf, seg):
    """Columns of small and large grains from the star to (r, theta, phi) nodes, g/cm2. Integrated along true radii."""
    nr, nt = len(r), len(th); out = np.zeros((nr, nt, nf, 2), np.float32)
    for j in prange(nt):
        st, ct = math.sin(th[j]), math.cos(th[j])
        for k in range(nf):
            f = 2 * math.pi * k / nf; dx, dy = st * math.cos(f), st * math.sin(f); a = b = 0.0
            for i in range(1, nr):
                d = (r[i] - r[i-1]) / seg
                for q in range(seg):
                    e = r[i-1] + (q + 0.5) * d; u, v = dens(P, GAP, SPI, ARC, CPD, e*dx, e*dy, e*ct); a += u*d; b += v*d
                out[i, j, k, 0] = a * AUCM; out[i, j, k, 1] = b * AUCM
    return out


@njit(cache=True)
def _lookup(tab, r, th, lr, x, y, z, out):
    """Trilinear read of a node table [r, theta, phi, n]; r spacing is arbitrary."""
    nf = tab.shape[2]; rr = math.sqrt(x*x + y*y + z*z)
    i = np.searchsorted(r, rr) - 1; i = min(max(i, 0), len(r) - 2)
    a = min(max((rr - r[i]) / (r[i+1] - r[i]), 0.0), 1.0)
    t = math.acos(max(-1.0, min(1.0, z / rr))); j = np.searchsorted(th, t) - 1; j = min(max(j, 0), len(th) - 2)
    b = min(max((t - th[j]) / (th[j+1] - th[j]), 0.0), 1.0)
    if nf > 1:
        f = (math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * nf; k = int(f); c = f - k; k %= nf; k1 = (k + 1) % nf
    else: k = k1 = 0; c = 0.0
    for n in range(tab.shape[3]):
        out[n] = ((1-a) * ((1-b) * ((1-c) * tab[i, j, k, n] + c * tab[i, j, k1, n]) + b * ((1-c) * tab[i, j+1, k, n] + c * tab[i, j+1, k1, n]))
                  + a * ((1-b) * ((1-c) * tab[i+1, j, k, n] + c * tab[i+1, j, k1, n]) + b * ((1-c) * tab[i+1, j+1, k, n] + c * tab[i+1, j+1, k1, n])))


@njit(cache=True, inline='always')
def hg(c, g):
    d = 1 + g*g - 2*g*c
    return (1 - g*g) / (12.566370614359172 * d * math.sqrt(d))


@njit(cache=True)
def slab_j(tau, t, w):
    """Mean intensity over B at depth tau inside an isothermal slab of thickness t and scattering share w (Miyake & Nakagawa 1993)."""
    e = math.sqrt(max(1 - w, 1e-9)); s = 1.7320508 * e
    return 1 - (math.exp(-s*tau) + math.exp(-s*max(t - tau, 0.0))) / (math.exp(-s*t) * (1 - e) + 1 + e)


@njit(cache=True, parallel=True)
def march(P, GAP, SPI, ARC, CPD, eye, dirs, opt, nus, star, cr, cth, col, mr, mth, ms, tr, tth, T, fine, thin, thermal, scat, tmax):
    """Every ray through the disc. dirs [n, 3]. Per band b: opt[b, pop, 3], star[b] = L_nu/(4 pi au^2) in erg/s/cm2/Hz.
    ms [band, r, th, ph, 4] from scatter_mc at cell centres (mr, mth), T [r, th, 1, 1] at (tr, tth). Returns I_nu and transmission."""
    n = dirs.shape[0]; nb = opt.shape[0]
    I = np.zeros((n, nb)); Tr = np.ones((n, nb)); steps = np.zeros(n)
    for q in prange(n):
        dx, dy, dz = dirs[q, 0], dirs[q, 1], dirs[q, 2]; x, y, z = eye[0], eye[1], eye[2]
        b = x*dx + y*dy + z*dz; D = b*b - (x*x + y*y + z*z - P[ROUT]**2)
        if D <= 0: continue
        D = math.sqrt(D); t = max(-b - D, 0.0); end = min(-b + D, tmax[q])
        c2 = np.zeros(2); m4 = np.zeros(4); tt = np.zeros(1); tau = np.zeros(nb); ns = 0
        while t < end and ns < 6000:
            px, py, pz = x + t*dx, y + t*dy, z + t*dz
            ds = min(step_size(P, GAP, CPD, px, py, pz, fine, thin), end - t)
            # Step from the midpoint's scale, so entering a thin layer is noticed.
            ds = min(ds, 1.5 * step_size(P, GAP, CPD, px + ds*dx, py + ds*dy, pz + ds*dz, fine, thin) + 1e-6)
            px += 0.5*ds*dx; py += 0.5*ds*dy; pz += 0.5*ds*dz; t += ds; ns += 1
            s, l = dens(P, GAP, SPI, ARC, CPD, px, py, pz)
            if s + l <= 0: continue
            r2 = px*px + py*py + pz*pz; rr = math.sqrt(r2); ca = (px*dx + py*dy + pz*dz) / rr     # light goes outward, then along -d
            R = math.sqrt(px*px + py*py) + 1e-12
            if scat:
                _lookup(col, cr, cth, cr, px, py, pz, c2); c2[0] = math.exp(c2[0]); c2[1] = math.exp(c2[1])
            if thermal: _lookup(T, tr, tth, tr, px, py, pz, tt)
            done = True; path = ds * AUCM
            for a in range(nb):
                o = opt[a]; ks, kl = s * (o[0, 0] + o[0, 1]), l * (o[1, 0] + o[1, 1]); kt = (ks + kl) * path
                ss, sl = s * o[0, 1], l * o[1, 1]; src = 0.0
                if scat:
                    f = star[a] / r2 * math.exp(-min(c2[0] * (o[0, 0] + o[0, 1]) + c2[1] * (o[1, 0] + o[1, 1]), 700.0))
                    src += f * (ss * hg(-ca, o[0, 2]) + sl * hg(-ca, o[1, 2]))
                    _lookup(ms[a], mr, mth, mr, px, py, pz, m4)
                    # Direction from the source to the eye is -d.
                    dr = -ca; df = (py*dx - px*dy) / R; dt = -((px*dx + py*dy) * pz / R - R*dz) / rr
                    # The stored field is taken as a Henyey-Greenstein lobe about its own flux, sharpness |H|/J. Scattering it
                    # with parameter g gives, exactly, a lobe of sharpness g |H|/J: always positive, light conserved.
                    j = math.exp(m4[0])
                    if j > 1e-25:
                        m4[1] *= j; m4[2] *= j; m4[3] *= j
                        H = math.sqrt(m4[1]**2 + m4[2]**2 + m4[3]**2); c = (m4[1]*dr + m4[2]*dt + m4[3]*df) / H if H > 0 else 0.0
                        q0 = min(H / j, 0.98)
                        src += star[a] * j * 12.566370614359172 * (ss * hg(c, o[0, 2] * q0) + sl * hg(c, o[1, 2] * q0))
                if thermal:
                    B = planck(nus[a], max(tt[0], 3.0))
                    if thin and l > 0 and o[1, 1] > 0.5 * o[1, 0]:
                        # Scattered thermal light among large grains: a slab along the local vertical.
                        sm, lg, _ = surface(P, GAP, SPI, ARC, R, math.atan2(py, px)); w = sl * (1 - o[1, 2]) + ss * (1 - o[0, 2])
                        ab = s * o[0, 0] + l * o[1, 0]; w = w / (w + ab)
                        tv = (lg * (o[1, 0] + o[1, 1] * (1 - o[1, 2])) + sm * o[0, 0]) ; hl = P[H100] * (R / 100)**P[FLARE] * P[HL]
                        dep = 0.5 * tv * math.erfc(abs(pz) / (1.41421356 * hl))
                        src += B * (ab + (ss + sl) * slab_j(dep, tv, w))
                    else: src += B * (s * o[0, 0] + l * o[1, 0])
                g = -math.expm1(-kt) / kt if kt > 1e-8 else 1.0
                I[q, a] += math.exp(-tau[a]) * src * path * g; tau[a] += kt
                if tau[a] < (14.0 if scat or thermal else 80.0): done = False
            if done: break
        for a in range(nb): Tr[q, a] = math.exp(-tau[a])
        steps[q] = ns
    return I, Tr, steps


class Camera:
    """A pinhole with `up`; fov is the full horizontal angle in degrees."""

    def __init__(self, eye, target=(0, 0, 0), up=(0, 0, 1), fov=30.0, width=800, height=500, ss=1):
        self.eye = np.array(eye, float); f = np.array(target, float) - self.eye; f /= np.linalg.norm(f)
        r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
        self.f, self.r, self.u = f, r, u; self.w, self.h, self.ss = width, height, ss
        self.scale = 2 * math.tan(math.radians(fov) / 2) / width               # tangent units per pixel

    def dirs(self):
        n = self.ss; X = (np.arange(self.w * n) + 0.5) / n - self.w / 2; Y = self.h / 2 - (np.arange(self.h * n) + 0.5) / n
        x, y = np.meshgrid(X * self.scale, Y * self.scale)
        d = self.f + x[..., None] * self.r + y[..., None] * self.u
        return (d / np.linalg.norm(d, axis=-1, keepdims=True)).reshape(-1, 3)

    def project(self, p):
        """Pixel coordinates of a point and its distance along the axis."""
        v = np.asarray(p, float) - self.eye; z = v @ self.f
        return v @ self.r / z / self.scale + self.w / 2, self.h / 2 - v @ self.u / z / self.scale, z

    def down(self, a):
        n = self.ss
        return a.reshape(self.h, n, self.w, n, -1).mean((1, 3))


class Scene:
    """A disc with its light worked out in chosen bands (um)."""

    def __init__(self, F, lum, teff, bands, a_max=1000.0, nf=1, packets=1000000, thermal=True, scat=True, t_packets=150000, thin=None, floor=8.0, verbose=False):
        self.F, self.lum, self.teff, self.um = F, lum, teff, np.array(bands, float)
        self.nu = C * 1e6 / self.um; self.opt = np.array([dust.optics(u, a_max) for u in bands]); P = F[0]
        self.rstar = math.sqrt(lum) * (TSUN / teff)**2                         # Rsun
        # Flux at 1 au from a round black body, erg/s/cm2/Hz.
        self.star = np.array([math.pi * planck(n, teff) for n in self.nu]) * (self.rstar * RSUN / AU)**2
        self.scat, self.thermal = scat, thermal; self.thin = bool(np.max(self.um) > 20) if thin is None else thin
        g1 = Grid(F, 110, 72, 1)
        if thermal:
            th = Thermal(g1, lum, teff, a_max, packets=t_packets, floor=floor); self.th = th
            self.tr, self.tt = np.sqrt(g1.r[1:] * g1.r[:-1]), 0.5 * (g1.th[1:] + g1.th[:-1]); self.T = th.smooth()[:, :, None, None]
        else: self.tr, self.tt, self.T = np.array([1., 2.]), np.array([0., 3.]), np.full((2, 2, 1, 1), 10.0)
        if scat:
            nfc = 1 if nf == 1 else max(nf * 2, 128)
            hr = P[H100] * (P[RC] * 0.3 / 100)**P[FLARE] / (P[RC] * 0.3)
            self.cr = np.concatenate([np.linspace(P[RIN] * 0.6, P[RIN] * 2, 60), np.geomspace(P[RIN] * 2, P[ROUT], 330 if nf == 1 else 240)[1:]])
            m = 288 if nf == 1 else 160; u = np.linspace(-1, 1, m + 1); k = np.arcsinh(math.pi / 2 / (0.7 * hr))
            self.cth = math.pi / 2 + 0.7 * hr * np.sinh(k * u); self.cth[0], self.cth[-1] = 1e-4, math.pi - 1e-4
            self.col = np.log(star_columns(*F, self.cr, self.cth, nfc, 3 if nf == 1 else 2) + 1e-12)      # read in log, like J
            g = Grid(F, 180, 120, 1, 5) if nf == 1 else Grid(F, 110, 80, nf, 3)
            self.mr, self.mt = np.sqrt(g.r[1:] * g.r[:-1]), 0.5 * (g.th[1:] + g.th[:-1]); out = []
            self.escape, self.sky = [], []
            for b in range(len(bands)):
                t, e, sk = scatter_mc(g.rho, g.r, g.th, g.ph, self.opt[b], packets, 4, 11 + b); self.escape.append(e); self.sky.append(sk)
                if nf > 1: t = 0.5 * (t + np.roll(t, 1, 2))                    # cells to nodes in azimuth
                out.append(t)
            # The track-length sum gives 4 pi au^2 J for unit luminosity; star[] already carries 1/(4 pi au^2).
            # Kept as log J and flux over J: the field falls exponentially into opaque layers, which linear reading would overfill.
            out = np.array(out); j = np.maximum(out[..., :1], 1e-30); self.ms = np.concatenate([np.log(j), out[..., 1:] / j], -1)
            if nf > 1:                                                        # few packets per cell in 3D: smooth over neighbours
                from scipy.ndimage import gaussian_filter
                self.ms = gaussian_filter(self.ms, (0, 1.0, 1.0, 1.2, 0), mode=('nearest', 'nearest', 'nearest', 'wrap', 'nearest'))
        else:
            self.cr, self.cth, self.col = np.array([1., 2.]), np.array([0., 3.]), np.zeros((2, 2, 1, 2), np.float32)
            self.mr, self.mt, self.ms = np.array([1., 2.]), np.array([0., 3.]), np.full((len(bands), 2, 2, 1, 4), -99.0)

    def render(self, cam, fine=0.25, tmax=None):
        """I_nu [h, w, band] in erg/s/cm2/Hz/sr, transmission, mean steps per ray."""
        d = cam.dirs(); tm = np.full(len(d), 1e30) if tmax is None else tmax
        I, T, n = march(*self.F, cam.eye, d, self.opt, self.nu, self.star, self.cr, self.cth, self.col, self.mr, self.mt, self.ms, self.tr, self.tt, self.T,
                        fine, self.thin, self.thermal, self.scat, tm)
        self.steps = n
        return cam.down(I), cam.down(T)

    def star_seen(self, cam):
        """The star's share of light that reaches the camera, per band, and its solid angle in pixels."""
        d = -cam.eye / np.linalg.norm(cam.eye); L = np.linalg.norm(cam.eye)
        _, T, _ = march(*self.F, cam.eye, d[None], self.opt, self.nu, self.star, self.cr, self.cth, self.col, self.mr, self.mt, self.ms, self.tr, self.tt, self.T,
                        0.1, self.thin, False, False, np.array([L - 0.3 * self.F[0][RIN]]))
        return T[0], math.pi * (self.rstar * RSUN / AU / L / cam.scale)**2
