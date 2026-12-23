"""The cold and the exotic ends: ice lines, grains, and heavy r-process debris. Small rules only; band shapes and
tables of molecules and grains belong to the job cloud/molecules.
EXACT within the model: freeze-out balance. APPROXIMATE: opacity laws of Bell & Lin (1994) and grey r-process values."""
import numpy as np

# Binding energy to ice, K; share of gas by number per H2 (PRIOR; CO and N2 values SECONDHAND, see document).
ICES = {'H2O': (5770., 1e-4), 'NH3': (3800., 1e-5), 'CO2': (2700., 3e-5), 'CO on water ice': (1300., 1e-4), 'CO pure': (870., 1e-4), 'N2': (770., 3e-5)}
SOLIDS = {'silicate and iron': 1500., 'corundum and other last grains': 1800., 'organics': 425.}  # temperatures at which they go, K, disc pressures (PRIOR)


def freeze_temperature(name, n_gas=1e12, grain_area_per_h2=1e-21, nu0=1e12, mass=28.):
    """Temperature where evaporation from grains equals sticking: nu0 exp(-E/T) N_layer = n v / 4."""
    e, ab = ICES[name]; mass = dict(H2O=18, NH3=17, CO2=44, N2=28).get(name, 28); t = 50.
    for _ in range(60): v = np.sqrt(8 * 1.38e-16 * t / (np.pi * mass * 1.67e-24)); t = .5 * t + .5 * e / np.log(nu0 * 1e15 / (ab * n_gas * v / 4))
    return t


def ice_radius(name, t1=280., slope=-.5, n1=1e14, nslope=-2.75):
    """Radius in au where the midplane T = t1 r^slope reaches the freezing point."""
    r = np.geomspace(.05, 2000, 4000); return r[np.argmin([abs(t1 * x**slope - freeze_temperature(name, n1 * x**nslope)) for x in r[::20]]) * 20]


def dust_opacity(t, metals=1.):
    """Rosseland opacity of gas plus grains, cm2/g of gas (Bell & Lin 1994, first four regimes, PRIOR), x metals."""
    t = np.asarray(t, float); ice, gone, metal, burnt = 2e-4 * t**2, 2e16 * t**-7., .1 * t**.5, 2e81 * 1e-9 * t**-24.
    return metals * np.minimum(np.maximum(np.minimum(ice, gone), metal * (t > 160)), np.maximum(burnt, 1e-4))


def r_process_opacity(ye):
    """Grey opacity cm2/g at 5000-10000 K by electron fraction (Tanaka et al. 2020: 20-30, 3-5, 1)."""
    return np.exp(np.interp(ye, [.20, .30, .40], np.log([25., 4., 1.])))


if __name__ == '__main__':
    for n in ICES: print(f'{n:18s} freezes at {freeze_temperature(n):5.0f} K; at {ice_radius(n):6.1f} au in a passive disc round a Sun')
