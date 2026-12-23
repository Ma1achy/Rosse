"""An ocean world in sunlight, marched at whatever rest wavelengths the ship's speed slides into the eye: 0.1 um to 1 mm.
Lengths in planet radii. Air: Rayleigh and haze scattering once plus an ambient term, gas absorption bands, and its own heat glow.
Clouds are marched through their layer. Surfaces reflect sunlight by wavelength and glow at their own temperature.
Exact: geometry, the frequency rule, Planck light. APPROXIMATE: band strengths and reflectances (rounded PRIOR values), single scattering."""
import math
import numpy as np
from numba import njit, prange
import units as U, spectra as S
from noise import noise, fbm, ridge, F

KM = 1 / 6371.; TOP = 1 + 70 * KM; SUN_OM = 6.8e-5; TSUN = 5772.
# rest um, depth to space, width in ln um: water, carbon dioxide, ozone
_H2O = [(.94, .5, .03), (1.13, .7, .035), (1.38, 5, .05), (1.87, 8, .05), (2.7, 60, .10), (6.3, 60, .085), (30, 60, .30), (90, 200, .7), (400, 60, .7)]
_CO2 = [(2.0, .8, .02), (2.72, 15, .03), (4.28, 200, .03), (15., 90, .085)]; _O3 = [(.255, 60, .10), (.60, .035, .14), (9.6, 1.0, .03)]
# reflectance by um: sea, plants, sand, snow
_RU = np.array([.1, .3, .4, .45, .5, .55, .6, .67, .70, .75, .9, 1.2, 1.4, 1.65, 1.9, 2.2, 2.7, 3.7, 5, 8, 9, 10, 14, 1000.])
_R = np.array([[.05, .06, .07, .06, .045, .03, .02, .015, .013, .012, .01, .01, .01, .01, .01, .01, .01, .01, .01, .01, .01, .01, .02, .1],
               [.03, .03, .035, .04, .055, .10, .065, .045, .10, .42, .47, .46, .22, .28, .08, .14, .03, .03, .02, .02, .02, .02, .02, .05],
               [.05, .07, .12, .16, .21, .29, .37, .42, .43, .45, .50, .56, .50, .60, .45, .55, .25, .35, .15, .06, .22, .10, .04, .05],
               [.8, .93, .96, .96, .96, .95, .94, .92, .91, .89, .80, .45, .10, .12, .03, .05, .01, .02, .01, .01, .01, .01, .02, .1]])
_lam = np.geomspace(.08, 1200, 1400); _l0, _dl = math.log(_lam[0]), math.log(_lam[1] / _lam[0])


def _table():
    t = np.zeros((len(_lam), 14)); x = np.log(_lam); g = lambda B: sum(d * np.exp(-.5 * ((x - math.log(u)) / w)**2) for u, d, w in B)
    t[:, 0] = .0088 * _lam**-4.05; t[:, 1] = .10 * (_lam / .55)**-1.3; t[:, 2] = g(_H2O); t[:, 3] = g(_CO2) + 300 / (1 + np.exp(np.clip((np.log(_lam) - math.log(.185)) / .035, -50, 50))) ; t[:, 4] = g(_O3)
    for k in range(4): t[:, 5 + k] = np.interp(x, np.log(_RU), _R[k])
    t[:, 9] = np.interp(x, np.log([.1, 1.2, 1.5, 1.7, 2.0, 2.3, 3.0, 3.7, 5, 8, 12, 100, 1000]), [1, 1, .985, .995, .96, .985, .45, .88, .6, .5, .4, .4, .2])   # light kept at each bounce in a cloud
    t[:, 10] = U.planck_nu(S.nu(_lam), TSUN) * SUN_OM; t[:, 11] = _lam; t[:, 12] = np.interp(x, np.log([.1, 20, 100, 1000]), [1, .9, .3, .02]); return t
TAB = _table(); HNU = U.H * U.C / 1e-4 / U.KB; BNU = 2 * U.H * U.C / 1e-12       # B_nu = BNU / um^3 / (exp(HNU / (um T)) - 1)


@njit(inline='always', **F)
def glow(um, T): x = HNU / (um * T); return BNU / (um * um * um) / (math.exp(x) - 1) if x < 600 else 0.


