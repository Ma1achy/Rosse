"""From stars, gas and dust in a galaxy to light in any band we choose.

Star spectra are the repository's own table (FSPS, default_sed_v2.json), so a
far smudge and a near galaxy shine with the same stars. Units inside: L_nu in
erg/s/Hz per solar mass formed, wavelengths in micron.
"""
from __future__ import annotations
import json
import pathlib
from functools import lru_cache
import numpy as np
import cosmology as co
import gas

_ROOT = pathlib.Path(__file__).resolve().parents[3] / "src" / "photometric"
_T = json.loads((_ROOT / "default_sed_v2.json").read_text())
WAVE = np.array(_T["scrubber"]["wavelength_um"])
K_EXT = np.array(_T["scrubber"]["k_ext"])
K_EXT = K_EXT / np.interp(0.55, WAVE, K_EXT)                 # A(lambda)/A(V)
LOGZ = np.array(_T["grids"]["log10_z_solar"])
LOGA = np.array(_T["grids"]["log10_age_yr"])
_ML = np.array(_T["grids"]["mass_to_light_r_solar"])
_STAR = np.array(_T["scrubber"]["star_cont"])                 # [Z][age][wave], AB per Lsun_r
_NEB = np.array(_T["scrubber"]["star_neb_delta"])
# 1e6 Lsun,r at 1 Mpc is flux nmgy; nmgy = 3.631e-29 erg/s/cm2/Hz
_U = _T["units"]["lum_1e6_lsun_r_to_nmgy_mpc2"] * 1e-6 * 3.631e-29 * 4 * np.pi * (3.0857e24) ** 2
STAR = _STAR * _U / _ML[..., None]                            # erg/s/Hz per Msun
NEB = _NEB * _U / _ML[..., None]
STAR = np.where(WAVE < 0.0912, 0, STAR)


@lru_cache(maxsize=None)
def _cum():
    """Integral over age from 0 to each grid age, per Msun/yr of constant rate."""
    a = 10**LOGA
    edge = np.concatenate([[0], np.sqrt(a[1:] * a[:-1]), [a[-1]]])
    w = np.diff(edge)
    return edge, w


def population(age_gyr, logz, tau=None, neb=1.0, young=None):
    """L_nu(WAVE) per Msun formed for a rate rising (tau<0) or falling with e-fold
    tau (Gyr), seen `age_gyr` after it began. young: only ages below this (yr);
    negative: only ages above."""
    edge, _ = _cum()
    T = age_gyr * 1e9
    lo, hi = np.minimum(edge[:-1], T), np.minimum(edge[1:], T)
    if young is not None:
        lo, hi = (lo, np.minimum(hi, young)) if young > 0 else (np.maximum(lo, -young), hi)
        hi = np.maximum(hi, lo)
    if tau is None:
        w = hi - lo
        tot = T
    else:
        k = 1 / (tau * 1e9)
        w = (np.exp(k * hi) - np.exp(k * lo)) / k            # rate ~ exp(k * age)
        tot = (np.exp(k * T) - 1) / k
    z = np.clip(logz, LOGZ[0], LOGZ[-1])
    j = min(int(np.searchsorted(LOGZ, z, "right")) - 1, len(LOGZ) - 2)
    f = (z - LOGZ[j]) / (LOGZ[j + 1] - LOGZ[j])
    s = (1 - f) * (STAR[j] + neb * NEB[j]) + f * (STAR[j + 1] + neb * NEB[j + 1])
    return w @ s / tot


def planck_nu(T, lam=WAVE):
    x = 14387.8 / (lam * T)
    return 1.4745e-47 * (2.99792e14 / lam) ** 3 / np.expm1(np.minimum(x, 500))


