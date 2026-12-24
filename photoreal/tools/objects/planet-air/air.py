"""Planet record -> .air file: height profiles, cross-sections and phase functions that the Rust solver reads.
The gases, particles and records are those of ../planet-atmospheres; this file only adds records and writes numbers.
python3 air.py NAME OUT.air"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
import numpy as np
import optics as O, worlds as W
from worlds import World, Particles, slab, falloff

NL, NZ, NT = 16, 512, 1024
BAND = tuple(map(float, os.environ.get('ROSSE_BAND', '.385:.715').split(':')))       # um; another band is another record, solved again
LAM = np.linspace(*BAND, NL)
def screen(E):
    """Wavelength to screen colour. Visible: the eye's curves. Another band: its long, middle and short third as red, green, blue, each scaled so that sunlit white is white."""
    if BAND == (.385, .715): return O._quad(LAM) @ O.XYZ2RGB.T
    t = np.linspace(0, 1, NL); w = np.stack([np.exp(-.5 * ((t - c) / .16)**2) for c in (.85, .5, .15)], 1); return w / (w * E[:, None]).sum(0) * 1.28e5
RSUN_AU = 6.957e8 / 1.495978707e11
THETA = np.pi * (np.arange(NT) / (NT - 1))**2          # fine at the forward peak
BUTANE = None

# ------------------------------------------------------------------ records
RURAL = [[.38, .0060], [.55, .0055], [.70, .0065]]      # imaginary index, weakly absorbing (PRIOR)
def junge(z, p): return np.exp(-.5 * ((z - 20e3) / 3.2e3)**2)
def earth(aod=.07, H=1300., haze='rural', junge_tau=.005, ozone=300., mix_top=None, ground=W.SEA, soot=1., star=(5772., 1., 1.), name='Earth'):
    """Clear Earth. Fine haze (scattering ~ lambda^-1.3) and a little coarse haze give the white glow round the sun."""
    pbl = (lambda z, p: np.exp(-z / H)) if mix_top is None else (lambda z, p: 1 / (1 + np.exp((z - mix_top) / 90.)) + .10 * np.exp(-z / 2500.))
    k = [[a, b * soot] for a, b in RURAL]
    P = [Particles('fine haze', aod * .72, pbl, (.17, .35, 1.45, k)), Particles('coarse haze', aod * .28, pbl, (1.9, .6, 1.45, .002)),
         Particles('free haze', .012, lambda z, p: np.exp(-z / 6000.) * (1 - np.exp(-z / 2000.)), (.15, .3, 1.44, .003)),
         Particles('stratospheric acid', junge_tau, junge, (.22, .25, 1.43, 0.))]
    return World(name, 6.371e6, 9.81, 1.013e5, O.AIR, W.EARTH_T, 1.1e5, P, ozone_du=ozone, ground=ground, star=star)
def smoke(): return replace_haze(earth(name='Smoke'), 'smoke', 1.1, (.14, .3, 1.52, [[.38, .035], [.45, .022], [.55, .015], [.70, .013]]), 2200.)
def dusty(): return replace_haze(earth(name='Dust'), 'desert dust', .9, (1.4, .6, 1.53, [[.38, .0085], [.45, .0055], [.55, .0028], [.65, .0015], [.72, .0012]]), 2500.)
def replace_haze(w, n, tau, mie, H): w.particles = [Particles(n, tau, lambda z, p: 1 / (1 + np.exp((z - H * 1.5) / 300.)) + .05 * np.exp(-z / H), mie)] + w.particles[2:]; return w
def ozone_free(): return earth(ozone=0., name='Earth without ozone')
def molecules(): return earth(aod=1e-5, junge_tau=1e-6, name='Molecules only')
def red_dwarf():
    """Earth's air at the light of a 3000 K star of 0.2 suns' radius, at the same total light."""
    return earth(name='Red dwarf world', star=(3000., .2, .2 * (3000 / 5772.)**2))
def hydrogen():
    """Theoretical: ten bars of hydrogen on a rocky world with a little water-sulphur haze."""
    return World('Hydrogen world', 7.9e6, 14., 1.0e6, {'H2': .85, 'He': .148, 'CH4': .002}, [[1e6, 300], [1e5, 170], [1e4, 130], [1e2, 150], [1., 170]], 6.5e5,
                 [Particles('organic haze', .35, lambda z, p: np.exp(-.5 * ((z - 1.6e5) / 4.0e4)**2) + .15 * np.exp(-z / 5e4), (.13, .25, 1.6, [[.38, .05], [.50, .015], [.70, .004]]))],
                 ground=[[.4, .05], [.55, .10], [.7, .14]], star=(5200., .85, .95))