@njit(**F)
def land(p, seed, lod):
    """Height above the sea (about -1 to 1), dryness."""
    o = min(max(math.log2(.5 / max(lod, 1e-5)), 1.), 11.); w = .35; a = noise(p[0] * 1.6, p[1] * 1.6, p[2] * 1.6, seed); b = noise(p[0] * 1.6 + 9, p[1] * 1.6, p[2] * 1.6, seed + 1); c = noise(p[0] * 1.6, p[1] * 1.6 + 7, p[2] * 1.6, seed + 2)
    x, y, z = p[0] + w * a * .35, p[1] + w * b * .35, p[2] + w * c * .35; h = fbm(x * 1.35, y * 1.35, z * 1.35, seed + 5, o, .56); h += .35 * (ridge(x * 5, y * 5, z * 5, seed + 6, 6) - .3) * max(0., h)
    d = fbm(x * 2.1, y * 2.1, z * 2.1, seed + 9, min(o, 6.), .55); return h - .32, d


@njit(**F)
def cover(p, seed, lod):
    """Cloud depth looking straight down (visible): sheets, streaks and curls."""
    o = min(max(math.log2(.6 / max(lod, 1e-5)), 1.), 10.); s = 2.2; a = noise(p[0] * s, p[1] * s, p[2] * s * 1.6, seed + 20); b = noise(p[0] * s + 5, p[1] * s, p[2] * s * 1.6, seed + 21); c = noise(p[0] * s, p[1] * s + 3, p[2] * s * 1.6, seed + 22)
    x = p[0] + .16 * a - .10 * p[1] * b; y = p[1] + .16 * b + .10 * p[0] * a; z = p[2] + .10 * c; f = fbm(x * 2.6, y * 2.6, z * 4.6, seed + 23, o, .62); r = ridge(x * 3.4, y * 3.4, z * 6.5, seed + 24, 7, .68); la = abs(p[2])
    band = .25 * math.exp(-(la / .10)**2) - .30 * math.exp(-((la - .42) / .16)**2) + .25 * math.exp(-((la - .78) / .16)**2); tex = .5 + .5 * ridge(x * 13, y * 13, z * 15, seed + 25, 6, .75) + .10 * noise(x * 60, y * 60, z * 60, seed + 26) * min(o / 10, 1.); q = max(0., .40 * f + 1.15 * r - .50 + band); return 20 * (q * tex)**2.1


