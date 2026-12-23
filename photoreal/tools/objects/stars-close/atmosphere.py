"""LTE plane-parallel atmospheres: intensity I_nu(mu), flux and limb darkening from Teff, log g, [M/H].

Solves hydrostatic equilibrium with our own opacities and a scaled T(tau) law.
Exact given its opacities: the formal solution (closed-form integral of a piecewise-linear source function).
Approximate: T(tau) (Hopf law, flattened by a line-blanketing term), metals as one electron donor, line opacity
as smooth band-averaged curves, no NLTE, no molecules beyond the listed bands. Within the slab scattering counts
as absorption in the source function, which is wrong by up to tens of per cent for O stars.
H- coefficients: John 1988. Hydrogenic opacity: Kramers with Gaunt factor 1. Line curves: ours.
"""
from functools import lru_cache
import numpy as np
from core import H, C, KB, SB, MP, SIGMA_T, planck_nu

# Bands: name, centre (um), low, high. Straight-sided, photon-free energy means. The renderer's own filters are
# applied in join.py; these are for pictures and tables.
BANDS = {
    'FUV': (0.155, 0.134, 0.179), 'NUV': (0.23, 0.18, 0.28), 'B': (0.44, 0.39, 0.49), 'V': (0.55, 0.50, 0.60),
    'R': (0.65, 0.59, 0.71), 'I': (0.80, 0.72, 0.88), 'J': (1.25, 1.10, 1.40), 'H': (1.64, 1.50, 1.80),
    'K': (2.2, 2.0, 2.4), 'M': (4.6, 4.2, 5.0), 'N': (10.0, 8.0, 12.0),
}
LAM = np.unique(np.concatenate([np.geomspace(0.03, 0.09, 14), np.geomspace(0.0911, 0.36, 50), np.geomspace(0.365, 1.0, 90),
                                np.geomspace(1.0, 5.5, 70), np.geomspace(5.6, 40, 26)]))
