"""Planet records: gas, pressure, temperature, particles, ground. Every number here is an input, not a fit
to a picture; sources and labels are in docs/objects/planet-atmospheres.md."""
from dataclasses import dataclass, field, replace
from functools import lru_cache
import numpy as np
from optics import *

@dataclass
class Particles:
    """One population. tau is the vertical optical depth at 0.55 um."""
    name: str
    tau: float
    shape: callable                       # shape(z_m, p_Pa) -> relative extinction, any scale
    mie: tuple = None                     # (r_eff um, v_eff, n, k or [[lam, k], ...])
    table: list = None                    # [[lam, ext/ext(.55), albedo, g], ...] when not Mie

@dataclass
class World:
    name: str
    radius: float; g: float; p0: float
    mix: dict
    T: list                               # [[p Pa, K], ...], decreasing p, log-interpolated
    top: float                            # m
    particles: list = field(default_factory=list)
    ozone_du: float = 0.; ozone_z: float = 22e3; ozone_h: float = 5e3
    methane_top: float = None             # mixing ratio above the cold trap
    alkali: float = 0.
    ground: list = field(default_factory=lambda: [[.55, .1]])
    star: tuple = (5772., 1., 1.)         # K, R_sun, au

    def irradiance(self, lam): return star_irradiance(lam, *self.star)
    def ground_albedo(self, lam):
        g = np.array(self.ground, float); return np.interp(lam, g[:, 0], g[:, 1])
    def temperature(self, p):
        t = np.array(self.T, float)[::-1]; return np.interp(np.log(p), np.log(t[:, 0]), t[:, 1])
    def profile(self, n=4000):
        """Altitude, pressure, temperature, number density: hydrostatic, gravity falling with height."""
        z = np.linspace(0, self.top, n); M = molar_mass(self.mix); lp = np.empty(n); lp[0] = np.log(self.p0); dz = z[1]
        for i in range(n - 1):            # midpoint rule
            f = lambda y, h: -M * self.g * (self.radius / (self.radius + h))**2 / (RGAS * self.temperature(np.exp(y)))
            k = f(lp[i], z[i]); lp[i + 1] = lp[i] + dz * f(lp[i] + .5 * dz * k, z[i] + .5 * dz)
        p = np.exp(lp); T = self.temperature(p)
        return z, p, T, p / (KB * T)

@dataclass
class Layers:
    """Constant-property shells at one wavelength. comp 0 is the gas."""
    r: np.ndarray                         # K+1 edges, m
    sca: np.ndarray                       # [C, K] scattering per m
    ext: np.ndarray                       # [K]
    phase: np.ndarray                     # [C, THETA] 4 pi p
    g: np.ndarray                         # [C]
    ground: float
    E: float                              # stellar irradiance W m^-2 um^-1

@lru_cache(maxsize=4096)
def _mie_cached(lam, r, v, n, k): return mie(lam, r, v, n, k)

def optics_of(q, lam):
    """ext/ext(.55), albedo, g, phase."""
    if q.mie:
        r, v, n, k = q.mie
        kk = lambda l: float(np.interp(l, *np.array(k).T)) if np.ndim(k) else k
        a = _mie_cached(round(float(lam), 5), r, v, n, kk(lam)); b = _mie_cached(.55, r, v, n, kk(.55))
        return a[0] / b[0], a[1], mean_mu(a[3]), a[3]
    t = np.array(q.table, float); e, w, g = (np.interp(lam, t[:, 0], t[:, i]) for i in (1, 2, 3))
    P = hg(MU, g); return e, w, g, P / (-np.trapezoid(P, MU) / 2)

def layers(w, lam, K=160):
    """Shell edges follow both height and optical depth, so thick decks are resolved."""
    z, p, T, n = _profile(id(w), w); dz = z[1] - z[0]
    sca = [n * rayleigh_sigma(w.mix, lam)]; ab = np.zeros_like(n); ph = [rayleigh_phase(MU, king(w.mix))]; g = [0.]
    if w.ozone_du:
        s = np.exp(-.5 * ((z - w.ozone_z) / w.ozone_h)**2) + .08 * np.exp(-z / 8e3); ab += w.ozone_du * 2.687e20 * s / np.trapezoid(s, z) * ozone_sigma(lam)
    if 'CH4' in w.mix:
        f = np.full_like(n, w.mix['CH4'])
        if w.methane_top is not None: f = np.where(p < 1.3e5 if w.p0 > 2e5 else z > 3e4, w.methane_top, f)
        ab += n * f * methane_sigma(lam)
    if w.alkali: ab += n * w.alkali * sodium_sigma(lam)
    for q in w.particles:
        s = np.maximum(q.shape(z, p), 0); e, om, gg, P = optics_of(q, lam)
        k = q.tau * e * s / np.trapezoid(s, z); sca.append(k * om); ab += k * (1 - om); ph.append(P); g.append(gg)
    sca = np.array(sca); ext = sca.sum(0) + ab
    tau = np.concatenate([[0], np.cumsum((.5 * (ext[1:] + ext[:-1]) * dz)[::-1])])[::-1]
    # a blend of height, log depth from the top and depth
    c = .35 * z / z[-1] + .45 * (np.log(tau[0] + 1e-3) - np.log(tau + 1e-3)) / np.log((tau[0] + 1e-3) / 1e-3) + .2 * (1 - tau / tau[0])
    e = np.interp(np.linspace(0, c[-1], K + 1), c, z); e[0], e[-1] = 0, z[-1]
    ci = lambda f: np.interp(e, z, np.concatenate([[0], np.cumsum(.5 * (f[1:] + f[:-1]) * dz)]))
    d = np.diff(e)
    return Layers(w.radius + e, np.array([np.diff(ci(s)) / d for s in sca]), np.diff(ci(ext)) / d, np.array(ph), np.array(g),
                  float(w.ground_albedo(lam)), float(w.irradiance(lam)))