@njit(**F)
def shade(e, d, sun, lam, tab, seed, px, spin, I):
    """Fills I (radiance at rest um lam); returns the share of background light that gets through at the middle wavelength."""
    n = lam.shape[0]; b = e[0] * d[0] + e[1] * d[1] + e[2] * d[2]; c = e[0]**2 + e[1]**2 + e[2]**2; q = b * b - c + TOP * TOP; I[:] = 0.
    if q <= 0 or -b + math.sqrt(q) < 0: return 1.
    q = math.sqrt(q); t0 = max(-b - q, 0.); t1 = -b + q; g = b * b - c + 1; hit = g > 0 and -b - math.sqrt(max(g, 0.)) > 0
    if hit: t1 = -b - math.sqrt(g)
    P = np.empty((n, 14))
    for k in range(n):
        x = min(max((math.log(lam[k]) - _l0) / _dl, 0.), tab.shape[0] - 1.001); i = int(x); x -= i
        for j in range(14): P[k, j] = tab[i, j] * (1 - x) + tab[i + 1, j] * x
    T = np.ones(n); cs = d[0] * sun[0] + d[1] * sun[1] + d[2] * sun[2]; ray_ph = .0597 * (1 + cs * cs); hz = .0796 * (1 - .55) / (1.3 - 1.095 * cs)**1.5 * 1.0; hz = .0796 * (1 - .49) / (1.49 - 1.4 * cs)**1.5; ca, sa = math.cos(spin), math.sin(spin); ns = 34; pc = np.empty(3); ph = np.empty(3); t = t0; kd = 1.
    for s in range(ns):
        u0, u1 = s / ns, (s + 1) / ns
        if hit: u0 = 1 - (1 - u0)**2.2; u1 = 1 - (1 - u1)**2.2              # small steps towards the ground
        a = t0 + (t1 - t0) * u0; h = (t1 - t0) * (u1 - u0); m = a + h / 2; X = e[0] + m * d[0]; Y = e[1] + m * d[1]; Z = e[2] + m * d[2]; r = math.sqrt(X * X + Y * Y + Z * Z); z = max((r - 1) / KM, 0.); mu = (X * sun[0] + Y * sun[1] + Z * sun[2]) / r
        lit = 1 / (1 + math.exp(-(mu + math.sqrt(max(2 * z * KM, 0.))) / .012)); ch = 1 / max(mu + .15 * math.exp(-max(mu, 0.) * 10) * 1.0, .035)
        rr = math.exp(-z / 8) / 8; ra = math.exp(-z / 1.2) / 1.2; rw = math.exp(-z / 2.) / 2; ro = math.exp(-((z - 22) / 6)**2) / 10.6; Ta = max(288 - 6.5 * z, 216. + max(z - 20, 0.) * .9); L = h / KM
        for k in range(n):
            sR, sA, ab = P[k, 0] * rr, P[k, 1] * ra, P[k, 2] * rw + P[k, 3] * rr + P[k, 4] * ro; x = (sR + sA + ab) * L; f = math.exp(-x) if x < 500 else 0.; w = (1 - f) / (sR + sA + ab + 1e-300)
            td = (P[k, 0] * math.exp(-z / 8) + P[k, 1] * math.exp(-z / 1.2) + P[k, 2] * math.exp(-z / 2) + P[k, 3] * math.exp(-z / 8) + P[k, 4] * (1. if z < 22 else .1)) * ch; sl = P[k, 10] * lit * (math.exp(-td) if td < 500 else 0.)
            I[k] += T[k] * w * (sl * (sR * (ray_ph + .03) + sA * (hz + .015)) + ab * glow(lam[k], Ta)); T[k] *= f
        # clouds: the layer from 2 to 9 km, marched where the ray is inside it
        if hit or z < 12:
            zl = max((math.sqrt((e[0] + a * d[0])**2 + (e[1] + a * d[1])**2 + (e[2] + a * d[2])**2) - 1) / KM, 0.); Xe, Ye, Ze = e[0] + (a + h) * d[0], e[1] + (a + h) * d[1], e[2] + (a + h) * d[2]; zh = max((math.sqrt(Xe * Xe + Ye * Ye + Ze * Ze) - 1) / KM, 0.)
            lo, hi = min(zl, zh), max(zl, zh)
            if hi > 2 and lo < 9 and kd > .004:
                for v in range(3):
                    mm = a + h * (v + .5) / 3; X = e[0] + mm * d[0]; Y = e[1] + mm * d[1]; Z = e[2] + mm * d[2]; r = math.sqrt(X * X + Y * Y + Z * Z); zz = (r - 1) / KM
                    if zz < 2 or zz > 9: continue
                    pc[0] = (X * ca + Y * sa) / r; pc[1] = (-X * sa + Y * ca) / r; pc[2] = Z / r; lod = max(mm * px, .0008); cv = cover(pc, seed, lod)
                    if cv <= 0: continue
                    top = 2.5 + 6.5 * min(cv / 26, 1.)**.5
                    if zz > top: continue
                    dn = cv / (top - 2) ; x = dn * L / 3; f = math.exp(-min(x, 50.)); above = dn * (top - zz); mu = (X * sun[0] + Y * sun[1] + Z * sun[2]) / r
                    # neighbours between this point and the sun: tall cloud throws shade on low cloud
                    for q2 in range(2):
                        y2 = (q2 + 1) * 5 * KM; Xs, Ys, Zs = X + sun[0] * y2 * 2, Y + sun[1] * y2 * 2, Z + sun[2] * y2 * 2; rs = math.sqrt(Xs * Xs + Ys * Ys + Zs * Zs); ph[0] = (Xs * ca + Ys * sa) / rs; ph[1] = (-Xs * sa + Ys * ca) / rs; ph[2] = Zs / rs; cn = cover(ph, seed, max(lod, .003)); tp = 2.5 + 6.5 * min(cn / 26, 1.)**.5; above += .5 * cn * min(max((tp - (rs - 1) / KM) / (tp - 2), 0.), 1.)
                    lit = 1 / (1 + math.exp(-(mu + .03) / .02)); dayr = max(mu, 0.) + .04 * lit
                    for k in range(n):
                        om = P[k, 9]; tR = (P[k, 0] * .5 + P[k, 1] * .1 + P[k, 2] * .12 + P[k, 3] * .5 + P[k, 4]) / max(mu, .06); dif = 1 / (1 + .10 * above) * om**(4 + 1.2 * math.sqrt(above * dn)); sf = .16 * (math.exp(-above / max(mu, .1)) * .6 + dif * 1.35)
                        I[k] += T[k] * (1 - f) * (P[k, 10] * lit * dayr * math.exp(-min(tR, 500.)) * sf * om + (1 - om)**.5 * glow(lam[k], 288 - 6.5 * zz)); T[k] *= f
                    kd *= f
    if hit and T.max() > .002:
        X = e[0] + t1 * d[0]; Y = e[1] + t1 * d[1]; Z = e[2] + t1 * d[2]; pc[0] = X * ca + Y * sa; pc[1] = -X * sa + Y * ca; pc[2] = Z; lod = max(t1 * px, 5e-4); ht, dry = land(pc, seed, lod); mu = X * sun[0] + Y * sun[1] + Z * sun[2]; la = abs(Z)
        # slope towards the sun, from a second sample
        ph[0] = pc[0] + (sun[0] * ca + sun[1] * sa) * max(lod, .002) * 1.5; ph[1] = pc[1] + (-sun[0] * sa + sun[1] * ca) * max(lod, .002) * 1.5; ph[2] = pc[2] + sun[2] * max(lod, .002) * 1.5; rs = math.sqrt(ph[0]**2 + ph[1]**2 + ph[2]**2); ph /= rs
        h2 = land(ph, seed, lod)[0] if ht > 0 else 0.; m = mu + (max(-1.2, min(1.2, (ht - max(h2, 0.)) * 5.0)) * math.sqrt(max(1 - mu * mu, 0.)) if ht > 0 else 0.); m = max(m, 0.) if mu > -.02 else 0.
        cv = cover(pc, seed, max(lod, .002)); sh = .25 + .75 * math.exp(-.25 * cv); ice = 1 / (1 + math.exp(-(la + .10 * dry + max(ht, 0.) * .22 - .90) / .012)); sand = 1 / (1 + math.exp(-(dry * .45 + .62 - 3.4 * abs(la - .38)) / .10)); wet = 1 / (1 + math.exp(ht / .004)); Ts = 303 - 42 * la**2 - 7 * max(ht, 0.) * 6 + (9 * max(mu, 0.) - 4) * (1 - wet) * (1 + sand)
        Hx, Hy, Hz = sun[0] - d[0], sun[1] - d[1], sun[2] - d[2]; hn = math.sqrt(Hx * Hx + Hy * Hy + Hz * Hz); ndh = (X * Hx + Y * Hy + Z * Hz) / hn; gl = wet * (1 - ice) * math.exp(-(1 - min(ndh, 1.)**2) / max(ndh * ndh, .01) / .012) / (.012 * 4) * .45 * (.02 + .98 * (1 - max(-(X * d[0] + Y * d[1] + Z * d[2]), 0.))**5) / max(abs(X * d[0] + Y * d[1] + Z * d[2]), .15) / 3.1416 * (mu > 0)
        for k in range(n):
            al = P[k, 5] * wet * (1 + 1.2 * math.exp(-abs(ht) * 14)) + (1 - wet) * (P[k, 6] * (1 - sand) + P[k, 7] * sand * (.75 + .25 * math.tanh(dry))); al = al * (1 - ice) + P[k, 8] * ice
            td = (P[k, 0] + P[k, 1] + P[k, 2] + P[k, 3] + P[k, 4]) / max(mu, .04); I[k] += T[k] * (P[k, 10] * sh * (math.exp(-min(td, 500.)) * (al / 3.1416 * m + gl) + al / 3.1416 * max(mu + .08, 0.) * .5 * (1 - math.exp(-min(P[k, 0] + P[k, 1], 50.)))) + (1 - al) * glow(lam[k], Ts))
    return 0. if hit else T[n // 2] if kd > .5 else T[n // 2] * kd


@njit(**F)
def _one(i, e, D, sun, LAM, seed, px, spin, tab, I): return shade(e, D[i], sun, LAM[i], tab, seed, px, spin, I[i])
@njit(parallel=True, **F)
def render(e, D, sun, LAM, seed, px, spin, tab):
    n = D.shape[0]; I = np.zeros((n, LAM.shape[1])); T = np.empty(n)
    for i in prange(n): T[i] = _one(i, e, D, sun, LAM, seed, px, spin, tab, I)
    return I, T


def view(cam, eye, beta, sun, sky=None, seed=11, spin=0., ss=1, sw=None):
    """XYZ picture of the planet at the origin from a ship at `eye` (planet radii) with velocity beta, over the sky."""
    import observer as O, sky as K
    from scenes import weights
    LAM = np.linspace(.40, .70, 20); WEYE = weights(LAM)                       # finer than elsewhere: ozone's edge is steep
    sw = sw or O.Switches(); acc = np.zeros((cam.h * cam.w, 3)); al = np.zeros(cam.h * cam.w); sun = O.unit(sun)
    for k in range(ss):
        d, _ = cam.grid(1, ((k + .5) / ss, ((k * .618) % 1 + .5 / ss) % 1)); n, gc, gain, g = O.see(d.reshape(-1, 3), beta, sw); I, T = render(np.asarray(eye, float), np.ascontiguousarray(n), sun, LAM[None] * gc[:, None], seed, cam.pix * .6, spin, TAB); acc += (I * gain[:, None]) @ WEYE.T / ss; al += T / ss
    img = acc.reshape(cam.h, cam.w, 3); al = al.reshape(cam.h, cam.w, 1)
    if sky is not None: img = img + K.flat_view(sky, cam, beta, sw, ss=1) * al
    return img
