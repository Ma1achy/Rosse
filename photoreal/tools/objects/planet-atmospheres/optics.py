"""Light and matter: starlight, eye response, gas scattering, particle scattering.

SI units. Wavelength in micrometres. Spectral radiance in W m^-2 sr^-1 um^-1.
EXACT: Planck, Lorentz-Mie series, Rayleigh formula. TABLES: typed from memory
(labelled PRIOR in docs/objects/planet-atmospheres.md) unless noted there.
"""
import numpy as np
from numba import njit

H, C, KB, NA = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 6.02214076e23
RGAS = KB * NA
LOSCHMIDT = 2.686780111e25            # m^-3 at 273.15 K, 101325 Pa
AU, RSUN = 1.495978707e11, 6.957e8

# ---------------------------------------------------------------- starlight
def planck(lam_um, T):
    """W m^-2 sr^-1 um^-1."""
    l = np.asarray(lam_um, float) * 1e-6
    return 2 * H * C**2 / l**5 / np.expm1(np.minimum(H * C / (l * KB * T), 700)) * 1e-6

# Solar irradiance at 1 au, smoothed, W m^-2 nm^-1 = kW m^-2 um^-1. PRIOR.
_SUN = np.array([[.30, .50], [.32, .72], [.35, .99], [.38, 1.12], [.40, 1.53], [.42, 1.75], [.45, 2.02], [.48, 2.05],
                 [.50, 1.92], [.55, 1.87], [.60, 1.75], [.65, 1.58], [.70, 1.43], [.75, 1.27], [.80, 1.12], [.90, .90], [1.0, .74], [1.25, .45],
                 [1.6, .245], [2.2, .083], [3., .026], [5., .0039]])
def sun_irradiance(lam):
    lam = np.asarray(lam, float)
    return 1e3 * np.where(lam < .3, planck(lam, 5000) * 6.8e-8, np.exp(np.interp(np.log(lam), np.log(_SUN[:, 0]), np.log(_SUN[:, 1]))))

def star_irradiance(lam, T=5772., radius_sun=1., dist_au=1.):
    """The Sun from its table; any other star a Planck curve of the same radius rule."""
    if T == 5772. and radius_sun == 1.:
        return sun_irradiance(lam) / dist_au**2
    return np.pi * planck(lam, T) * (radius_sun * RSUN / (dist_au * AU))**2

# ------------------------------------------------------------------- the eye
def _g(x, m, a, b):
    return np.exp(-.5 * ((x - m) / np.where(x < m, a, b))**2)
def cie(lam):
    """CIE 1931 colour matching, multi-lobe fit of Wyman, Sloan & Shirley 2013 (PRIOR)."""
    x = np.asarray(lam, float) * 1e3
    return np.stack([1.056 * _g(x, 599.8, 37.9, 31.0) + .362 * _g(x, 442.0, 16.0, 26.7) - .065 * _g(x, 501.1, 20.4, 26.2),
                     .821 * _g(x, 568.8, 46.9, 40.5) + .286 * _g(x, 530.9, 16.3, 31.1),
                     1.217 * _g(x, 437.0, 11.8, 36.0) + .681 * _g(x, 459.0, 26.0, 13.8)], -1)

# Ten wavelengths carry the visible (0.38-0.74 um); see tests for the colour error.
LAM = np.linspace(.39, .70, 10)
XYZ2RGB = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])

def _quad(lam, spectrum=None):
    """Weights w so that XYZ = sum w_i L_i, for spectra linear between the samples."""
    fine = np.linspace(.36, .78, 421)
    hat = np.maximum(0, np.stack([np.interp(fine, lam, np.eye(len(lam))[i]) for i in range(len(lam))], -1))
    return 683. * np.einsum('fi,fc->ic', hat, cie(fine)) * (fine[1] - fine[0])

def to_xyz(L, lam=None):
    """L[..., wavelength] in W m^-2 sr^-1 um^-1 -> XYZ, with Y in cd m^-2."""
    return np.asarray(L) @ _quad(LAM if lam is None else lam)
def xyz_to_rgb(X):
    return np.asarray(X) @ XYZ2RGB.T
def to_rgb(L, lam=None):
    """Linear sRGB with luminance in cd m^-2 (white is D65)."""
    return xyz_to_rgb(to_xyz(L, lam))

def chroma(L, lam=None):
    X = to_xyz(L, lam); return X[..., :2] / X.sum(-1, keepdims=True)