def comet():
    """Coma near a 4 km nucleus: gas and dust thin as 1/r^2; the dust carries the visible light."""
    R = 2.0e3
    return World('Comet', R, 6e-4, .25, {'H2O': .85, 'CO2': .15}, [[1., 180], [1e-6, 120]], 1.2e5,
                 [Particles('dust', .11, lambda z, p: 1 / (1 + z / R)**2, (.9, .8, 1.6, .02))], ground=[[.4, .04], [.55, .05], [.7, .065]], star=(5772., 1., 1.25))
def mars(tau=.55):
    w = W.mars(tau); w.particles.append(Particles('water ice haze', .03, lambda z, p: np.exp(-.5 * ((z - 38e3) / 5e3)**2), (1.2, .2, 1.31, 0.))); w.top = 9e4; return w
RECORDS = dict(earth=earth, earth_clean=lambda: earth(aod=.03, name='Earth, clean air'), earth_hazy=lambda: earth(aod=.22, mix_top=900., name='Earth, hazy valley'), earth_volcanic=lambda: earth(junge_tau=.05, name='Earth after an eruption'),
               ozone_free=ozone_free, molecules=molecules, smoke=smoke, dust=dusty, red_dwarf=red_dwarf, hydrogen=hydrogen, comet=comet, mars=mars, mars_storm=lambda: mars(2.5), venus=W.venus, titan=W.titan, uranus=W.uranus, neptune=W.neptune)

# ------------------------------------------------------------------- export
def pieces(w):
    """Separable optics: absorbers [(profile 1/m at sigma=1, sigma[lam])], scatterers [(profile, sca[lam], abs[lam], phase[theta, lam])]."""
    z, p, T, n = W._profile(id(w), w); zz = w.top * (np.arange(NZ) / (NZ - 1))**2; at = lambda f: np.interp(zz, z, f)
    comet = w.name == 'Comet'
    nn = n if not comet else 1.5e18 / (1 + z / w.radius)**2                  # escaping gas, not a still column
    ab = []; sc = [(at(nn) * 1e-31, O.rayleigh_sigma(w.mix, LAM) * 1e31, np.zeros(NL), np.repeat(O.rayleigh_phase(np.cos(THETA), O.king(w.mix))[:, None], NL, 1))]
    if w.ozone_du:
        s = np.exp(-.5 * ((z - w.ozone_z) / w.ozone_h)**2) + .08 * np.exp(-z / 8e3); ab.append((at(w.ozone_du * 2.687e20 * s / np.trapezoid(s, z)) * 1e-25, O.ozone_sigma(LAM) * 1e25))
    if 'CH4' in w.mix:
        f = np.full_like(n, w.mix['CH4'])
        if w.methane_top is not None: f = np.where(p < 1.3e5 if w.p0 > 2e5 else z > 3e4, w.methane_top, f)
        ab.append((at(n * f) * 1e-29, O.methane_sigma(LAM) * 1e29))
    if w.alkali: ab.append((at(n * w.alkali) * 1e-24, O.sodium_sigma(LAM) * 1e24))
    for q in w.particles:
        s = np.maximum(q.shape(z, p), 0); v = [W.optics_of(q, l) for l in LAM]; e = np.array([a[0] for a in v]); om = np.array([a[1] for a in v])
        P = np.stack([np.interp(THETA, O.THETA, a[3]) for a in v], 1); sc.append((at(q.tau * s / np.trapezoid(s, z)), e * om, e * (1 - om), P))
    refr = O.refractivity(w.mix, LAM) * n[0] / O.LOSCHMIDT if not comet else np.zeros(NL)
    return zz, at(n / n[0]), refr, ab, sc

def export(w, path, nodes=None, zn=None):
    """zn: heights of the solver's shells, when several airs of one planet must share them."""
    nodes = nodes or (100 if w.name == 'Venus' else 44)                  # 90 bars need finer steps in height
    zz, dens, refr, ab, sc = pieces(w)
    zn = W.layers(w, .5, nodes - 1).r - w.radius if zn is None else zn; nodes = len(zn); T, rs, au = w.star
    with open(path, 'wb') as f:
        np.array([NL, NZ, NT, len(sc), len(ab), nodes], '<u4').tofile(f); F = lambda a: np.asarray(a, '<f4').tofile(f)
        F([w.radius, w.top, rs * RSUN_AU / au, 0.]); F(LAM); F(w.irradiance(LAM)); F(w.ground_albedo(LAM)); F(refr); F(dens); F(zn); F(screen(w.irradiance(LAM)))
        for p, s in ab: F(p); F(s)
        for p, s, a, P in sc: F(p); F(s); F(a); F(P)
    return w
if __name__ == '__main__': export(RECORDS[sys.argv[1]](), sys.argv[2])
