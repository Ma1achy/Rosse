"""One made-up barred spiral, Milky Way sized. The same march draws it from outside and, from the Sun's place, as the sky.
kpc, scene axes of the renderer (Sun at +x, rotation towards +y). Real spectra per part; the shapes are invented.

Parts: old stars, young stars, cool and warm dust glow, glowing hydrogen and its companions as lines, dust in front of all.
Loss by dust = absorption + backward scattering (spectra.absorption); light scattered back in is left out. APPROXIMATE.
Total light is fixed first and the shapes are scaled to it, so detail never adds light.
"""
import math, os
import numpy as np
from numba import njit, prange
import spectra as S, units as U
from noise import noise, fbm, ridge, u01, F
import observer as O

HALF, N = 18., 3600                                       # face-on maps: +-18 kpc
SUN = np.array([8.2, 0., .02])
H = dict(old=.30, young=.055, dust=.085, hii=.045)
L_OLD, L_YOUNG, L_COOL, L_WARM = 2.0e4, 7.0e3, 7.0e3, 7.0e3    # 1e6 Lsun: r-band, r-band, bolometric, bolometric (PRIOR, Milky Way like)
BULGE = .26                                               # share of the old light
TAU_SUN = 1.0 / 1.086                                     # V extinction per kpc in the plane at the Sun (the renderer's A0)
# lines: rest um, radiance relative to H alpha for a normal metal-rich region (PRIOR for the infrared ones)
LINES = np.array([[.65646, 1.], [.65853, .33], [.48627, .35], [.50082, .22], [.37284, .55], [.67179, .16], [.67327, .12], [.95332, .25], [1.0833, .10], [1.8756, .118], [4.0523, .028],
                  [12.814, .16], [18.713, .10], [33.481, .16], [51.815, .22], [88.356, .25], [157.74, .9], [205.18, .05]])


@njit(parallel=True, **F)
def _maps(n, half, arms, pitch, seed, bar, barphi):
    M = np.zeros((n, n, 4), np.float32); T = math.tan(pitch); tau = 2 * math.pi; px = 2 * half / n
    for j in prange(n):
        for i in range(n):
            x = (i + .5) * px - half; y = (j + .5) * px - half; R = math.sqrt(x * x + y * y); ph = math.atan2(y, x); l = math.log(max(R, .05))
            A = ph + l / T; a = A / tau                                          # constant along an arm: noise laid on (A, ln R) is stretched along it
            wob = .16 * fbm(a * 3, l * 1.6, 0., seed, 3, .5, 3) ; q = arms * (A + wob * 1.6) - arms * (barphi + math.log(bar) / T)
            c = .5 + .5 * math.cos(q); up = .5 + .5 * math.cos(q + .62)           # dust sits on the inner, upstream edge
            gate = 1 / (1 + math.exp(-(R - bar) / .25)); out = math.exp(-R / 3.6) / (1 + math.exp((R - 14) / 1.0)); inner = math.exp(-(R / 2.6))
            br = noise(a * 5, l * 2.2, 3.3, seed + 7, 5); arm = (.55 * c**14 + .35 * c**5) * max(.12, 1 + .75 * br); floc = max(0., fbm(a * 16, l * 7, 1.7, seed + 11, 5, .6, 16) - .35)
            cl = math.exp(1.5 * fbm(x * 1.6, y * 1.6, .5, seed + 17, 7, .74) - 1.0)
            young = out * gate * (arm * 2.4 + .5 * floc * (.35 + c) + .03) * cl
            # dust: lanes with side spurs, threads and voids
            fea = ridge(a * 26, l * 9 + 2.2 * noise(a * 9, l * 4, 8.1, seed + 23, 9), .2, seed + 29, 5, .66, 26); th = ridge(x * 1.7 + .6 * noise(x * 1.1, y * 1.1, 4., seed + 31), y * 1.7, 2.7, seed + 37, 6, .68)
            lane = up**16 * (1 + .4 * br); den = out**.8 * gate * (.10 + 4.2 * lane + 5.5 * (up**2 + .22) * fea**2.4) * (.12 + 3.2 * th**2.0) * math.exp(.55 * fbm(x * 4, y * 4, 1.1, seed + 41, 5, .7) - .15)
            # bar: two straight lanes on the leading edges, and a small ring of gas in the middle
            u = x * math.cos(barphi) + y * math.sin(barphi); v = -x * math.sin(barphi) + y * math.cos(barphi); s = 1. if u > 0 else -1.
            off = s * v - .30 * bar * (abs(u) / bar)**.5 * .9; bl = math.exp(-(off / (.055 + .03 * abs(fea)))**2) * math.exp(-(abs(u) / bar)**6) * (.35 + 1.4 * th)
            ring = math.exp(-((R - .35) / .13)**2); den += .55 * bl + .5 * ring * (.4 + th); young += .8 * ring * cl
            hi = 0.; f = fbm(x * 4.5, y * 4.5, 7.7, seed + 43, 3, .55)
            hi = max(0., f - 1.15)**1.5 * math.exp(1.2 * noise(x * 1.3, y * 1.3, 2., seed + 53)) * (arm * gate * out * 14 + ring * .6) * (.3 + 2.0 * ridge(x * 13, y * 13, 5., seed + 47, 4))
            oldarm = 1 + .32 * (c - .4) * gate * math.exp(-max(R - 10, 0.) / 2)
            M[j, i, 0] = young; M[j, i, 1] = den; M[j, i, 2] = hi; M[j, i, 3] = oldarm
    return M


