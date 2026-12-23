"""Star state from mass, age and [Fe/H]. A verbatim copy of evolve.py on branch cloud/stars-close (our own code)."""
# Delete this file and import that one when both branches are merged: there must be one star model.
"""Mass, age and metallicity to radius, luminosity, temperature and phase. APPROXIMATE.

Zero-age luminosity and radius: Tout et al. 1996, solar-metallicity coefficients.
Lifetimes and giant core growth: forms of Hurley, Pols & Tout 2000.
Coefficients are from memory (label PRIOR); the tests pin them to known stars.
Joins between phases are ours. Aim: 10-20 % in radius on the main sequence, a factor 1.5 on giants.
"""
from dataclasses import dataclass
import numpy as np
from core import TSUN, GSUN


@dataclass
class State:
    phase: str      # protostar brown_dwarf main_sequence subgiant red_giant core_helium agb blue_supergiant
                    # red_supergiant lbv wolf_rayet white_dwarf neutron_star black_hole
    mass: float     # current, Msun
    lum: float      # Lsun
    radius: float   # Rsun
    teff: float     # K
    logg: float
    frac: float     # fraction of the phase elapsed


def l_zams(m):
    return (0.39704170 * m**5.5 + 8.52762600 * m**11) / (
        0.00025546 + m**3 + 5.43288900 * m**5 + 5.56357900 * m**7 + 0.78866060 * m**8 + 0.00586685 * m**9.5)


def r_zams(m):
    return (1.71535900 * m**2.5 + 6.59778800 * m**6.5 + 10.08855000 * m**11 + 1.01249500 * m**19
            + 0.07490166 * m**19.5) / (0.01077422 + 3.08223400 * m**2 + 17.84778000 * m**8.5 + m**18.5
                                       + 0.00022582 * m**19.5)


def t_bgb(m):
    """Myr to the base of the giant branch, solar metallicity."""
    return (1593.890 + 2706.708 * m**4 + 146.6143 * m**5.5 + m**7) / (0.0414196 * m**2 + 0.3426349 * m**7)


def r_gb(m, l):
    return 1.1 * m**-0.3 * (l**0.4 + 0.383 * l**0.76)


def r_agb(m, l):
    return 1.125 * m**-0.33 * (l**0.4 + 0.383 * l**0.76)


def r_wd(m):
    """Nauenberg 1972 zero-temperature mass-radius relation, Rsun."""
    x = (m / 1.44)**(2 / 3)
    return 0.0114 * np.sqrt(max(1 / x - x, 1e-6))


def brown_dwarf(m, gyr):
    """Burrows & Liebert 1993 scalings (kappa_R = 0.01). m in Msun."""
    lum = 4e-5 * (1 / gyr)**1.3 * (m / 0.05)**2.64
    teff = 1550 * (1 / gyr)**0.32 * (m / 0.05)**0.83
    return lum, teff


def _state(phase, m, l, r, frac):
    t = TSUN * (l / r**2)**0.25
    return State(phase, m, l, r, t, np.log10(GSUN * m / r**2), frac)


