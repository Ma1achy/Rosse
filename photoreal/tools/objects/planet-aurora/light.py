"""From falling electrons to light. Heights km, energies keV, energy flux mW/m^2, brightness in rayleighs.
Ionisation: Fang et al. 2010 fit (table typed from memory; energy closes, see tests). Chemistry: the main sources and losses only (APPROXIMATE)."""
import os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
KB, AMU = 1.380649e-23, 1.66054e-27
FANG = np.array([[1.24616, 1.45903, -2.42269e-1, 5.95459e-2], [2.23976, -4.22918e-7, 1.36458e-2, 2.53332e-3], [1.41754, 1.44597e-1, 1.70433e-2, 6.39717e-4], [2.48775e-1, -1.50890e-1, 6.30894e-9, 1.23707e-3],
                 [-4.65119e-1, -1.05081e-1, -8.95701e-2, 1.22450e-2], [3.86019e-1, 1.75430e-3, -7.42960e-4, 4.60881e-4], [-6.45454e-1, 8.49555e-4, -4.28581e-2, -2.99302e-3], [9.48930e-1, 1.97385e-1, -2.50660e-3, -2.06938e-3]])
Z = np.concatenate([np.arange(70., 160., .5), np.arange(160., 420., 2.), np.arange(420., 801., 10.)])

def earth_air(z=Z, Tinf=1000.):
    """Number densities (m^-3) of N2, O2, O and temperature. Below 110 km the 1976 standard column (PRIOR points); above, each gas alone in a Bates profile."""
    zt = np.array([70, 80, 86, 91, 100, 110.]); Tt = np.array([219.6, 198.6, 186.9, 186.9, 195.1, 240.]); nt = np.array([1.722e21, 3.838e20, 1.447e20, 5.98e19, 1.189e19, 2.144e18])
    ot = np.array([1e15, 3e16, 8.6e16, 2.4e17, 4.3e17, 2.3e17]); T120, s = 360., .0213
    T = np.where(z < 110, np.interp(z, zt, Tt), np.where(z < 120, 240 + 12 * (z - 110), Tinf - (Tinf - T120) * np.exp(-s * (np.maximum(z, 120) - 120) * (6356 + 120) / (6356 + z))))
    n = np.exp(np.interp(z, zt, np.log(nt))); o = np.exp(np.interp(z, zt, np.log(ot))); out = {}
    zz = np.arange(110., 802., 1.); TT = np.where(zz < 120, 240 + 12 * (zz - 110), Tinf - (Tinf - T120) * np.exp(-s * (np.maximum(zz, 120) - 120) * (6476.) / (6356 + zz)))
    for k, m, n0 in (('N2', 28, 1.641e18), ('O2', 32, 2.621e17), ('O', 16, 2.303e17)):
        gH = m * AMU * 9.5 * (6476. / (6356 + zz))**2 / (KB * TT) * 1e3; lnn = np.log(n0) - np.concatenate([[0], np.cumsum(.5 * (gH[1:] + gH[:-1]))]) - np.log(TT / 240.)
        low = {'N2': .7808 * n, 'O2': .2095 * n * np.where(z > 90, 1 - .042 * (z - 90), 1), 'O': o}[k]; out[k] = np.where(z < 110, low, np.exp(np.interp(z, zz, lnn)))
    return out, T
MASS = {'N2': 28, 'O2': 32, 'O': 16, 'CO2': 44, 'H2': 2, 'He': 4, 'CO': 28, 'CH4': 16}

def layer_air(z, mix, n0, z0, T, g):
    """Any other upper air: mixed gases of given density at z0 with one temperature, each with its own scale height above z0."""
    return {k: f * n0 * np.exp(-(z - z0) * 1e3 * (MASS[k] if True else 0) * AMU * g / (KB * T)) for k, f in mix.items()}, np.full_like(z, T)

def ionise(E, air, T, z=Z, g=9.8, raw=False):
    """Ion pairs /m^3/s for 1 mW/m^2 of electrons of one energy E (keV), at each height."""
    rho = sum(air[k] * MASS[k] for k in air) * AMU * 1e-3                              # g/cm^3
    m = rho * 1e3 / sum(air[k] for k in air); Hs = KB * T / (m * g * (6371. / (6371. + z))**2) * 100     # the fit's own scale height, kT/mg, in cm
    y = 2 / E * (rho * Hs / 6e-6)**.7; lE = np.log(E); C = np.exp(FANG @ lE**np.arange(4))
    f = C[0] * y**C[1] * np.exp(-C[2] * y**C[3]) + C[4] * y**C[5] * np.exp(-C[6] * y**C[7])
    q = f * 6.2415e8 / .035 / Hs * 1e6                                                 # 1 mW/m^2 = 1 erg/cm^2/s = 6.24e8 keV/cm^2/s
    return q if raw else q / (np.trapezoid(q, z * 1e5) * 1e-6 * .035 / 6.2415e8)       # energy closed exactly; raw fit is within 9 %

def spectrum(E0, kind='arc'):
    """Energies and energy-flux shares. 'arc': a beam at E0 with a soft tail; 'diffuse': Maxwellian; 'ray': broad, soft (Alfven waves)."""
    E = np.geomspace(.12, 60, 56)
    if kind == 'arc': w = np.exp(-.5 * (np.log(E / E0) / .30)**2) + .10 * np.exp(-.5 * (np.log(E / (.18 * E0)) / .9)**2)
    elif kind == 'diffuse': w = E**3 * np.exp(-E / (E0 / 2)) / E0**3 * 8
    else: w = np.exp(-.5 * (np.log(E / E0) / 1.05)**2)
    return E, w / w.sum()

