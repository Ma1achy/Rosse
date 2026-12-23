"""What the light code reads, made with the gas, haze, drop and crystal code of planet-atmospheres and planet-air.
Four bands (planet-air section 5): 429, 473, 561, 627 nm. The air solver of planet-air is built for 16 wavelengths, so each band is written four times.
Ice comes from `sky-light ice` (src/ice.rs).
python3 inputs.py [air|drops|all]  ->  out/*.air, out/*.ph"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'planet-air')); sys.path.insert(0, os.path.join(HERE, '..', 'planet-atmospheres'))
import numpy as np
import air
BANDS = np.array([.429, .473, .561, .627])
air.LAM = np.tile(BANDS, 4)
# bands -> X, Y, Z: planet-air section 5, fitted there on two Earths and tested on Mars, smoke and a 3000 K star
XYZ = np.array([[9.39, 2.05, 30.38, 30.97], [-2.98, 14.29, 47.0, 13.86], [33.8, 38.3, 1.01, .04]])
import optics as O, worlds as W
_quad = O._quad
def quad(lam):
    if len(lam) == 16 and np.allclose(lam, air.LAM): return np.tile(XYZ.T, (4, 1)) / 4
    return _quad(lam)
O._quad = quad
out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
SEA = [[.4, .06], [.5, .05], [.6, .04], [.7, .035]]; FIELD = [[.4, .05], [.47, .06], [.56, .11], [.63, .13], [.7, .15]]
def recs():
    R = air.RECORDS; e = air.earth
    r = dict(earth=e(aod=.08, ground=FIELD), sea=e(aod=.06, ground=SEA), hazy=e(aod=.25, mix_top=1500., ground=FIELD), valley=e(aod=.14, mix_top=900., ground=FIELD),
             red=e(aod=.08, ground=FIELD, star=(3000., .2, .2 * (3000 / 5772.)**2), name='Red dwarf world'), mars=R['mars'](), titan=R['titan'](), venus=air.W.venus())
    # Venus: its deck is marched as cloud here, so only the haze above it stays in the air
    v = r['venus']; v.particles = [W.Particles('haze above the deck', .12, lambda z, p: np.where(z > 6.6e4, np.exp(-(z - 7.0e4) / 4e3), 0.), (.25, .1, 1.44, 0.))]
    v.name = 'Venus above'; return r
def airs(only=None):
    for k, w in recs().items():
        if only and k not in only: continue
        air.export(w, f'{out}/{k}.air', nodes=44); print(k, os.path.getsize(f'{out}/{k}.air') // 1024, 'kB', flush=True)
def save(name, P, om=np.ones(4)):
    """omega (4), then 4 pi p at 1024 angles (theta = pi (i/1023)^2) x 4 bands."""
    P = P[:, :4]; np.concatenate([np.asarray(om, '<f4'), P.astype('<f4').ravel()]).tofile(f'{out}/{name}.ph')
    mu = np.cos(air.THETA); g = [np.trapezoid(P[:, i] * mu, mu) / np.trapezoid(P[:, i], mu) for i in range(4)]; print(name, 'g', np.round(g, 4), 'peak', round(float(P[0, 1])), flush=True)
def particles(which):
    import phases; phases.LAM = air.LAM[:4]; phases.NL = 4
    if which in ('drops', 'all'):
        save('drop', phases.drops(9., .06, 240)); save('fogdrop', phases.drops(6., .10, 240)); save('thin', phases.drops(5., .010, 160)); save('rain', phases.drops(320., .02, 64))
        acid = phases.drops(1.05, .07, 120); om = np.interp(BANDS, [.38, .42, .46, .5, .55, .7], [.9925, .9955, .998, .9992, .9998, 1.]); save('acid', acid, om)
        P = np.stack([O.mie(l, 20., .2, 1.28, 0.)[3] for l in BANDS], 1); save('methane', np.stack([np.interp(air.THETA, O.THETA, P[:, i]) for i in range(4)], 1), np.interp(BANDS, [.38, .5, .7], [.9995, .9999, 1.]))
if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('air', 'all'): airs(sys.argv[2:])
    if w != 'air': particles(w)