MU = np.array([0.02, 0.06, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
TAU = np.logspace(-6, 2.0, 90)

FF_LONG = np.array([[0, 0, 0, 0, 0, 0], [2483.3460, 285.8270, -2054.2910, 2827.7760, -1341.5370, 208.9520],
                    [-3449.8890, -1158.3820, 8746.5230, -11485.6320, 5303.6090, -812.9390],
                    [2200.0400, 2427.7190, -13651.1050, 16755.5240, -7510.4940, 1132.7380],
                    [-696.2710, -1841.4000, 8624.9700, -10051.5300, 4400.0670, -655.0200],
                    [88.2830, 444.5170, -1863.8640, 2095.2880, -901.7880, 132.9850]])
FF_SHORT = np.array([[518.1021, -734.8666, 1021.1775, -479.0721, 93.1373, -6.4285],
                     [473.2636, 1443.4137, -1977.3395, 922.3575, -178.9275, 12.3600],
                     [-482.2089, -737.1616, 1096.8827, -521.1341, 101.7963, -7.0571],
                     [115.5291, 169.6374, -245.6490, 114.2430, -21.9972, 1.5097]])
BF = np.array([152.519, 49.534, -118.858, 92.536, -34.194, 4.982])


def h_minus(lam, t):
    """cm^2 per neutral H atom per unit electron pressure (dyn/cm^2), stimulated emission included."""
    lam = np.asarray(lam)[:, None]; t = np.asarray(t)[None, :]; th = 5040 / t
    x = np.maximum(1 / lam - 1 / 1.6419, 0)
    bf = 1e-18 * lam**3 * x**1.5 * sum(c * x**(n / 2) for n, c in enumerate(BF))
    alpha = 1.439e4  # um K
    k_bf = 0.750 * t**-2.5 * np.exp(np.minimum(alpha / 1.6419 / t, 200)) * -np.expm1(-alpha / lam / t) * np.maximum(bf, 0)
    def ff(tab, l):
        s = 0
        for n, (a, b, c, d, e, f) in enumerate(tab):
            s = s + th**((n + 2) / 2) * (l**2 * a + b + c / l + d / l**2 + e / l**3 + f / l**4)
        return 1e-29 * s
    k_ff = np.where(lam > 0.3645, ff(FF_LONG, np.maximum(lam, 0.3645)), ff(FF_SHORT, np.clip(lam, 0.1823, 0.3645)))
    return k_bf + np.maximum(k_ff, 0)


def saha(t, chi, g2):
    """n_ion n_e / n_neutral times kT: the ratio (n+/n0) = saha / Pe."""
    return 0.6665 * t**2.5 * g2 * np.exp(-np.minimum(chi / (8.617333e-5 * t), 600))


def eos(t, pg, z):
    """Electron pressure, neutral H, H+, H2 and He+ per hydrogen nucleus, mean weight. z is metals relative to the Sun."""
    a_he = 0.085
    donors = [(5.0, 2.5e-6, 1.0), (7.7, 1.1e-4, 2.0), (11.3, 3.5e-4, 2.0)]
    pe = pg * 1e-3
    k2 = 10**(4.5 * 5040 / t * 0 + 12.533 - 4.9251 * 5040 / t + 0.0562 * (5040 / t)**2 - 0.0033 * (5040 / t)**3)
    for _ in range(80):
        sh, sh1, sh2 = saha(t, 13.598, 1.0) / pe, saha(t, 24.587, 4.0) / pe, saha(t, 54.42, 1.0) / pe
        xh = sh / (1 + sh)
        he1 = sh1 / (1 + sh1 + sh1 * sh2); he2 = he1 * sh2
        ph = pg / (1 + a_he)                       # hydrogen partial pressure if no molecules or ions
        # n_H2 / n_Hnuclei from p(H)^2 / p(H2) = k2, neutral atoms only
        r = ph * (1 - xh)**2 / np.maximum(k2, 1e-30)
        h2 = np.where(r < 1e-8, r, (1 + 4 * r - np.sqrt(1 + 8 * r)) / (8 * np.maximum(r, 1e-8)))
        ne = xh + a_he * (he1 + 2 * he2)
        for chi, ab, g2 in donors:
            s = saha(t, chi, g2) / pe
            ne = ne + ab * z * s / (1 + s)
        ne = ne + 1e-14
        new = pg * ne / (1 + a_he + ne - h2)
        pe = np.sqrt(pe * new)
    return pe, np.maximum(1 - xh - 2 * h2, 1e-12), xh, h2, he1, he2, a_he, ne


# Molecular and atomic features as smooth band curves: head (um), reach (um), strength.
TIO = [(0.4761, 0.02, 0.35), (0.4954, 0.02, 0.6), (0.5167, 0.025, 0.8), (0.5448, 0.03, 0.8), (0.5847, 0.03, 0.8),
       (0.6158, 0.035, 1.3), (0.6651, 0.03, 1.2), (0.7053, 0.04, 1.6), (0.7589, 0.035, 1.3), (0.8432, 0.04, 0.8), (0.8859, 0.04, 0.6)]
H2O = [(0.94, 0.02, 0.05), (1.13, 0.035, 0.25), (1.39, 0.06, 1.0), (1.87, 0.10, 2.0), (2.7, 0.25, 4.0), (6.3, 1.2, 4.0), (22.0, 9.0, 1.0)]
CH4 = [(1.15, 0.03, 0.3), (1.38, 0.05, 0.4), (1.67, 0.06, 1.6), (2.30, 0.13, 16.0), (3.3, 0.22, 12.0), (7.7, 0.8, 8.0)]


def gauss(lam, bands):
    return sum(a * np.exp(-0.5 * ((lam - c) / w)**2) for c, w, a in bands)


def opacity(lam, t, pg, z, cloud=0.0):
    """Total and scattering opacity, cm^2 per hydrogen nucleus, arrays [lam, depth]."""
    pe, n0, xh, h2, he1, he2, a_he, ne = eos(t, pg, z)
    L, T = np.asarray(lam)[:, None], t[None, :]
    nu = C / (L * 1e-4); u = np.minimum(H * nu / (KB * T), 600)
    k = h_minus(lam, t) * pe * n0
    # Hydrogenic bound-free of H I and He II, levels 1-7, and free-free.
    ev = 13.598
    for zz, frac in ((1, n0), (2, a_he * he1)):
        for n in range(1, 8):
            edge = 0.0911753 * n * n / zz**2
            pop = frac * n * n * np.exp(-np.minimum(ev * zz**2 * (1 - 1 / n**2) / (8.617333e-5 * T), 600)) * (1 if zz == 1 else 1)
            k = k + np.where(L < edge, 7.91e-18 * n / zz**2 * (L / edge)**3, 0) * pop * -np.expm1(-u)
    nele = pe / (KB * t)
    k = k + 3.692e8 * T**-0.5 * nu**-3 * nele * (xh + a_he * (he1 + 4 * he2)) * -np.expm1(-u)
    # He I ground state, and metal edges in the ultraviolet (one curve; strength set by the Sun's UV drop).
    k = k + np.where(L < 0.0504, 7.4e-18 * (L / 0.0504)**2, 0) * a_he * (1 - np.minimum(he1 + he2, 1))
    # Metal lines and edges: strong below 0.45 um, fading as metals become doubly ionised.
    neut = 1 / (1 + (T / 9500)**8) / (1 + np.exp((1600 - T) / 150))
    veil = z**0.7 * neut * (2.2e-25 * np.exp(-(np.maximum(L, 0.1) - 0.40) / 0.055) * (L < 0.6) * np.minimum(1, np.exp(np.minimum((L - 0.12) / 0.03, 1)))
                            + 1.5e-26 * np.exp(-np.maximum(L - 0.45, 0) / 0.15))
    k = k + np.minimum(veil, 4e-22) * (5777 / T)**1.5 * (1 + (4700 / T)**9 / (1 + (2700 / T)**8)) * (0.6 + 0.4 * (pg / 1e5)**0.3)
    # Ultraviolet iron-group lines of hot stars.
    k = k + 1.2e-25 * z * np.exp(-(np.log(L / 0.13) / 0.55)**2) * np.exp(-(np.log(T / 22000) / 0.6)**2)
    # Molecules. TiO vanishes when it condenses below ~2000 K and dissociates above ~3800 K.
    tio = z**1.3 * 6e-23 / (1 + np.exp(np.minimum((T - 3150) / 190, 300))) / (1 + np.exp((2050 - T) / 120))
    d = np.zeros_like(lam)
    for head, reach, a in TIO:
        d = d + a * np.where(lam >= head, np.exp(-np.maximum(lam - head, 0) / reach), np.exp(np.minimum(lam - head, 0) / 0.002))
    k = k + tio * d[:, None]
    water = z**0.8 * 1.2e-23 / (1 + np.exp(np.minimum((T - 2700) / 260, 300)))
    k = k + water * (gauss(lam, H2O) + 0.0015 + 0.03 * (lam > 4.5))[:, None]
    methane = z**0.8 * 2.5e-23 / (1 + np.exp(np.minimum((T - 1150) / 90, 300)))
    k = k + methane * gauss(lam, CH4)[:, None]
    # Sodium and potassium resonance wings, pressure broadened, lost to condensation below ~800 K.
    alk = z * np.minimum(pg / 1e6, 3)**0.8 / (1 + np.exp(np.minimum((T - 3000) / 300, 300))) / (1 + np.exp((700 - T) / 60))
    for c, w, a in ((0.589, 0.035, 1.2e-23), (0.768, 0.045, 1.2e-23)):
        k = k + a * alk / (1 + ((L - c) / w)**2)**1.5 * np.exp(-((L - c) / 0.18)**2)
    # H2 pair absorption, Borysow-like broad curve at 2.4 um, rising with pressure.
    k = k + 9e-26 * (pg / 1e6) * (900 / T) * h2**2 * (gauss(lam, [(2.4, 0.35, 1.0), (1.2, 0.12, 0.02)])[:, None] + (L > 4.5) * 6 * (L / 17)**-0.5)
    ray = 5.8e-29 * (n0 + 1.4 * h2) / np.maximum(L, 0.13)**4 * (1 + 0.02 / np.maximum(L, 0.13)**2)
    sca = SIGMA_T * ne + ray
    if cloud:
        # Silicate and iron cloud: base at 1750 K, about one scale height thick, grey to 2 um, falling beyond.
        prof = np.exp(-0.5 * ((T - 1500) / 210)**2)
        k = k + cloud * 9e-24 * z * prof * np.minimum(1, (2.0 / L)**1.2 + 0.35 * np.exp(-((L - 9.5) / 1.2)**2))
    mass = MP * (1 + 4 * a_he) * 1.01
    return k + sca, sca, mass, pe


def rosseland(lam, k, t):
    nu = C / (lam * 1e-4)
    db = (planck_nu(nu[:, None], t[None] * 1.005) - planck_nu(nu[:, None], t[None] * 0.995))
    w = np.abs(np.gradient(nu))[:, None] * np.maximum(db, 1e-300)
    return w.sum(0) / (w / k).sum(0)


def hopf(tau):
    return 0.7104 - 0.1331 * np.exp(-3.4488 * tau)


class Atmosphere:
    def __init__(self, teff, logg, feh=0.0, cloud=None):
        z = 10.0**feh; g = 10.0**logg
        self.teff, self.logg, self.feh = teff, logg, feh
        t = teff * (0.75 * (TAU + hopf(TAU)))**0.25
        if teff < 8500:  # surface convection flattens the deep gradient; lines cool the top a little
            deep = np.maximum(TAU / 1.5, 1e-9)
            t = np.where(TAU > 1.5, teff * (0.75 * (1.5 + hopf(1.5)))**0.25 * deep**0.12, t)
            # Line cooling of the outer layers, stronger in cool stars (ours, sized to match limb darkening).
            cool = 0.03 + 0.17 * float(np.clip((5200 - teff) / 1500, 0, 1))
            t = t * (1 - cool * min(z, 2)**0.3 * np.clip(-np.log10(TAU / 0.1) / 4, 0, 1))
        if cloud is None:
            cloud = float(np.clip((teff - 1150) / 250, 0, 1) * np.clip((2500 - teff) / 300, 0, 1))
        # Hydrostatic: dP/dlntau = g tau / kappa_R, second-order stepping with the previous column as a guess.
        p = np.sqrt(g * TAU) * 30
        for it in range(14):
            k, sca, mass, pe = opacity(LAM, t, p, z, cloud)
            kr = rosseland(LAM, k, t) / mass
            y = g * TAU / kr
            lt = np.log(TAU)
            new = y[0] + np.concatenate([[0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(lt))])
            if np.max(np.abs(np.log(new / p))) < 2e-3:
                p = new; break
            p = np.exp(0.35 * np.log(p) + 0.65 * np.log(new))
        self.t, self.p, self.kr, self.pe = t, p, kr, pe
        ratio = k / mass / kr[None]
        y = ratio * TAU[None]
        self.tau_l = y[:, :1] + np.concatenate([np.zeros((len(LAM), 1)), np.cumsum(0.5 * (y[:, 1:] + y[:, :-1]) * np.diff(lt), 1)], 1)
        nu = C / (LAM * 1e-4); self.nu = nu
        s = planck_nu(nu[:, None], t[None])
        self.i = np.stack([self._formal(s, mu) for mu in MU], 1)  # [lam, mu]
        self.f = np.pi * 2 * self._mu_int(self.i)                  # flux at the surface, erg/s/cm2/Hz
        raw = np.trapezoid(self.f[::-1], nu[::-1])
        self.flux_error = raw / (SB * teff**4) - 1
        # Energy conservation: scale to sigma T^4. The factor is reported, not hidden.
        self.i *= SB * teff**4 / raw; self.f *= SB * teff**4 / raw

    def _formal(self, s, mu):
        x = self.tau_l / mu
        e = np.exp(-np.minimum(x, 700)); dx = np.maximum(np.diff(x, axis=1), 1e-30)
        a, b = s[:, :-1], s[:, 1:]; slope = (b - a) / dx
        seg = e[:, :-1] * (a + slope) - e[:, 1:] * (b + slope)
        small = dx < 1e-4
        seg = np.where(small, 0.5 * (a + b) * dx * e[:, :-1], seg)
        return s[:, 0] * -np.expm1(-x[:, 0]) + seg.sum(1) + s[:, -1] * e[:, -1]

    @staticmethod
    def _mu_int(i):
        """Integral of I mu dmu, exact for I piecewise linear in mu, constant below the first node."""
        out = i[..., 0] * MU[0]**2 / 2
        for k in range(len(MU) - 1):
            a, b = MU[k], MU[k + 1]
            sl = (i[..., k + 1] - i[..., k]) / (b - a)
            out = out + (i[..., k] - sl * a) * (b * b - a * a) / 2 + sl * (b**3 - a**3) / 3
        return out

    def band_i(self, band):
        """Mean I_nu over a band at each MU."""
        _, lo, hi = BANDS[band]
        x = np.geomspace(lo, hi, 25)
        return np.array([np.interp(x, LAM, self.i[:, m]).mean() for m in range(len(MU))])

    def band_f(self, band):
        return np.pi * 2 * self._mu_int(self.band_i(band))

    def flux_at(self, um):
        return np.exp(np.interp(np.log(um), np.log(LAM), np.log(np.maximum(self.f, 1e-300))))


@lru_cache(maxsize=512)
def atmosphere(teff, logg, feh=0.0, cloud=None):
    return Atmosphere(float(teff), float(logg), float(feh), cloud)


def quadratic_ld(i_mu):
    """Least-squares u1, u2 of I(mu)/I(1) = 1 - u1 (1-mu) - u2 (1-mu)^2."""
    x = 1 - MU[2:]; y = 1 - i_mu[2:] / i_mu[-1]
    return np.linalg.lstsq(np.stack([x, x * x], 1), y, rcond=None)[0]