_P = {}
def _profile(key, w):
    k = (w.name, w.p0, w.g, w.top, str(w.T), str(w.mix)); 
    if k not in _P: _P[k] = w.profile()
    return _P[k]

# ---------------------------------------------------------------- profiles
def slab(a, b, soft=800.): return lambda z, p: 1 / (1 + np.exp(-(z - a) / soft)) / (1 + np.exp((z - b) / soft))
def falloff(H): return lambda z, p: np.exp(-z / H)
def pslab(pa, pb, s=.12):
    """Between two pressures (bar), soft in ln p."""
    return lambda z, p: 1 / (1 + np.exp((np.log(p / 1e5) - np.log(pa)) / s)) / (1 + np.exp(-(np.log(p / 1e5) - np.log(pb)) / s))
def with_gas(a, b): return lambda z, p: p * pslab(a, b)(z, p)

# ----------------------------------------------------------------- records
EARTH_T = [[1.013e5, 288], [2.26e4, 217], [5e3, 217], [100., 265], [1., 200], [1e-2, 190]]
SEA = [[.4, .07], [.5, .06], [.6, .045], [.7, .04]]
def earth(aod=.08, cloud=0., ground=SEA, **kw):
    P = [Particles('aerosol', aod, lambda z, p: np.exp(-z / 1300.) + .02 * np.exp(-z / 7e3), (.35, .5, 1.42, .003))]
    if cloud: P.append(Particles('water cloud', cloud, slab(1500, 3000, 100), (10., .1, 1.333, 0.)))
    return World('Earth', 6.371e6, 9.81, 1.013e5, AIR, EARTH_T, 1e5, P, ozone_du=300, ground=ground, **kw)
DUST_K = [[.38, .0145], [.44, .0095], [.50, .0060], [.55, .0040], [.60, .0024], [.67, .0014], [.75, .0011], [1., .0010]]
def mars(tau=.5):
    return World('Mars', 3.3895e6, 3.71, 610., {'CO2': .953, 'N2': .027, 'Ar': .02}, [[610, 215], [100, 185], [1, 150], [1e-3, 140]], 8e4,
                 [Particles('dust', tau, lambda z, p: np.exp(.05 * (1 - np.exp(z / 11e3)) - z / 11e3), (1.5, .3, 1.5, DUST_K))],
                 ground=[[.38, .035], [.45, .05], [.5, .075], [.55, .115], [.6, .185], [.65, .235], [.7, .265]], star=(5772., 1., 1.524))
VENUS_ABS = [[.32, 1., .55, .73], [.37, 1., .60, .73], [.40, .9, .72, .73], [.45, .75, .90, .73], [.50, .65, .96, .73], [.55, .55, .985, .73], [.65, .5, .997, .73], [1., .5, .999, .73]]
def venus():
    return World('Venus', 6.0518e6, 8.87, 9.2e6, {'CO2': .965, 'N2': .035}, [[9.2e6, 735], [1e6, 545], [1e5, 345], [2e4, 262], [3e3, 235], [100, 190], [1, 170]], 1.1e5,
                 [Particles('main cloud', 23., slab(48.5e3, 60e3, 500), (1.4, .1, 1.44, 0.)),
                  Particles('upper cloud', 6., lambda z, p: slab(60e3, 200e3, 500)(z, p) * np.exp(-np.maximum(z - 62e3, 0) / 4e3), (1.05, .07, 1.44, 0.)),
                  Particles('blue absorber', .9, lambda z, p: slab(60e3, 200e3, 500)(z, p) * np.exp(-np.maximum(z - 62e3, 0) / 4e3), table=VENUS_ABS)],
                 ground=[[.4, .03], [.55, .06], [.7, .12]], star=(5772., 1., .7233))
def titan():
    haze = [[.38, 1.65, .68, .66], [.44, 1.38, .80, .66], [.50, 1.16, .885, .65], [.55, 1., .925, .65], [.60, .87, .95, .64], [.70, .67, .965, .63], [.80, .53, .975, .61], [.94, .40, .985, .58], [1.6, .2, .98, .45], [2., .14, .97, .4]]
    return World('Titan', 2.575e6, 1.352, 1.467e5, {'N2': .95, 'CH4': .05}, [[1.467e5, 93.5], [2e4, 71], [5e3, 80], [1e3, 150], [10, 175], [.01, 160]], 6e5,
                 [Particles('haze', 7.5, lambda z, p: np.where(z < 8e4, 1., np.exp(-(z - 8e4) / 6.5e4)), table=haze)], methane_top=.015,
                 ground=[[.4, .04], [.5, .08], [.6, .14], [.7, .18], [.94, .2]], star=(5772., 1., 9.55))