# line: wavelength um, name
LINES = [(.5577, 'O green'), (.6300, 'O red'), (.4278, 'N2+ violet'), (.3914, 'N2+ near UV'), (.4709, 'N2+ blue'), (.6450, 'N2 red bands')]
def emit_earth(q, air, T, z=Z):
    """Volume emission (photons /m^3/s) of six lines from ion pairs q. Constants PRIOR (Rees 1989; Vallance Jones 1974)."""
    N2, O2, O = (air[k] * 1e-6 for k in ('N2', 'O2', 'O')); w = .92 * N2 + 1.0 * O2 + .56 * O; pN2, pO2, pO = .92 * N2 / w, O2 / w, .56 * O / w
    v391 = q * pN2 * .044; v427 = v391 / 3.1; v470 = v391 / 16.                             # set to 230 R of 427.8 per mW/m^2
    A = q * pN2 * 1.1; Os = A * .10 * 2.8e-11 * O / (2.8e-11 * O + 4e-12 * O2 + .5) + q * .017 * (pO2 + pN2 * .25) + q * pO * .02                  # O(1S): energy passed from N2(A), recombination, direct hits
    green = Os * 1.18 / (1.35 + 4e-12 * np.exp(-865 / T) * O2 + 2e-14 * O + 2.0e-13 * np.exp(-600 / T) * N2 * 1e-3)
    Od = q * (.55 * pO + .75 * pO2 + .30 * pN2 * O / (O + .3 * N2 + 1e-9)) * 1.3
    loss = .0093 + 2.0e-11 * np.exp(107.8 / T) * N2 + 2.9e-11 * np.exp(67.5 / T) * O2 + 8e-12 * O; red = .5 * Od * .0071 / loss
    B = q * pN2 * .050 / (1 + 2e-15 * N2)                                                    # N2 first positive, only the 0.58-0.68 um part, drawn at one mean wavelength, slow loss low down
    return np.stack([green, red, v427, v391, v470, B]), 1 / loss
def rayleighs(v, z=Z): return np.trapezoid(v, z * 1e3, axis=-1) / 1e10

def profile_table(energies, kind='arc', Tinf=1000.):
    """[energy, line, height]: volume emission per 1 mW/m^2; also red lifetime against height."""
    air, T = earth_air(Tinf=Tinf); out = []
    base = np.stack([ionise(E, air, T) for E in spectrum(1., kind)[0]])
    for E0 in energies: out.append(emit_earth(spectrum(E0, kind)[1] @ base, air, T)[0])
    return np.array(out), emit_earth(base[0], air, T)[1]

# ---- receivers. Seven channels go together everywhere: X, Y, Z (cd/m^2), rods (scotopic cd/m^2), camera R, G, B (1 = a 4000 K white of 1 cd/m^2)
NC = 7
def sensor(lam_um):
    """Colour-filter sensor with an infrared cut at 0.68 um, per photon (typical curves, PRIOR)."""
    x = np.asarray(lam_um, float) * 1e3; g = lambda m, a, b: np.exp(-.5 * ((x - m) / np.where(x < m, a, b))**2); cut = 1 / (1 + np.exp((x - 682) / 7)) / (1 + np.exp((402 - x) / 5))
    return np.stack([.85 * g(600, 21, 42) + .05 * g(450, 25, 25), g(530, 34, 34) + .03 * g(620, 30, 30), .92 * g(458, 28, 30)], -1) * cut[..., None]
MIX = np.array([[1.40, -.32, -.08], [-.15, 1.35, -.20], [.02, -.27, 1.25]])                # the usual sharpening from sensor to picture colours (PRIOR)
def _per_white(T=4000.):
    from optics import planck, cie, H, C
    l = np.linspace(.38, .74, 361); P = planck(l, T); Y = 683 * np.sum(P * np.asarray(cie(l))[:, 1]) * .001; return (P / Y * l * 1e-6 / (H * C))[:, None] * sensor(l) * .001, l
def receivers(L, lam, dl):
    """Any spectrum (W/m^2/sr/um on a grid) to the seven channels."""
    from optics import cie, H, C
    L = np.asarray(L); w = _per_white()[0].sum(0); raw = (L * lam * 1e-6 / (H * C)) @ sensor(lam) * dl / w; return np.concatenate([683 * L @ np.asarray(cie(lam)) * dl, (1700 * .993 * (L * np.exp(-321.9 * (lam - .503)**2)).sum(-1) * dl)[..., None], raw @ MIX.T], -1)
def line_colours(lams):
    """Seven channels per kilorayleigh of each line."""
    from optics import cie, H, C
    w = _per_white()[0].sum(0); out = []
    for lam in lams:
        ph = 1e13 / (4 * np.pi); L = ph * H * C / (lam * 1e-6); rgb = MIX @ (sensor(np.array([lam]))[0] * ph / w); out.append([*(683. * np.asarray(cie(lam)) * L), .993 * np.exp(-321.9 * (lam - .503)**2) * 1700. * L, *rgb])
    return np.array(out)
def star_colours(T):
    """Seven channels for black bodies of temperature T, each scaled to Y = 1."""
    from optics import planck
    l = np.linspace(.38, .74, 73); c = np.array([receivers(planck(l, t), l, .005) for t in np.atleast_1d(T)]); return c / c[:, 1:2]