class Galaxy:
    def __init__(self, arms=2, pitch=14.5, seed=3, bar=3.6, barphi=27., n=N):
        self.par = np.array([bar, math.radians(barphi), seed, 0.]); f = os.path.join(S.HERE, 'cache', f'maps3-{arms}-{pitch}-{seed}-{bar}-{n}.npy'); os.makedirs(os.path.dirname(f), exist_ok=True)
        if os.path.exists(f): self.M = np.load(f)
        else: self.M = _maps(n, HALF, arms, math.radians(pitch), seed, bar, math.radians(barphi)); np.save(f, self.M)
        A = (2 * HALF / n)**2; m = self.M; r = lambda h: 2 * h                    # sech^2 integrates to 2h
        x = (np.arange(n) + .5) * 2 * HALF / n - HALF; R = np.hypot(*np.meshgrid(x, x)); q = np.exp(-R / 2.6)
        heat = np.exp(-R / 5.); w = m[..., 1] * (m[..., 0] / m[..., 0].mean() + .0)
        sun = np.abs(R - 8.2) < .4; self.scale = np.array([L_OLD * (1 - BULGE) / (float((q * m[..., 3]).sum()) * A * r(H['old'])), L_YOUNG / (float(m[..., 0].sum()) * A * r(H['young'])), 1.7 * TAU_SUN / float(m[..., 1][sun].mean()),
                               L_COOL / (float((m[..., 1] * heat).sum()) * A * r(H['dust'])), L_WARM / (float(w.sum()) * A * r(H['dust'])) / float(m[..., 0].mean()), 1 / (float(m[..., 2].sum()) * A * r(H['hii']))])
        self.lines = LINES
        tab = np.geomspace(.03, 3000, 1500); s = S.seds(); um = s['um']; young = .55 * S.stars_of(6.8) + .45 * S.stars_of(7.6)
        sed = [S.stars_of(9.95), young, s['dust'][3, 3], s['dust'][3, 9]]          # U = 1 and U = 25
        self.lt0, self.dlt = np.log(tab[0]), np.log(tab[1] / tab[0]); J = 1e6      # F at 1 Mpc -> radiance per (1e6 Lsun / kpc2)
        self.tab = np.stack([S.loglog(tab, um, x) * J for x in sed] + [S.absorption(tab)], -1); self.tab[:, :4] = np.where(self.tab[:, :4] < 1e-250, 0, self.tab[:, :4])
        # line light: H alpha = 1.3e8 Lsun in all (PRIOR), as radiance per (1/kpc2) of the unit-sum shape
        self.ha = 1.3e8 * 3.828e33 / (4 * np.pi) / (3.0857e21)**2; self.kline = S.absorption(LINES[:, 0])

    def clusters(self, n=160000, share=.45, seed=1):
        """The brightest young clusters and stars as points: positions, r light (1e6 Lsun), which spectrum. Their light is taken
        OUT of the smooth young disc (scale[1] is lowered), so the total does not change."""
        g = np.random.default_rng(seed); p = self.M[..., 0].ravel().astype(float); p = p * (.35 + np.minimum(self.M[..., 2].ravel() / self.M[..., 2].mean(), 30) * .12); k = np.searchsorted(np.cumsum(p) / p.sum(), g.random(n)); m = self.M.shape[0]
        x = ((k % m) + g.random(n)) * 2 * HALF / m - HALF; y = ((k // m) + g.random(n)) * 2 * HALF / m - HALF; z = .05 * np.arctanh(np.clip(g.uniform(-1, 1, n), -.999, .999))
        L = (1 / g.uniform(1 / 400., 1, n)); L *= share * L_YOUNG / L.sum(); self.scale[1] *= 1 - share; t = np.where(g.random(n) < .82, 10**g.normal(4.12, .16, n), 10**g.normal(3.58, .03, n)); 
        m = 170; v = O.unit(g.normal(size=(m, 3))) * np.minimum(5.5 * g.random(m)**1.5 / np.maximum(1 - g.random(m), .12)**.45, 45)[:, None]   # old round clusters of the halo (PRIOR)
        return np.concatenate([np.stack([x, y, z], -1), v]), np.concatenate([L, 10**g.normal(-1.05, .45, m)]), np.concatenate([t, g.normal(5000, 200, m)])

    def pack(self): return self.M, self.par, self.scale, self.tab, self.lt0, self.dlt, self.kline


@njit(inline='always', **F)
def sech2(x): c = math.cosh(min(abs(x), 40.)); return 1 / (c * c)


@njit(**F)
def dens(x, y, z, M, par, sc, lod, o, hot=1.):
    """o = old, young, dust tau_V/kpc, cool glow, warm glow, line light. lod: size of the smallest wanted detail, kpc.
    hot: how much of the dust's cloudiness to use (above 1 for the view from inside, where single clouds are seen)."""
    n = M.shape[0]; u = (x + HALF) * n / (2 * HALF) - .5; v = (y + HALF) * n / (2 * HALF) - .5; R = math.sqrt(x * x + y * y); bar = par[0]
    ca, sa = math.cos(par[1]), math.sin(par[1]); bu = x * ca + y * sa; bv = -x * sa + y * ca
    m = math.sqrt((bu / 1.35)**2 + (bv / .62)**2 + (z / .52)**2); bul = math.exp(-1.9 * m) + .055 * math.exp(-(abs(bu) / bar)**4 - (bv / .55)**2 - (z / .3)**2)
    bul *= L_OLD * BULGE / 6.3; o[:] = 0.
    if u < 0 or v < 0 or u >= n - 1 or v >= n - 1: o[0] = bul; return
    i = int(u); j = int(v); u -= i; v -= j; a = (1 - u) * (1 - v); b = u * (1 - v); c = (1 - u) * v; d = u * v
    y0 = a * M[j, i, 0] + b * M[j, i + 1, 0] + c * M[j + 1, i, 0] + d * M[j + 1, i + 1, 0]; d0 = a * M[j, i, 1] + b * M[j, i + 1, 1] + c * M[j + 1, i, 1] + d * M[j + 1, i + 1, 1]
    h0 = a * M[j, i, 2] + b * M[j, i + 1, 2] + c * M[j + 1, i, 2] + d * M[j + 1, i + 1, 2]; o0 = a * M[j, i, 3] + b * M[j, i + 1, 3] + c * M[j + 1, i, 3] + d * M[j + 1, i + 1, 3]
    fl = 1 + .06 * R / 8; o[0] = sc[0] * math.exp(-R / 2.6) / (1 + math.exp((R - 13.5) / .9)) * o0 * sech2(z / (.30 * fl)) + bul
    az = abs(z)
    if az < .75:
        oc = min(max(math.log2(.45 / max(lod, 1e-4)), 0.), 7.); w = .035 * noise(x * .9, y * .9, 3., 77) + .03 * noise(x * 3.1, y * 3.1, 5., 78); zz = z - w
        f = fbm(x * 2.2, y * 2.2, z * 3.2, 91, oc, .68) if oc > 0 else 0.; vf = 1.0 * oc / 7; q = hot * (vf + .25); g = math.exp(f * q - .5 * q * q)
        dd = d0 * sech2(zz / (.085 * fl)) * g; o[2] = sc[2] * dd
        
        if hot > 1:                                        # from inside: thread the clouds, on the scales a nearby cloud shows
            g = math.exp(.8 * f * q / hot - .3) * (.22 + 11. * ridge(x * 3.1 + .35 * f, y * 3.1 - .3 * f, z * 4.6 + .25 * f, 95, 7, .74)**2.4)
            dd = d0 * sech2(zz / (.085 * fl)) * g; o[2] = sc[2] * dd
        o[1] = sc[1] * y0 * sech2(zz / .055); o[3] = sc[3] * dd * math.exp(-R / 5.); o[4] = sc[4] * dd * y0
        if h0 > 0: o[5] = sc[5] * h0 * sech2(zz / .045) * math.exp(1.5 * f * vf - 1.1 * vf * vf)


@njit(**F)
def ray(e, d, tmax, lam, M, par, sc, tab, lt0, dlt, kl, ha, px, jit, near, I, L, o, step=1.):
    """Radiance at rest wavelengths lam (um) into I, line radiance into L. Returns V optical depth. px: pixel angle for detail."""
    n = lam.shape[0]; m = kl.shape[0]; J = np.empty((n, 5)); t0 = near; t1 = tmax; zm = 2.6
    for k in range(n):
        q = (math.log(lam[k]) - lt0) / dlt; I[k] = 0.; i = int(q)
        if q < 0 or i >= tab.shape[0] - 1:
            for c in range(5): J[k, c] = 0.
            J[k, 4] = tab[0, 4] if q < 0 else 0.
        else:
            q -= i
            for c in range(5): J[k, c] = tab[i, c] * (1 - q) + tab[i + 1, c] * q
    for k in range(m): L[k] = 0.
    if abs(d[2]) > 1e-9:
        a = (-zm - e[2]) / d[2]; b = (zm - e[2]) / d[2]; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b))
    elif abs(e[2]) > zm: return 0.
    b = e[0] * d[0] + e[1] * d[1]; a = d[0]**2 + d[1]**2; c = e[0]**2 + e[1]**2 - 17.5**2; q = b * b - a * c
    if q <= 0: return 0.
    q = math.sqrt(q); t0 = max(t0, (-b - q) / max(a, 1e-12)); t1 = min(t1, (-b + q) / max(a, 1e-12)); tau = 0.; t = t0; first = True
    while t < t1:
        z = e[2] + t * d[2]; w = abs(z); h = step * min((.018 + .22 * max(w - .05, 0.)) / max(abs(d[2]), .02), .02 + .03 * t + .1 * w); h = min(max(h, .0015), .30)
        if first: t += h * (jit - 1); first = False
        s = t + h / 2 if t + h / 2 > t0 else t0; dens(e[0] + s * d[0], e[1] + s * d[1], e[2] + s * d[2], M, par, sc, max(s * px, .0015), o, 1.9 if near > 0 else 1.); dt = o[2] * h; act = 0.
        if near > 0: q = min(s / .9, 1.); q = q * q * (3 - 2 * q); o[1] *= q; o[5] *= q; q = min(s / .35, 1.); o[0] *= q * q   # nearer light is the star catalogue's
        for k in range(n):
            x = dt * J[k, 4]; T = math.exp(-tau * J[k, 4]); f = 1 - .5 * x if x < .02 else (1 - math.exp(-x)) / x
            I[k] += T * f * h * (o[0] * J[k, 0] + o[1] * J[k, 1] + o[3] * J[k, 2] + o[4] * J[k, 3]); act = max(act, T)
        if o[5] > 0:
            for k in range(m): L[k] += math.exp(-tau * kl[k]) * h * o[5] * ha
        tau += dt; t += h
    return tau


