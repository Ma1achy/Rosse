"""From a planet's record to everything the descent needs: pressure, temperature and height; gas that scatters, absorbs, bends and glows;
haze; and each cloud deck with its substance, depth, particles and vigour. No planet is named here.

Lengths km, optical coefficients 1/km. EXACT: hydrostatics on the given curve, Rayleigh formula, Planck, Clausius-Clapeyron given its constants.
APPROXIMATE: temperature curve (decks.py), band-averaged absorption, particle sizes. OURS: share of vapour held as cloud, haze amounts."""
import os, sys
import numpy as np
from dataclasses import dataclass, field, replace
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_H] + [os.path.join(_H, '..', k) for k in ('planet-atmospheres', 'planet-giants')]; sys.path.append(os.path.join(_H, '..', 'ringed-giants'))
import decks
from optics import planck, star_irradiance, rayleigh_sigma, refractivity, methane_sigma, sodium_sigma, mie, LOSCHMIDT, KB, RGAS
LAM = np.array([.40, .44, .48, .52, .56, .60, .64, .69]); NB = 8

# substance: molar mass, density kg/m3, latent heat MJ/kg, particle radius um, refraction, imaginary part at .40 .52 .69 um.
# Radii: ammonia and haze from retrievals, water and mushy hail from storm models (document, section 1); absorption fitted to deck colours (OURS), rock and metal PRIOR.
STUFF = dict(NH3=(17., 820., 1.75, 5., 1.43, (0, 0, 0)), NH4SH=(51., 1170., 1.8, 3., 1.65, (8e-4, 3.4e-4, 2.5e-5)), H2O=(18., 1000., 2.6, 14., 1.33, (2e-6, 1e-6, 1e-6)), CH4=(16., 450., .53, 8., 1.30, (0, 0, 0)), H2S=(34., 1000., .7, 4., 1.5, (1.2e-4, 6e-5, 5e-5)),
    KCl=(74.6, 1990., 2.9, 2., 1.49, (0, 0, 0)), ZnS=(97.5, 4090., 3., 1., 2.37, (3e-4, 1e-5, 1e-5)), Na2S=(78., 1860., 3., 2., 1.8, (2e-2, 1e-2, 4e-3)), MnS=(87., 4000., 3., 2., 2.4, (6e-3, 2e-3, 1e-3)), Cr=(52., 7190., 7., 1., 3., (3., 3., 3.)),
    MgSiO3=(100.4, 3190., 5., 2., 1.58, (3e-4, 1e-4, 6e-5)), Mg2SiO4=(140.7, 3210., 5., 2., 1.6, (3e-4, 1e-4, 6e-5)), Fe=(55.8, 7870., 6.3, 2., 2.7, (2.6, 2.9, 3.2)))
ROCKX = dict(KCl=2.2e-7, ZnS=8e-8, Na2S=1.7e-6, MnS=4.5e-7, Cr=8.8e-7, MgSiO3=6e-5, Mg2SiO4=3e-5, Fe=5.4e-5)          # share of molecules at solar make-up (PRIOR)
HELD = .005                                  # share of an 8.7 kg/m2 vapour column hanging as cloud at one time; scant vapour rains out less, so held mass goes as column^0.4 (OURS: gives ammonia its measured depth, 10-20)

@dataclass
class World:
    rec: decks.Record; page: str                  # which stored weather
    haze: float = 1.; haze_red: float = .3        # depth of pale haze at .56 um; how brown it is
    haze_p: tuple = (.50, .015)                   # bar, bottom and top of the haze
    haze_r: float = .35; star: tuple = (5772., 1., 5.2); CH4: float = .0020; dye: float = 1.
    ring: object = None; alkali: float = 2e-6; notes: str = ''
W = lambda k, page, **kw: World(decks.KNOWN[k], page, **kw)
WORLDS = dict(jupiter=W('jupiter', 'jupiter', haze=.40, haze_red=.12), saturn=W('saturn', 'saturn', haze=2.2, haze_red=1.15, haze_p=(1.3, .04), star=(5772., 1., 9.58), CH4=.0047, haze_r=.5),
    neptune=W('neptune', 'neptune', haze=.22, haze_red=.12, haze_p=(1.4, .02), star=(5772., 1., 30.1), CH4=.04, haze_r=.4), uranus=W('uranus', 'uranus', haze=.45, haze_red=.12, haze_p=(1.4, .02), star=(5772., 1., 19.2), CH4=.023, haze_r=.4),
    hot=W('hot', 'hot', haze=.35, haze_red=.5, haze_p=(.02, 1e-4), haze_r=.06, star=(5700., 1.1, .035), CH4=0.), dwarf=W('dwarf', 'dwarf', haze=.05, haze_red=.5, haze_p=(.02, 1e-4), haze_r=.06, star=(3000., .1, 1e4), CH4=0.))

