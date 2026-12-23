"""Gas between galaxies: when each place was ionised, how hot the rest is,
what the 21 cm line shows, and what neutral hydrogen takes from light passing.

APPROXIMATE throughout: photon counting (Furlanetto, Zaldarriaga & Hernquist
2004 form) for the bubbles, box-averaged heating and Lyman-alpha for the spins.
The first stars and everything above z = 14.5 are models, not measurements.
"""
from __future__ import annotations
import numpy as np
from scipy.special import erfc
import cosmology as co
import galaxies as ga

T_MIN = 1e4          # K: haloes able to cool by atomic hydrogen


def m_cool(z):
    """Halo mass at 10^4 K (Barkana & Loeb 2001 form, by inversion of t_virial)."""
    return 1e8 * (T_MIN / co.t_virial(1e8, z)) ** 1.5


def m_mini(z):
    """Smallest halo that makes stars through molecular hydrogen: about
    2000 K (range in the literature: a factor of three each way)."""
    return 1e6 * (1500 / co.t_virial(1e6, z, 1.22)) ** 1.5


# --- cosmic mean star formation and the ionising budget ----------------------
def _mean_sfrd():
    zs = np.concatenate([np.arange(0, 40, 0.5), [45, 50]])
    lm = np.linspace(5.5, 15.5, 260)
    M = 10**lm
    out = []
    for z in zs:
        w = co.hmf_st(M, z) * np.log(10) * (lm[1] - lm[0])
        s = ga.star_formation(M, ga.mean_growth(M, z), z) * (M > m_cool(z))
        Mq = 10 ** (12.05 + 0.16 * min(z, 6))
        s = s / (1 + (M / Mq) ** 3)
        out.append((w * s).sum())
    return zs, np.array(out)


_SZ, _SF = _mean_sfrd()


def sfrd(z):
    return np.exp(np.interp(z, _SZ, np.log(np.maximum(_SF, 1e-30))))


XI = 10**53.3        # ionising photons per second per Msun/yr
F_ESC = 0.21         # share that escapes: tuned so that ionisation ends near z = 5.6
CLUMP = 3.0


def _history():
    """Mean ionised share from photons made against hydrogen and recombination."""
    zs = np.linspace(40, 4.5, 3000)
    nh = co.NH0 * 2.938e73                     # atoms per cMpc^3
    Q = np.zeros_like(zs)
    q = 0.0
    for i in range(1, len(zs)):
        z = zs[i]
        dt = (zs[i - 1] - z) * co.GYR * 3.156e16 / ((1 + z) * co.E(z))
        src = F_ESC * XI * sfrd(z) / nh
        rec = CLUMP * 2.6e-13 * 1.08 * co.NH0 * (1 + z) ** 3
        q = min((q + dt * src) / (1 + dt * rec), 1.0)
        Q[i] = q
    return zs[::-1], Q[::-1]


_QZ, _QQ = _history()


def ionised_mean(z):
    return np.where(np.asarray(z) < _QZ[0], 1.0, np.interp(z, _QZ, _QQ))


def optical_depth():
    z = np.linspace(0, 40, 4000)
    x = ionised_mean(z) * (1.08 + 0.08 * (z < 3))
    dl = co.DH / ((1 + z) * co.E(z)) * 3.0857e24
    return np.trapezoid(6.6524e-25 * co.NH0 * (1 + z) ** 3 * x * dl, z)


def _smooth_mean(z):
    # the count of photons made, not capped at one, so that late places order too
    q = ionised_mean(z)
    late = 1.0 * np.exp(0.9 * np.maximum(5.6 - z, 0))
    return np.where(q >= 0.99, late, q)


BUBBLE_RADII = np.geomspace(1.0, 45, 10)                # cMpc


def bubble_growth(delta, h, pad_free=True):
    """Growth factor at which each cell of a density box is ionised.

    The raw threshold runs late; its clock is remapped once so that the volume
    in bubbles follows the photon count (table CLOCK, made by calibrate.py)."""
    import scipy.fft as sf
    n = delta.shape
    k = [2 * np.pi * np.fft.fftfreq(m, h) for m in n[:2]] + [2 * np.pi * np.fft.rfftfreq(n[2], h)]
    K = np.sqrt(k[0][:, None, None] ** 2 + k[1][None, :, None] ** 2 + k[2] ** 2)
    F = sf.rfftn(delta, workers=4)
    D = np.full(n, np.inf, np.float32)
    for R in BUBBLE_RADII:
        if R < 0.8 * h:
            continue
        D = np.minimum(D, reionised_growth(sf.irfftn(F * co._tophat(K * R), n, workers=4), R))
    return remap_clock(D)


def _clock():
    import json, pathlib
    p = pathlib.Path(__file__).with_name("results") / "bubble_clock.json"
    return json.loads(p.read_text()) if p.exists() else None


def remap_clock(D):
    c = _clock()
    return D if c is None else np.interp(D, c["raw"], c["true"])