def quasar(lam=WAVE):
    """Accretion light, erg/s/Hz per erg/s of total output (bolometric
    correction 5 at 3000 A), with broad hydrogen and carbon lines."""
    nu = 2.99792e14 / lam
    f = np.where(lam > 0.1216, (lam / 0.3) ** 0.44, (0.1216 / 0.3) ** 0.44 * (lam / 0.1216) ** 1.57)
    f = f + 0.55 * np.exp(-0.5 * (np.log(lam / 3.0) / 0.55) ** 2) * 6
    for l0, w, a in ((0.1216, .02, 3.0), (0.1549, .018, 1.1), (0.1909, .02, .5), (0.2798, .015, .5), (0.4861, .014, .5), (0.6563, .013, 2.2)):
        f = f + a * f * np.exp(-0.5 * (np.log(lam / l0) / w) ** 2)
    return f / (5 * 2.99792e14 / 0.3)


def red_dot(lam=WAVE):
    """Compact red source: a dense ~5000 K envelope of gas with a deep Balmer
    break, plus a faint blue host (V-shaped spectrum), strong broad H-alpha.
    Shape is a model; numbers follow the 5000-6000 K envelope reading."""
    f = planck_nu(5000, lam)
    f = f / np.interp(0.55, lam, f)
    f = f * (1 - 0.75 / (1 + np.exp(np.minimum((lam - 0.372) / 0.008, 300))))
    f = f + 0.05 * (lam / 0.3) ** -0.2 * (lam > 0.0912)
    return f + 5.0 * np.exp(-0.5 * (np.log(lam / 0.6563) / 0.013) ** 2)


# --- bands ---------------------------------------------------------------------
BANDS = {                       # centre, width (micron); flat responses
    "u": (0.355, 0.06), "b": (0.45, 0.09), "g": (0.55, 0.09), "r": (0.65, 0.10),
    "f606w": (0.59, 0.23), "f090w": (0.90, 0.19), "f115w": (1.15, 0.23), "f150w": (1.50, 0.32), "f200w": (1.99, 0.46),
    "f277w": (2.78, 0.67), "f356w": (3.57, 0.79), "f444w": (4.40, 1.02),
}
EYE = ("r", "g", "b")


def band_mean(spec, z, lo_hi, igm=True):
    """Mean observed L_nu (rest erg/s/Hz, times 1+z) in an observed band."""
    c, w = lo_hi
    l = np.linspace(c - w / 2, c + w / 2, 48)
    f = np.interp(l / (1 + z), WAVE, spec, left=0, right=0)
    if igm and z > 0:
        f = f * gas.transmission(l, z)
    return f.mean() * (1 + z)


def flux_njy(Lnu_obs, z):
    d = co.luminosity_distance(z) * 3.0857e24
    return Lnu_obs / (4 * np.pi * d * d) * 1e32


def metals(Ms, z):
    """log10 Z/Zsun of the gas: mass-metallicity relation, falling with z."""
    return np.clip(0.10 - 0.30 * np.maximum(10.4 - np.log10(np.maximum(Ms, 1e5)), 0) - 0.085 * np.minimum(z, 10), -2.2, 0.3)


def spectrum(Ms, sfr, z, auv, quiet, lagn=0.0, red=False):
    """Rest L_nu of a whole galaxy, split (old stars, young stars, nucleus).

    The young part (< 10 Myr) carries the emission lines and more dust."""
    t = float(co.age(z))
    z0 = metals(Ms, z)
    start = 0.25 + 0.55 * min(t / 3, 1) if z > 3 else 0.7
    T = max(t * start, 0.03)
    formed = Ms / 0.6
    # shape of the past set by the present rate: tau solves sfr*T/formed
    s = np.clip(sfr * T * 1e9 / formed, 1e-3, 30)
    from scipy.optimize import brentq
    f = lambda k: (k / np.expm1(k) if abs(k) > 1e-6 else 1.0) - s       # rate now / mean rate
    k = brentq(f, -35, 12)
    tau = T / k if abs(k) > 1e-6 else None
    old = formed * population(T, z0, tau, young=-1e7, neb=0.0)
    yng = sfr * 1e7 * population(0.01, z0, None)
    av = auv / np.interp(0.15, WAVE, K_EXT)
    dust = 10 ** (-0.4 * av * K_EXT)
    nuc = lagn * quasar() * 10 ** (-0.4 * 0.2 * K_EXT)
    if red:
        nuc = nuc * 0 + 10 ** (43.6) / 5.5e14 * red_dot()
    return old * (0.35 + 0.65 * dust), yng * dust, nuc