def cct(L, lam=None):
    """McCamy's correlated colour temperature."""
    x, y = np.moveaxis(chroma(L, lam), -1, 0); n = (x - .3320) / (.1858 - y)
    return 449 * n**3 + 3525 * n**2 + 6823.3 * n + 5520.33

# ------------------------------------------------------------------- gases
# molar mass kg/mol, (n-1)*1e6 at 273 K 1 atm near 0.55 um, dispersion B um^2, King factor, heat capacity cp/R
GAS = {
    'N2':  (.028013, 298., .0077, 1.035, 3.5), 'O2': (.031998, 272., .0051, 1.096, 3.5),
    'Ar':  (.039948, 283., .0056, 1.000, 2.5), 'CO2': (.04401, 449., .0061, 1.150, 4.6),
    'H2':  (.002016, 139., .0075, 1.022, 3.4), 'He': (.0040026, 35.0, .0023, 1.000, 2.5),
    'CH4': (.016043, 441., .0130, 1.000, 4.3), 'H2O': (.018015, 254., .0070, 1.001, 4.0),
    'SO2': (.064066, 686., .0120, 1.060, 4.8), 'O': (.015999, 135., .0060, 1.0, 2.5),
}
AIR = {'N2': .7808, 'O2': .2095, 'Ar': .0093, 'CO2': .0004}

def molar_mass(mix):
    return sum(f * GAS[k][0] for k, f in mix.items()) / sum(mix.values())
def refractivity(mix, lam):
    """n - 1 at 273.15 K and 1 atm."""
    lam = np.asarray(lam, float)
    return sum(f * GAS[k][1] * 1e-6 * (1 + GAS[k][2] / lam**2) / (1 + GAS[k][2] / .55**2) for k, f in mix.items())
def king(mix, lam=None):
    w = {k: f * GAS[k][1]**2 for k, f in mix.items()}
    return sum(w[k] * GAS[k][3] for k in w) / sum(w.values())
def rayleigh_sigma(mix, lam):
    """Scattering cross-section per molecule, m^2. Each gas alone, then averaged."""
    l = np.asarray(lam, float) * 1e-6; out = 0
    for k, f in mix.items():
        n = 1 + refractivity({k: 1.}, lam)
        out = out + f * 24 * np.pi**3 / (l**4 * LOSCHMIDT**2) * ((n**2 - 1) / (n**2 + 2))**2 * GAS[k][3]
    return out
def rayleigh_phase(mu, F=1.05):
    """4 pi p for molecules with King factor F; mean 1."""
    d = 6 * (F - 1) / (3 + 7 * F); g = d / (2 - d)
    return 3 / (4 * (1 + 2 * g)) * (1 + 3 * g + (1 - g) * np.asarray(mu)**2)

# absorption cross-sections per molecule, m^2; smooth, no line structure
_O3 = np.array([[.29, 1500.], [.30, 390.], [.31, 100.], [.32, 28.], [.33, 6.5], [.34, 1.8], [.35, .3], [.36, .06], [.40, .012], [.43, .07], [.45, .18], [.475, .55],
                [.50, 1.2], [.525, 2.2], [.55, 3.35], [.575, 4.75], [.60, 5.1], [.625, 3.8], [.65, 2.55], [.675, 1.5], [.70, .88], [.75, .40], [.80, .25], [.90, .05], [1., .01]])
_CH4 = np.array([[.40, 1e-5], [.44, 1e-3], [.46, 5e-4], [.486, .012], [.50, 5e-4], [.52, 2e-3], [.543, .045], [.56, 5e-3], [.576, .035], [.59, 6e-3], [.60, .03],
                 [.619, .42], [.635, .03], [.65, .015], [.667, .08], [.68, .02], [.703, .25], [.715, .8], [.727, 3.3], [.74, .35], [.75, .02], [.77, .04], [.79, .45],
                 [.82, .05], [.842, .3], [.862, 3.2], [.889, 25.], [.91, 1.5], [.938, .05], [.97, 1.5], [1., 6.], [1.05, .1], [1.15, 30.], [1.28, .5], [1.4, 200.], [1.6, 2.], [1.7, 300.], [2., 3.], [2.3, 1000.], [3.3, 1e4]])
def ozone_sigma(lam):
    return 1e-25 * np.exp(np.interp(lam, _O3[:, 0], np.log(_O3[:, 1])))
def methane_sigma(lam):
    """Band-averaged; per (km amagat) table divided by one km amagat of molecules."""
    return np.exp(np.interp(lam, _CH4[:, 0], np.log(_CH4[:, 1]))) / (LOSCHMIDT * 1e3)