def reionised_growth(delta_smooth, R):
    """Growth factor at which a place sits in a bubble of radius >= R (cMpc).

    delta_smooth: linear density today, smoothed over R. The local collapsed
    share follows the extended Press-Schechter form; a place turns ionised when
    it reaches the share the whole universe has when it is half done."""
    z = np.linspace(0.5, 30, 240)
    D = co.growth(z)
    s2 = co.sigma(m_cool(z)) ** 2 - float(co.sigma_r(R)) ** 2
    # needed collapsed share, scaled so that the mean history comes out right
    nu = co.DELTA_C / D / np.sqrt(2 * co.sigma(m_cool(z)) ** 2)
    f_mean = erfc(nu)
    zeta = np.maximum(_smooth_mean(z), 1e-30) / f_mean            # effective photons per collapsed atom
    need = np.minimum(1 / np.maximum(zeta, 1e-30), 0.999)
    # erfc((dc/D - delta)/sqrt(2 s2)) = need  ->  delta threshold at each z
    from scipy.special import erfcinv
    thr = co.DELTA_C / D - np.sqrt(2 * s2) * erfcinv(need)
    thr = np.maximum.accumulate(thr)           # later is always easier
    return np.interp(delta_smooth, thr, D, left=float(D[0]), right=float(D[-1]))


# --- gas temperature and 21 cm ------------------------------------------------
F_X = 1.0            # X-ray output per star formation, local starbursts = 1


def _spins():
    zs = np.linspace(6, 300, 6000)[::-1]
    tk = co.t_gas(zs).copy()
    T = float(tk[0])
    Tk = np.empty_like(zs)
    for i, z in enumerate(zs):
        if i:
            dz = zs[i - 1] - z
            base = tk[i] / tk[i - 1]
            T *= base
            # 3.4e40 erg/s per Msun/yr (Furlanetto 2006), a fifth of it as heat
            dt = dz * co.GYR * 3.156e16 / ((1 + z) * co.E(z))
            eps = 0.2 * F_X * 3.4e40 * sfrd(z) * (z < 50)
            T += 2 / 3 * eps * dt / (1.380649e-16 * co.NH0 * 1.08 * 2.938e73)
        Tk[i] = T
    return zs[::-1], Tk[::-1]


_TZ, _TK = _spins()


def heated(z):
    """Mean temperature of gas not yet ionised, K."""
    return np.interp(z, _TZ, _TK)


def wf_coupling(z):
    """Lyman-alpha coupling of spins to gas, from the photons of the stars."""
    # 9690 photons per baryon between Ly-alpha and the limit (Barkana & Loeb 05)
    z = np.asarray(z, float)
    n_dot = 9690 * sfrd(z) / 1.6726e-24 * 1.989e33 / 3.156e7      # /s/cMpc^3
    reach = (32 / 27 - 1) * (1 + z) * co.DH / co.E(z)              # cMpc
    band = 1.0969e7 * 2.998e8 * (1 - 0.25)                        # Hz, Lya..limit
    J = (1 + z) ** 2 / (4 * np.pi) * n_dot * reach * 3.0857e24 / (3.0857e24) ** 3 / band
    return 1.81e11 * J / (1 + z)


def _kappa_hh(T):
    """H-H spin exchange rate, cm^3/s (Zygelman 2005, fit of Kuhlen+ 2006)."""
    T = np.maximum(T, 1.0)
    return np.where(T < 10, 3.6e-16 * T**3.64 * np.exp(6.035 / T), 3.1e-11 * T**0.357 * np.exp(-32 / T))


def brightness21(z, delta=0.0, x_ion=0.0, tk=None):
    """Brightness against the microwave background, mK."""
    tg = co.t_cmb(z)
    tk = heated(z) if tk is None else tk
    nh = co.NH0 * (1 + z) ** 3 * (1 + np.asarray(delta))
    xc = 0.0682 / (2.85e-15 * tg) * nh * _kappa_hh(tk)
    xa = wf_coupling(z)
    ts = (1 + xc + xa) / (1 / tg + (xc + xa) / tk)
    return 27 * (1 - np.asarray(x_ion)) * (1 + np.asarray(delta)) * (co.OB * co.H**2 / 0.023) * np.sqrt(
        0.15 / (co.OM * co.H**2) * (1 + z) / 10) * (1 - tg / ts)


# --- the forest of hydrogen lines -------------------------------------------
_LYMAN = np.array([1215.67, 1025.72, 972.537, 949.743, 937.803, 930.748])
_STREN = np.array([1.0, 0.47, 0.27, 0.18, 0.13, 0.10])     # relative mean opacity


def tau_alpha(z):
    """Mean Ly-alpha opacity: Becker+ 2013 below z = 5, steepening to the
    values seen at z = 5-6, and effectively opaque beyond."""
    z = np.asarray(z, float)
    a = 0.751 * ((1 + z) / 4.5) ** 2.90 - 0.132
    return np.maximum(a, 0) * np.where(z > 5, ((1 + z) / 6) ** 7, 1)


def transmission(lam_obs_um, z):
    """Mean share of light reaching us from a source at z."""
    lam = np.asarray(lam_obs_um, float) * 1e4
    tau = np.zeros_like(lam)
    for l0, s in zip(_LYMAN, _STREN):
        zl = lam / l0 - 1
        tau += np.where((zl < z) & (zl > 0), s * tau_alpha(np.maximum(zl, 0)), 0)
    zc = lam / 911.75 - 1                       # continuum: Lyman-limit systems
    tau += np.where((zc < z) & (zc > 0), 0.25 * np.maximum((1 + z) ** 1.5 - (1 + zc) ** 1.5, 0) * ((1 + z) / 4) ** 1.5, 0)
    # damping wing of a mostly neutral universe on the red side
    x = 1 - float(ionised_mean(z))
    if x > 0.01:
        d = np.maximum(lam / (1215.67 * (1 + z)) - 1, 1e-4)
        gp = 4.0e5 * x * ((1 + z) / 7) ** 1.5
        tau += np.where(lam > 1215.67 * (1 + z), gp * 2.02e-8 / np.pi / (d + 2e-3), 0)
    return np.exp(-np.minimum(tau, 60))