CHROMO = lambda red: [[.35, 1., 1 - .24 * red, .70], [.40, 1., 1 - .18 * red, .70], [.45, 1., 1 - .125 * red, .70], [.50, 1., 1 - .072 * red, .70],
                      [.55, 1., 1 - .040 * red, .70], [.60, 1., 1 - .017 * red, .70], [.65, 1., 1 - .007 * red, .70], [.70, 1., 1 - .005 * red, .70], [1., .8, 1 - .004 * red, .65], [2., .5, 1 - .004 * red, .5]]
H2HE = {'H2': .862, 'He': .136}
def jupiter(kind='mean'):
    """zone: thick bright ammonia cloud; belt: thin cloud, deep brown haze; spot: thick and high, reddest haze."""
    tau, red, ph, deep = {'mean': (10., .55, .5, 12.), 'zone': (16., .30, .42, 12.), 'belt': (3., 1.75, .6, 12.), 'spot': (18., 3.1, .3, 12.), 'polar': (6., .9, .5, 12.)}[kind]
    return World('Jupiter', 6.9911e7, 24.79, 5e5, {**H2HE, 'CH4': .0020}, [[5e5, 275], [1e5, 166], [1e4, 112], [1e3, 155], [10, 170], [.1, 400]], 3.2e5,
                 [Particles('ammonia cloud', tau, with_gas(.72, ph), (.9, .2, 1.43, 0.)), Particles('coloured haze', 2.2, with_gas(.72, .12), table=CHROMO(red)),
                  Particles('deep cloud', deep, with_gas(4., 1.6), table=[[.35, 1, .93, .75], [.45, 1, .975, .75], [.55, 1, .99, .75], [.7, 1, .996, .75], [2., .8, .996, .7]])], ground=[[.5, 0.]], star=(5772., 1., 5.203))
def saturn():
    return World('Saturn', 5.8232e7, 10.44, 5e5, {'H2': .88, 'He': .115, 'CH4': .0047}, [[5e5, 230], [1e5, 134], [1e4, 84], [1e3, 125], [10, 145], [.1, 300]], 7.5e5,
                 [Particles('ammonia haze', 14., with_gas(1.5, .15), (.8, .2, 1.43, 0.)), Particles('coloured haze', 3., with_gas(.9, .06), table=CHROMO(.75))], ground=[[.5, 0.]], star=(5772., 1., 9.58))
ICE_HAZE = [[.38, 1.25, .86, .62], [.45, 1.12, .955, .62], [.55, 1., .985, .62], [.70, .8, .985, .6], [1., .5, .96, .5], [2., .2, .8, .3]]
def uranus():
    return World('Uranus', 2.5362e7, 8.87, 1e6, {'H2': .83, 'He': .15, 'CH4': .023}, [[1e6, 150], [1e5, 76], [1e4, 53], [1e3, 80], [10, 130], [.1, 500]], 5e5,
                 [Particles('haze', .45, with_gas(1.3, .02), table=ICE_HAZE), Particles('cloud', 3.0, with_gas(2.8, 1.3), table=ICE_HAZE)], methane_top=1e-4, ground=[[.38, .25], [.5, .3], [.7, .3]], star=(5772., 1., 19.2))
def neptune():
    return World('Neptune', 2.4622e7, 11.15, 1e6, {'H2': .80, 'He': .15, 'CH4': .04}, [[1e6, 145], [1e5, 72], [1e4, 52], [1e3, 100], [10, 150], [.1, 500]], 4e5,
                 [Particles('haze', .22, with_gas(1.3, .02), table=ICE_HAZE), Particles('cloud', 2.0, with_gas(3.3, 1.5), table=ICE_HAZE)], methane_top=1e-3, ground=[[.38, .25], [.5, .3], [.7, .3]], star=(5772., 1., 30.1))
def hot_jupiter(clouds=True):
    P = [Particles('silicate haze', .5, with_gas(.1, 1e-5), (.06, .3, 1.65, 1e-4)), Particles('silicate cloud', 4., with_gas(.2, .01), (.6, .3, 1.65, 1e-4))] if clouds else []
    return World('Hot Jupiter', 7.9e7, 21.4, 1e6, H2HE, [[1e6, 1900], [1e5, 1500], [1e4, 1250], [1e2, 1000], [1., 950], [.01, 1500]], 3.6e6, P, alkali=2e-6, ground=[[.5, 0.]], star=(5050., .78, .0313))
ALL = dict(earth=earth, mars=mars, venus=venus, titan=titan, jupiter=jupiter, saturn=saturn, uranus=uranus, neptune=neptune, hot_jupiter=hot_jupiter)
