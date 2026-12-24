"""Which clouds form where: cloud bases of any giant from its record (mass and radius or gravity, spin, inner heat, star light, make-up).
Temperature: grey air in radiative balance above, adiabat below. Bases: where the vapour first saturates going up.
Vapour curves PRIOR: Clausius-Clapeyron from triple points and heats of sublimation; ammonium hydrosulphide after Lewis 1969;
rock, metal and salt curves in the form 10^4/T = a - b log P - c [M/H] after Visscher, Lodders, Fegley and Morley."""
import numpy as np
from dataclasses import dataclass
SIGMA, RGAS = 5.670374e-8, 8.314462
SOLAR = dict(H2O=1.0e-3, CH4=5.4e-4, NH3=1.35e-4, H2S=2.75e-5)                  # share of all molecules at solar make-up (PRIOR)
ICE = dict(H2O=(17.38, 6140.), NH3=(16.40, 3753.), H2S=(14.26, 2950.), CH4=(10.73, 1168.))   # ln p(bar) = a - b / T
ROCK = dict(KCl=(12.479, .879, .879), ZnS=(12.527, .63, 1.26), Na2S=(10.045, .72, 1.08), MnS=(7.447, .42, .84), Cr=(6.576, .486, .486), MgSiO3=(6.26, .35, .70), Mg2SiO4=(5.89, .37, .73), Fe=(5.44, .48, .48))
LOOKS = dict(CH4='white streaks', H2S='grey-white haze deck', NH3='white', NH4SH='tawny', H2O='white, towering', KCl='pale haze', ZnS='grey', Na2S='brown, absorbing', MnS='grey-green', Cr='grey', MgSiO3='white to buff', Mg2SiO4='white to buff', Fe='dark grey')

@dataclass
class Record:
    name: str; gravity: float; spin: float; radius: float; star_flux: float; inner_flux: float      # m/s2, rad/s, m, W/m2 at the planet, W/m2 from inside
    metals: float = 1.; albedo: float = .35; mu: float = 2.3; ratios: dict = None; T1: float = None   # times solar; g/mol; per-gas multiples; measured 1-bar temperature
    @property
    def Teff(s): return ((s.star_flux * (1 - s.albedo) / 4 + s.inner_flux) / SIGMA)**.25
def profile(r, n=700, day=1., nabla=.30):
    """Pressure (bar) and temperature. day: 1 for the mean, 4 under the star, 0 on a night side with no transport."""
    p = np.logspace(-5, 3, n); kap = .7 * (r.metals / 3.)**.5; Tint4 = r.inner_flux / SIGMA; Tirr4 = r.star_flux * (1 - r.albedo) / 4 * day / SIGMA; Teq = max(Tirr4 + Tint4, 1.)**.25; P0 = .35 if Teq < 400 else .12
    tau = (p / P0)**(1.6 if Teq < 400 else 1.); g = 1.8 if Teq < 400 else .5; T = (.75 * Tint4 * (2 / 3 + tau) + .75 * Tirr4 * (2 / 3 + 1 / (g * 3**.5) * (1 + (g * g - 1) * np.exp(-np.minimum(g * tau * 3**.5, 300)))))**.25
    grad = np.gradient(np.log(T), np.log(p)); k = np.argmax((grad > nabla) & (p > .05)) if ((grad > nabla) & (p > .05)).any() else n - 1
    T[k:] = T[k] * (p[k:] / p[k])**nabla
    if r.T1: s = r.T1 / np.interp(1., p, T); T = T * (1 + (s - 1) / (1 + np.exp(-(np.log(p) + 1.5) / .4)))
    return p, T
def bases(r, **kw):
    """[(species, bar, K, looks)], highest first. Scale-height thickness above each base."""
    p, T = profile(r, **kw); out = []; x = {k: min(v * r.metals * (r.ratios or {}).get(k, 1.), .3) for k, v in SOLAR.items()}
    def add(name, wet):
        k = np.where(wet[1:] & ~wet[:-1])[0]; b = np.where(wet[:-1] & ~wet[1:])[0]
        if len(b): out.append((name, float(p[b[-1]]), float(T[b[-1]]), LOOKS[name]))
    sh = np.log(np.maximum(x['NH3'] * x['H2S'], 1e-30) * p * p) > 34.15 - 10834 / T; add('NH4SH', sh); left = dict(x); m = min(x['NH3'], x['H2S'])
    if sh.any(): left['NH3'] -= m; left['H2S'] -= m
    for k, (a, b) in ICE.items():
        if left[k] > 1e-9: add(k, np.log(left[k] * p) > a - b / T)
    mh = np.log10(r.metals)
    for k, (a, b, c) in ROCK.items(): add(k, 1e4 / T > a - b * np.log10(p) - c * mh)
    return sorted(out, key=lambda q: q[1])
S0 = 1361.
KNOWN = dict(jupiter=Record('Jupiter', 24.8, 1.7585e-4, 7.0e7, S0 / 27.05, 7.49, 3., .503, T1=166.), saturn=Record('Saturn', 10.4, 1.6378e-4, 5.82e7, S0 / 91.8, 2.0, 5., .41, T1=134.),
    uranus=Record('Uranus', 8.87, 1.0124e-4, 2.536e7, S0 / 368.6, .04, 40., .30, 2.6, dict(NH3=.02, H2S=1.), 76.), neptune=Record('Neptune', 11.15, 1.083e-4, 2.4622e7, S0 / 906, .43, 50., .29, 2.6, dict(NH3=.02, H2S=1.), 72.),
    hot=Record('Hot Jupiter', 21., 3.3e-5, 7.9e7, 1.1e6, 2e4, 3., .1), puffy=Record('Puffy planet', 3., 1.6e-5, 1.2e8, 8e5, 6e3, 1., .1), subneptune=Record('Sub-Neptune', 12., 4e-6, 1.6e7, 4.5e3, .3, 100., .3, 4.5),
    dwarf=Record('Brown dwarf', 1000., 6e-4, 7e7, 0., SIGMA * 1350**4, 1., 0.), helium=Record('Helium planet', 9., 3e-5, 2.6e7, 2.0e4, 1., 10., .3, 4.2, dict(CH4=.0, H2O=.0, NH3=.0)))
if __name__ == '__main__':
    for r in KNOWN.values(): print(f'{r.name}: Teff {r.Teff:.0f} K;', '; '.join(f'{n} {p:.2g} bar {T:.0f} K' for n, p, T, _ in bases(r)))