@njit(**F)
def _one(i, E, D, LAM, tmax, M, par, sc, tab, lt0, dlt, kl, ha, px, seed, near, step, I, L):
    e = E[i] if E.shape[0] > 1 else E[0]; lam = LAM[i] if LAM.shape[0] > 1 else LAM[0]; tm = tmax[i] if tmax.shape[0] > 1 else tmax[0]
    return ray(e, D[i], tm, lam, M, par, sc, tab, lt0, dlt, kl, ha, px, u01(i, seed, 7, 3), near, I[i], L[i], np.empty(6), step)


@njit(parallel=True, **F)
def march(E, D, LAM, tmax, M, par, sc, tab, lt0, dlt, kl, ha, px, seed, near, step):
    """A batch. E: one eye or one per ray. LAM: one wavelength set per ray, or one for all."""
    n = D.shape[0]; I = np.empty((n, LAM.shape[1])); L = np.empty((n, kl.shape[0])); T = np.empty(n)
    for i in prange(n): T[i] = _one(i, E, D, LAM, tmax, M, par, sc, tab, lt0, dlt, kl, ha, px, seed, near, step, I, L)
    return I, L, T


def look(G, eye, d, lam, tmax=1e3, px=1e-3, seed=0, near=0., step=1.):
    d = np.asarray(d, float); I, L, T = march(np.atleast_2d(np.asarray(eye, float)), d.reshape(-1, 3), np.atleast_2d(lam).astype(float), np.atleast_1d(np.asarray(tmax, float)), *G.pack(), G.ha, px, seed, near, step)
    return I, L * LINES[:, 1], T