def evolve(mass, age_myr, feh=0.0):
    m, t = float(mass), float(age_myr)
    # Metal-poor stars are hotter and brighter at one mass (opacity). Ours, fitted by eye to isochrone
    # trends: main-sequence L and Teff at [Fe/H] = -2 are +0.25 dex and +10 % at 0.8 Msun.
    poor = -np.clip(feh, -4, 0.5)
    dl, dt = 0.12 * poor * np.exp(-0.05 * m), 0.045 * poor * np.exp(-0.02 * m)
    if feh < -2:  # flatten: opacity is then hydrogen and helium
        dl *= 2 / poor * 1.15; dt *= 2 / poor * 1.15
    if m < 0.075:
        gyr = max(t, 1.0) / 1000
        lum, teff = brown_dwarf(m, gyr)
        teff = min(teff, 3000 - 250 * np.log10(1 + gyr * 100))
        r = max(np.sqrt(lum) * (TSUN / teff)**2, 0.08)
        r = min(r, 0.105 + 0.9 * (max(t, 1.0))**-0.5)
        return _state('brown_dwarf', m, r**2 * (teff / TSUN)**4, r, 0.5)
    life = t_bgb(m) * 10**(-0.10 * poor if m < 3 else 0)
    t_ms = 0.95 * life if m < 1.1 else 0.985 * life
    if m > 25:
        t_ms = life
    lz, rz = l_zams(m) * 10**dl, r_zams(m) * 10**(dl / 2 - 2 * dt)
    # Contraction to the main sequence: Hayashi (fully convective) track, L ~ t^(-2/3).
    t_kh = 40 * max(m, 0.12)**-2.5 if m > 0.35 else 40 * 0.35**-2.5 * (0.35 / m)**0.6
    if t < t_kh:
        th = 3950 * (m / 0.7)**0.17 if m < 2 else 4700
        tz = TSUN * (lz / rz**2)**0.25
        x = (t / t_kh)
        l_h = min(1.4 * m**1.6 * max(t, 0.05)**(-2 / 3) * 1.6, 60 * max(m, 0.3)**1.5)
        l = max(l_h, lz) if x < 0.5 else np.exp(np.interp(x, [0.5, 1], np.log([max(l_h, lz), lz])))
        teff = min(th, tz) + (tz - min(th, tz)) * np.clip((x - 0.25) / 0.75, 0, 1)**1.5
        return _state('protostar', m, l, np.sqrt(l) * (TSUN / teff)**2, x)
    if t < t_ms:
        f = t / t_ms
        # Sun: L 0.70 -> 1.0, R 0.89 -> 1.0 at f = 0.41.
        gl = 0.34 * f + 0.10 * f**3 if m < 1.3 else 0.30 * f + 0.09 * f**3
        gr = (0.10 * f + 0.09 * f**3) if m < 1.1 else (0.22 * f + 0.20 * f**3) if m < 15 else 0.30 * f + 0.28 * f**3
        if m < 0.6:
            gl *= 0.4; gr *= 0.4
        return _state('main_sequence', m, lz * 10**gl, rz * 10**gr, f)
    l_tms, r_tms = lz * 10**(0.44 if m < 1.3 else 0.39), rz * 10**(0.19 if m < 1.1 else 0.42 if m < 15 else 0.58)
    late = (t - t_ms) / t_ms
    if m < 8:
        l_tip = 2500 if m < 2 else 2500 * (m / 2)**1.0
        # Hydrogen-shell core growth: L = D Mc^6, dMc/dt = A L (times in Myr).
        A = 10**max(-4.8, min(-5.7 + 0.8 * m, -4.1 + 0.14 * m))
        l_b = max(2.3 * m**3.2 if m < 2.2 else l_tms * 0.8, 1.2 * l_tms * 0.5)
        if t < life:
            f = (t - t_ms) / (life - t_ms)
            l = l_tms * (l_b / l_tms)**f
            r = r_tms * (r_gb(m, l_b) / r_tms)**f**1.5
            return _state('subgiant', m, l, r, f)
        D = 10**5.37
        t_inf = l_b**(-5 / 6) / (5 * A * D**(1 / 6))
        t_tip = life + t_inf - l_tip**(-5 / 6) / (5 * A * D**(1 / 6))
        if m > 2.2:
            t_tip = life * 1.003
        if t < t_tip:
            f = (t - life) / (t_tip - life)
            left = (l_b**(-5 / 6)) * (1 - f) + f * l_tip**(-5 / 6)
            l = left**(-6 / 5)
            r = r_gb(m, l) * 10**(-2 * 0.03 * poor)
            return _state('red_giant', m, l, r, f)
        t_he = 120.0 if m < 2.2 else 0.18 * t_ms
        l_he = 50.0 if m < 2.2 else 0.9 * l_tms * 1.6
        if t < t_tip + t_he:
            f = (t - t_tip) / t_he
            if m < 2.2:
                r = 10.5 if feh > -1 else 5.0
            else:
                r = 0.55 * r_gb(m, l_he) if m < 4 else r_gb(m, l_he) * (0.35 + 0.5 * (2 * f - 1)**2)
            m_now = m - 0.1 if m < 1.2 else m
            return _state('core_helium', m_now, l_he * (1 + 0.3 * f), r, f)
        t_agb = 12.0 if m < 2.2 else 0.02 * t_ms + 1.0
        m_wd = 0.394 + 0.109 * m if m < 7.2 else 1.1
        if t < t_tip + t_he + t_agb:
            f = (t - t_tip - t_he) / t_agb
            l = (l_he * 1.5) * (min(59250 * (m_wd - 0.495) + 1500, 5.5e4) / (l_he * 1.5))**f
            m_now = m - (m - m_wd) * max(0, (f - 0.9) / 0.1) * 0.5
            return _state('agb', m_now, l, r_agb(m_now, l), f)
        cool = max(t - t_tip - t_he - t_agb, 0.02)
        # Mestel cooling; the additive age keeps the hottest stars near 1e5 K.
        l = 300 * m_wd * 1.0 / (12.0 * (cool + 0.1))**1.4 * 12**0.0
        r = r_wd(m_wd)
        s = _state('white_dwarf', m_wd, l, r, 0.5)
        if s.teff > 1.2e5:
            s = _state('white_dwarf', m_wd, (1.2e5 / TSUN)**4 * r**2, r, 0.0)
        return s
    # Massive stars. Helium burning lasts about a tenth of the main sequence.
    t_he = 0.11 * t_ms
    if t > t_ms + t_he:
        return State('neutron_star' if m < 20 else 'black_hole', 1.4 if m < 20 else 0.3 * m, 0, 0, 0, 0, 0)
    f = (t - t_ms) / t_he
    l = l_tms * (1.25 + 0.35 * f)
    if m > 28 and feh > -1:
        if f < 0.12:
            m_now = m * (0.75 - 0.6 * f)
            return _state('lbv', m_now, l, np.sqrt(l) * (TSUN / 14000)**2, f / 0.12)
        m_he = max(0.35 * m * (1 - 0.35 * f), 8.0)
        l = 10**(3.03 + 2.695 * np.log10(m_he) - 0.461 * np.log10(m_he)**2)
        r = 0.61 * (m_he / 5)**0.6
        return _state('wolf_rayet', m_he, l, r, (f - 0.12) / 0.88)
    if f < 0.06:
        r = np.sqrt(l) * (TSUN / (22000 - 14000 * f / 0.06))**2
        return _state('blue_supergiant', m, l, r, f / 0.06)
    teff = 3650 + 150 * poor
    return _state('red_supergiant', m * (1 - 0.3 * f), l, np.sqrt(l) * (TSUN / teff)**2, (f - 0.06) / 0.94)


def ms_lifetime_myr(m):
    return t_bgb(m)