@dataclass
class Deck:
    name: str; p: float; T: float; z: float; h: float; tau: float; sig: float; om: np.ndarray; g: float; warm: float; rise: float; r: float
def bandmean(f, N, w=.02):
    """Coefficient that gives the band's mean transmission at column N (km amagat): strong narrow bands count less than their mean."""
    return np.array([-np.log(np.mean(np.exp(-f(np.linspace(l - w, l + w, 41)) * N))) / N for l in LAM])
# light taken by colliding hydrogen, cm-1 amagat-2: feet of the 0.82 and 0.63 um overtone bands. PRIOR, order of magnitude only
CIA = np.array([1e-12, 2e-12, 5e-12, 1e-11, 1.5e-11, 6e-11, 1.6e-10, 9e-11])

RAMAN = .02                                  # share of hydrogen's scattering that shifts light by a whole vibration, 4155 cm-1 (PRIOR)

class Model:
    def __init__(s, w, pmax=1000.):
        r = w.rec; s.w = w; s.rec = r; p, T = decks.profile(r, n=1400); s.R = r.radius / 1e3; mu = r.mu * 1e-3
        # hydrostatic: dz = R T / (mu g) dlnp, gravity falling with height
        lp = np.log(p); z = np.zeros_like(p); g = r.gravity
        for k in range(1, len(p)): z[k] = z[k - 1] - RGAS * .5 * (T[k] + T[k - 1]) / (mu * g) * (lp[k] - lp[k - 1]) / 1e3
        s.zref = 1. if max(q[1] for q in decks.bases(r)[:3]) > .3 else .1; z -= np.interp(np.log(s.zref), lp, z); s.p, s.T, s.z = p, T, z          # height zero at one bar, or at a tenth where all clouds lie above that
        s.bases = decks.bases(r); nab = np.gradient(np.log(T), lp); s.u = float(RGAS * np.interp(self_p(s.bases), p, T) / (mu * g) / 1e3 / 27.)          # unit of length: 1 on Jupiter, follows the scale height of the clouds
        cp = RGAS / mu / .30; s.cp = cp; n = p * 1e5 / (KB * T); am = n / LOSCHMIDT                # amagat
        sat = lambda k: np.exp(np.minimum(decks.ICE[k][0] - decks.ICE[k][1] / T, 50)) / p
        x = np.minimum(w.CH4, sat('CH4')) if w.CH4 else 0 * p; x = np.minimum.accumulate(x[::-1])[::-1]; s.xch4 = x                                   # methane: rained out above its own cloud
        mix = {'H2': .864, 'He': .136}; s.sca = np.outer(n, rayleigh_sigma(mix, LAM)) * 1e3 * (1 + 9 * x[:, None])
        s.abs = np.outer(am * x, bandmean(lambda l: methane_sigma(l) * LOSCHMIDT * 1e3, 4.)) + np.outer(am**2, CIA) * 1e5
        s.abs += RAMAN * s.sca                                      # light shifted a band or more to the red leaves its own band; what the next band gains is not followed
        hot = 1 / (1 + np.exp(-(T - 1050) / 40)); alk = n * hot * w.alkali * r.metals**.5; H = RGAS * T / (mu * r.gravity)                     # sodium and potassium: mean transmission over a scale height, line cores being black at once
        for k in range(0, len(p), 20): N = max(alk[k] * H[k], 1e-3); e = [-np.log(np.mean(np.exp(-np.minimum(sodium_sigma(np.linspace(l - .02, l + .02, 81), T[k], min(p[k], 30.)) * N, 500)))) / N for l in LAM]; s.abs[k:k + 20] += np.outer(alk[k:k + 20], e) * 1e3
        s.planck = np.stack([planck(l, np.maximum(T, 40.)) for l in LAM], 1); s.nu = refractivity(mix, .56) * am
        s.E = star_irradiance(LAM, *w.star)
        # haze: even in mixing ratio between its two pressures, thinning smoothly past both
        a, b = w.haze_p; prof = am * 1 / (1 + (p / a)**6) / (1 + (b / p)**1.5); col = -np.trapezoid(prof, z); q = [mie(l, w.haze_r, .2, 1.45, k) for l, k in zip(LAM, w.haze_red * np.interp(LAM, [.4, .48, .56, .69], [.030, .012, .0045, .0015]))]
        q0 = np.interp(.56, LAM, [k[0] for k in q]); s.haze_om = np.array([k[1] for k in q]); s.haze_g = float(np.mean([k[2] for k in q])); s.haze = prof[:, None] / col * w.haze * np.array([k[0] for k in q]) / q0
        s.decks = s._decks(); d0 = s.decks[0]
        # dye: a thin sheet of absorbers lying on the first deck (Sromovsky's 'creme brulee'); unit amount is planet-giants' dye 1
        zt = d0.z + .75 * d0.h; s.dyez = np.exp(-.5 * ((z - zt) / (.35 * d0.h))**2); s.dyez /= -np.trapezoid(s.dyez, z)
        s.dye = np.interp(LAM, [.35, .40, .44, .48, .52, .56, .60, .64, .69], [.30, .26, .212, .160, .112, .070, .040, .023, .015]) * .42 * 2.5 * w.dye
    def _decks(s):
        r, w = s.rec, s.w; out = []; mu = r.mu * 1e-3; x = {k: min(v * r.metals * (r.ratios or {}).get(k, 1.), .3) for k, v in decks.SOLAR.items()}; left = min(x['NH3'], x['H2S']); x['NH4SH'] = left; x['NH3'] -= left; x['H2S'] -= left; x.update({k: v * r.metals for k, v in ROCKX.items()})
        for n, p, T, _ in s.bases:
            if p > 800: continue
            M, rho, Lh, rad, nr, ki = STUFF[n]; q = x[n] * M / r.mu; H = RGAS * T / (mu * r.gravity) / 1e3; col = q * p * 1e5 / r.gravity; held = min(HELD * (8.7 / col)**.6, .3) * col
            m = [mie(l, rad, .15, nr, float(np.interp(l, [.40, .52, .69], ki))) for l in LAM]; tau = .75 * m[4][0] * held / (rho * rad * 1e-6); warm = q * Lh * 1e6 / s.cp
            out.append(Deck(n, p, T, float(np.interp(np.log(p), np.log(s.p), s.z)), .52 * H, float(tau), 0., np.array([k[1] for k in m]), float(np.mean([k[2] for k in m])), float(warm), 0., rad))
        # decks closer than a third of a scale height with one kind of matter act as one
        m = []
        for d in out:
            if m and d.z > m[-1].z - .5 * m[-1].h: a, b = m[-1], d; t = a.tau + b.tau; m[-1] = replace(a, name=a.name + '+' + b.name, tau=t, om=(a.om * a.tau + b.om * b.tau) / t, z=min(a.z, b.z), warm=max(a.warm, b.warm))
            else: m.append(d)
        big = max(d.tau for d in m); m = [d for d in m if d.tau > .06 * big]; m = [d for d in m if d.p < 45 * m[0].p][:3]
        for d in m: d.sig = d.tau / d.h; room = max(.5 * d.h, (m[0].z + .9 * m[0].h) - d.z); d.rise = float(np.sqrt(2 * r.gravity * d.warm / d.T * room * 1e3) * .5)       # updraught: half the speed free buoyancy would give
        return m
    def at(s, z, f): return np.interp(-np.asarray(z, float), -s.z, f)
    def table(s, z0, dz, n):
        """Rows the renderer reads, on an even height grid: gas scatter, absorb, Planck, haze scatter and absorb (forward peak folded in), dye, d(nu)/dz, nu."""
        z = z0 + dz * np.arange(n); I = lambda f: np.stack([s.at(z, f[:, k]) for k in range(f.shape[1])], 1); f = s.haze_g**2; h = I(s.haze); nu = s.at(z, s.nu); low = z < s.z[-1]
        return np.concatenate([I(s.sca), I(s.abs), I(s.planck), h * s.haze_om * (1 - f), h * (1 - s.haze_om), s.at(z, s.dyez)[:, None] * s.dye, np.gradient(nu, dz)[:, None], nu[:, None]], 1).astype(np.float32)
    def say(s):
        print(f'{s.rec.name}: length unit {s.u:.2f}, zero at {s.zref} bar'); [print(f'  {d.name:16s} {d.p:7.3g} bar {d.T:5.0f} K  z {d.z:7.1f} km  thick {d.h:5.1f}  depth {d.tau:6.1f}  g {d.g:.2f}  om {d.om[0]:.4f} {d.om[3]:.4f} {d.om[7]:.4f}  warms {d.warm:.2f} K  rises {d.rise:.0f} m/s') for d in s.decks]
def self_p(b): return b[0][1] if b else 1.
if __name__ == '__main__':
    for k in sys.argv[1:] or WORLDS:
        m = Model(WORLDS[k]); m.say(); [print(f'   {q:7.4g} bar {np.interp(q, m.p, m.T):6.0f} K z {np.interp(q, m.p, m.z):7.1f}  see(.44 .56 .69) {" ".join("%.0f" % (1 / np.interp(q, m.p, m.sca[:, i] + m.abs[:, i])) for i in (1, 4, 7))} km') for q in (1e-4, .1, 1, 5, 22, 100, 300, 1000)]
