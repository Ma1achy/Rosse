"""Air of each wild world, as an .air file for the solver of ../planet-air. Gases, particles and profiles go through ../planet-atmospheres; only the records are new.
python3 airs.py OUTDIR [name ...]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-air'))
import numpy as np, air as A, optics as O, worlds as W
from worlds import World, Particles
low = lambda H: (lambda z, p: np.exp(-z / H))
capped = lambda top, w, k=.06, H=4000.: (lambda z, p: 1 / (1 + np.exp((z - top) / w)) + k * np.exp(-z / H))
DUST = (1.4, .6, 1.53, [[.38, .0085], [.45, .0055], [.55, .0028], [.65, .0015], [.72, .0012]])
DAMP = (.32, .4, 1.38, .0004)
N2 = {'N2': .97, 'CO2': .03}
def limn():     # nitrogen, 1.2 bar; damp low haze where cold and warm air meet over the ring of dusk
    return World('limn', 5.9e6, 8.6, 1.2e5, N2, [[1.2e5, 279], [2.5e4, 215], [5e3, 200], [100., 190], [1., 180]], 9e4, [Particles('damp haze', .16, low(1500.), DAMP), Particles('high haze', .03, low(9000.), (.15, .3, 1.44, .003))], ozone_du=60., ground=[[.4, .10], [.55, .12], [.7, .14]], star=(3050., .16, .1))
def tethra():   # a moon with sea air
    return World('tethra', 4.7e6, 7.1, 1.1e5, O.AIR, [[1.1e5, 292], [2.4e4, 220], [5e3, 215], [100., 240], [1., 200]], 1.2e5, [Particles('sea haze', .11, low(1200.), DAMP), Particles('high haze', .02, low(8000.), (.15, .3, 1.44, .003))], ozone_du=250., ground=W.SEA)
def dyad():     # dry, 0.75 bar, a little pale dust
    return World('dyad', 5.6e6, 8.0, 7.5e4, O.AIR, [[7.5e4, 291], [1.8e4, 215], [4e3, 212], [100., 240], [1., 200]], 1.0e5, [Particles('dust', .07, low(1800.), DUST), Particles('high haze', .015, low(8000.), (.15, .3, 1.44, .003))], ozone_du=200., ground=[[.4, .38], [.55, .46], [.7, .52]])
def aloft():     # hydrogen and helium at 1.4 bar and 21 C: only the air between the eye and what hangs near it
    return World('aloft', 5.8e7, 10.5, 1.43e5, {'H2': .86, 'He': .14}, [[1.43e5, 294], [6e4, 280], [1e4, 230], [1e3, 210], [10., 210]], 5.0e5, [Particles('haze', .05, low(6.0e4), DAMP)], ground=[[.4, .55], [.7, .55]])
def halyard():  # eight bars of nitrogen and carbon dioxide at 95 C: thick air with a floor of warm fog
    return World('halyard', 6.6e6, 10.4, 8.0e5, {'N2': .60, 'CO2': .40}, [[8e5, 368], [2.5e5, 290], [4e4, 215], [5e3, 190], [100., 180], [1., 175]], 9.0e4, [Particles('brown haze', .22, low(5200.), (.22, .4, 1.5, [[.38, .020], [.46, .011], [.55, .006], [.70, .003]]))], ground=[[.4, .06], [.55, .10], [.7, .14]])
def mere():     # cold nitrogen and methane under an organic haze, thinner than Titan's so that a far shore can be seen
    w = W.titan(); w.name = 'mere'; w.radius = 3.1e6; w.g = 1.9; w.p0 = 1.6e5; w.top = 4.4e5; w.particles[0] = Particles('haze', 4.6, lambda z, p: np.where(z < 5e4, .35, np.exp(-(z - 5e4) / 5e4)), table=[[.38, 1.65, .60, .66], [.44, 1.38, .69, .66], [.50, 1.16, .80, .65], [.55, 1., .872, .65], [.60, .87, .930, .64], [.70, .67, .962, .63], [.94, .40, .985, .58], [2., .14, .97, .4]]); return w      # browner than Titan's haze: OURS
def salina():   # thin, dry and very clear
    return World('salina', 6.0e6, 9.0, 6.2e4, O.AIR, [[6.2e4, 299], [1.8e4, 218], [4e3, 212], [100., 250], [1., 200]], 1.0e5, [Particles('salt dust', .035, low(1500.), (1.1, .5, 1.5, .0004)), Particles('high haze', .012, low(8000.), (.15, .3, 1.44, .003))], ozone_du=260., ground=[[.4, .42], [.55, .50], [.7, .54]])
def ebb():      # soft wet sea air
    return World('ebb', 6.7e6, 9.4, 1.25e5, O.AIR, [[1.25e5, 290], [2.4e4, 218], [5e3, 217], [100., 250], [1., 200]], 1.1e5, [Particles('sea haze', .24, low(900.), DAMP), Particles('high haze', .02, low(8000.), (.15, .3, 1.44, .003))], ozone_du=300., ground=[[.4, .07], [.55, .08], [.7, .08]])
def nox():      # hydrogen keeps the inner heat in: no star needed. The lowest air only, where its light goes
    return World('nox', 7.2e6, 12.5, 8.6e6, {'H2': .87, 'He': .13}, [[8.6e6, 291], [1e6, 165], [1e5, 95], [1e4, 50], [1e2, 40], [1., 40]], 4.0e5, [Particles('ammonia haze', .10, low(3.0e4), (.4, .4, 1.42, .0005))], ground=[[.4, .04], [.55, .05], [.7, .05]])
def nox_top():  # for the view from orbit: the top hundredth of that air. What the depths do to the light, a blur one scale height wide and a loss, is put into the glow itself (views.ts)
    return World('nox-top', 7.2e6, 12.5, 8.6e4, {'H2': .87, 'He': .13}, [[8.6e4, 95], [1e4, 50], [1e2, 40], [1., 40]], 1.5e5, [], ground=[[.4, .04], [.55, .05], [.7, .05]])
RECORDS = dict(limn=limn, tethra=tethra, dyad=dyad, aloft=aloft, halyard=halyard, mere=mere, salina=salina, ebb=ebb, nox=nox, **{'nox-top': nox_top})
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:] or RECORDS: A.export(RECORDS[n](), f'{sys.argv[1]}/{n}.air'); print(n, flush=True)