def point_light(L, T, g):
    """XYZ (lux) at 1 kpc of blackbody points of r-band light L (1e6 Lsun) and temperature T seen with ratio g, without the
    solid-angle factor mu. The r light fixes the disc area; the rest is a blackbody at gT. APPROXIMATE spectrum, exact slide."""
    F = 5.04e-26 * 1e6 * L; return (F / U.planck_nu(S.nu(.62), T))[..., None] * S.blackbody(np.asarray(g) * T)


def veil(G, eye, P, px=1e-3):
    """V optical depth from the eye to each point."""
    v = P - eye; r = np.linalg.norm(v, axis=1); return look(G, eye, v / r[:, None], [.55], tmax=r, px=px, step=2.)[2], r


# ---- the sky from the Sun's place ------------------------------------------------------------------------------------------
PER, LO, HI = 4, .1, 1000.


def direction(lon, lat): return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def panorama(w=3072, G=None):
    """Bands (h, w, n) and lines (h, w, m) of the whole sky, in half precision of the log. Cached."""
    B = S.Bands(LO, HI, PER); f = os.path.join(S.HERE, 'cache', f'sky4-{w}.npz')
    if os.path.exists(f): z = np.load(f); return B, z['bands'], z['lines']
    G = G or Galaxy(arms=4, pitch=12.5, seed=8, bar=3.4); h = w // 2; lon = (np.arange(w) + .5) / w * 2 * np.pi - np.pi; lat = np.pi / 2 - (np.arange(h) + .5) / h * np.pi
    a = np.zeros((h, w, B.n), np.float32); l = np.zeros((h, w, len(LINES)), np.float32)
    for j in range(0, h, 64):
        d = direction(*np.meshgrid(lon, lat[j:j + 64]))
        for k in range(3):                                 # three sets of steps, offset
            I, L, _ = look(G, SUN, d, B.um, px=2 * np.pi / w, seed=j * 3 + k, near=.12); a[j:j + 64] += (I / 3).reshape(d.shape[:2] + (-1,)); l[j:j + 64] += (L / 3).reshape(d.shape[:2] + (-1,))
    np.savez(f, bands=a, lines=l); return B, a, l