def sodium_sigma(lam, T=1400., p_bar=.1):
    """Pressure-broadened Na and K resonance doublets, Lorentz wings cut off: hot giants only."""
    lam = np.asarray(lam, float); out = 0
    for l0, f in ((.5893, .96), (.7682, 1.02)):
        x = (1 / lam - 1 / l0) * 1e4; w = .1 * p_bar * (T / 2000)**-.7 * 1.5
        out = out + 8.85e-13 * f * w / np.pi / (x**2 + w**2) * np.exp(-np.abs(x) / 3000.)
    return out * 1e-4

# --------------------------------------------------------------- particles
@njit(cache=True)
def _mie(x, m, mu):
    """Lorentz-Mie for one size: Qext, Qsca, g, intensity (S11) at mu."""
    nmax = int(x + 4.05 * x**(1 / 3) + 2); mx = m * x
    nd = int(max(nmax, abs(mx)) + 16)
    D = np.zeros(nd + 1, np.complex128)
    for n in range(nd, 0, -1): D[n - 1] = n / mx - 1 / (D[n] + n / mx)
    p0, p1 = np.cos(x), np.sin(x); c0, c1 = -np.sin(x), np.cos(x)
    S1 = np.zeros(mu.size, np.complex128); S2 = np.zeros(mu.size, np.complex128)
    pi0 = np.zeros(mu.size); pi1 = np.ones(mu.size)
    qe = qs = gg = 0.; ap = bp = 0j
    for n in range(1, nmax + 1):
        p = (2 * n - 1) * p1 / x - p0; c = (2 * n - 1) * c1 / x - c0
        xi, xi1 = complex(p, -c), complex(p1, -c1)
        ta = D[n] / m + n / x; tb = D[n] * m + n / x
        a = (ta * p - p1) / (ta * xi - xi1); b = (tb * p - p1) / (tb * xi - xi1)
        qe += (2 * n + 1) * (a + b).real; qs += (2 * n + 1) * (abs(a)**2 + abs(b)**2)
        gg += (2 * n + 1) / (n * (n + 1)) * (a * b.conjugate()).real
        if n > 1: gg += (n - 1) * (n + 1) / n * (ap * a.conjugate() + bp * b.conjugate()).real
        f = (2 * n + 1) / (n * (n + 1))
        tau = n * mu * pi1 - (n + 1) * pi0
        S1 += f * (a * pi1 + b * tau); S2 += f * (a * tau + b * pi1)
        pi0, pi1 = pi1, ((2 * n + 1) * mu * pi1 - (n + 1) * pi0) / n
        p0, p1, c0, c1 = p1, p, c1, c; ap, bp = a, b
    qe *= 2 / x**2; qs *= 2 / x**2
    return qe, qs, 4 * gg / (x**2 * qs), .5 * (np.abs(S1)**2 + np.abs(S2)**2)

@njit(cache=True)
def _mie_dist(xs, w, m, mu):
    e = s = gs = 0.; I = np.zeros(mu.size); area = 0.
    for i in range(xs.size):
        q, qs, g, i1 = _mie(xs[i], m, mu); a = np.pi * xs[i]**2 * w[i]
        e += q * a; s += qs * a; gs += g * qs * a; area += a; I += i1 * w[i]
    return e / area, s / area, gs / s, I

# angles dense near 0 and 180 degrees
THETA = np.unique(np.concatenate([np.linspace(0, 1, 41)**2 * 5., np.linspace(5, 175, 171), 180 - np.linspace(0, 1, 21)**2 * 5.])) * np.pi / 180
MU = np.cos(THETA)

def mie(lam, r_eff, v_eff, n, k, sizes=60):
    """Gamma (Hansen) size distribution. Returns Qext (per mean geometric area), albedo, g, 4 pi p(THETA)."""
    b = v_eff; r = np.exp(np.linspace(np.log(max(r_eff * .02, 1e-3 * lam)), np.log(r_eff * (1 + 7 * np.sqrt(b))), sizes))
    nr = r**((1 - 3 * b) / b) * np.exp(-(r - r_eff) / (r_eff * b)) * r       # d ln r
    Qe, Qs, g, I = _mie_dist(2 * np.pi * r / lam, nr / nr.max(), complex(n, k), MU)
    I = I / (-np.trapezoid(I, MU) / 2)
    return Qe, Qs / Qe, g, I

def hg(mu, g):
    return (1 - g * g) / (1 + g * g - 2 * g * np.asarray(mu))**1.5
def mean_mu(P):
    """Asymmetry of a tabulated 4 pi p."""
    return np.trapezoid(P * MU, MU) / np.trapezoid(P, MU)
