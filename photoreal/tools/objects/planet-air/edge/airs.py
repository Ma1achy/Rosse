"""Airs of the worlds in `edge`: what is even round the planet (gas, ozone), what is patchy (four kinds of haze), and the solved light field for
four cases the march blends between: little or much haze, over dark or bright ground. python3 airs.py WORLD OUTDIR
Files: W-gas.air, W-kinds.air (each kind with depth 1), W-m{0,1}{d,b}.air. The haze loads of the two cases are printed and kept in W.load."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from dataclasses import replace
import numpy as np
import air as A
from air import W, O
from worlds import World, Particles
SMOKE = [[.38, .035], [.45, .022], [.55, .015], [.70, .013]]; SAND = [[.38, .0085], [.45, .0055], [.55, .0028], [.65, .0015], [.72, .0012]]
low = lambda H, a=.05, H2=7e3: (lambda z, p: np.exp(-z / H) + a * np.exp(-z / H2)); one = lambda z, p: np.ones_like(z)
fine, salt, dust, smoke = (.17, .35, 1.45, A.RURAL), (1.9, .6, 1.40, .0003), (1.4, .6, 1.53, SAND), (.14, .3, 1.52, SMOKE)
def earth():
    g = replace(A.earth(), particles=[], top=1.1e5); return g, [fine, salt, dust, smoke], [([.55, .2, .17, .08], low(1500.))] * 2, (.04, .5), (.05, .60)
def ash_world():
    """An Earth-sized world with a great eruption under way: silicate ash, and acid droplets grown to 0.45 um as after Pinatubo (PRIOR)."""
    g = replace(A.earth(), particles=[], top=1.1e5, name='Ash world')
    return g, [fine, (.45, .2, 1.43, 0.), (1.1, .7, 1.55, [[.38, .010], [.55, .0065], [.72, .005]]), smoke], [([.30, .45, .25, 0.], lambda z, p: np.exp(-z / 2500.) + .55 * np.exp(-.5 * ((z - 20e3) / 3.5e3)**2))] * 2, (.12, 1.2), (.05, .55)
def mars():
    m = A.mars(); return replace(m, particles=[], top=1.1e5), [(1.5, .3, 1.5, W.DUST_K), (1.2, .2, 1.31, 0.), (1.8, .3, 1.5, W.DUST_K)], [([.95, .05, 0.], lambda z, p: np.exp(.05 * (1 - np.exp(z / 11e3)) - z / 11e3)), ([.99, .01, 0.], lambda z, p: np.exp(.012 * (1 - np.exp(z / 11e3)) - z / 14e3))], (.35, 4.), None
def titan():
    t = W.titan(); main = [[.38, 1.65, .62, .66], [.44, 1.38, .735, .66], [.50, 1.16, .835, .65], [.55, 1., .890, .65], [.60, .87, .930, .64], [.70, .67, .957, .63]];           # darker than the shared record: the disc then has the measured albedo and colour, .09, .20 and .27 at .45, .55 and .65 um (PRIOR)
    thin = [[.38, 2.6, .93, .35], [.55, 1., .96, .30], [.7, .5, .97, .25]]
    return replace(t, particles=[]), [('t', main), ('t', thin)], [([.995, .005], lambda z, p: np.where(z < 8e4, 1., np.exp(-(z - 8e4) / 6.5e4)))] * 2, (3.6, 5.4), None           # depth 4.5 at .53 um, from the Huygens probe (ABSTRACT)
def venus():
    v = W.venus(); ab = [[.37, 1., .60, .73], [.40, .9, .72, .73], [.45, .75, .87, .73], [.50, .65, .930, .73], [.55, .55, .962, .73], [.60, .52, .984, .73], [.65, .5, .994, .73], [.72, .5, .998, .73]];           # cream, not olive: the planet brightens steadily from .45 to .65 um (PRIOR)
    top = lambda z, p: W.slab(48.5e3, 200e3, 500)(z, p) * np.where(z < 64e3, 1., np.exp(-(z - 64e3) / 4e3)); return replace(v, particles=[], top=1.3e5), [(1.4, .1, 1.44, 0.), (.25, .1, 1.44, 0.), ('t', ab)], [([.95, .02, .03], top)] * 2, (25., 34.), None
def hot():
    h = W.hot_jupiter(False); sil = (.6, .3, 1.65, 1e-4); return replace(h, p0=3e5, T=[[3e5, 1750], [1e5, 1500], [1e4, 1250], [1e2, 1000], [1., 950], [.01, 1500]], top=3.4e6, ground=[[.5, 0.]]), [sil, (.06, .3, 1.65, 1e-4)], [([.5, .5], W.with_gas(.2, .003)), ([.9, .1], W.with_gas(.2, .003))], (.15, 4.), None
def moon():
    """A large moon that keeps a trace of nitrogen: 60 Pa, 150 K. Haze like Pluto's and Triton's: thin, blue, in many sheets (PRIOR)."""
    m = World('Thin air moon', 1.7374e6, 1.62, 60., {'N2': .98, 'CH4': .02}, [[60., 150], [6, 130], [.1, 120], [1e-4, 120]], 3e5, [], ground=[[.4, .07], [.55, .10], [.7, .13]], star=(5772., 1., 1.8))
    return m, [(.12, .3, 1.55, [[.38, .02], [.55, .008], [.7, .005]])], [([1.], lambda z, p: np.exp(-z / 3.5e4))] * 2, (.012, .05), None
WORLDS = dict(earth=earth, ash=ash_world, mars=mars, titan=titan, venus=venus, hot=hot, moon=moon)
def part(i, m, tau, shape): return Particles(f'kind {i}', tau, shape, table=m[1]) if m[0] == 't' else Particles(f'kind {i}', tau, shape, m)
def make(name, out):
    g, kinds, mix, load, alb = WORLDS[name](); os.makedirs(out, exist_ok=True); f = f'{out}/{name}'
    mid = replace(g, particles=[part(i, m, a * (load[0] * load[1])**.5, mix[0][1]) for i, (m, a) in enumerate(zip(kinds, mix[0][0])) if a > 0]); zn = W.layers(mid, .5, 75 if name == 'venus' else 47).r - g.radius
    A.export(g, f + '-gas.air', zn=zn); A.export(replace(g, particles=[part(i, m, 1., one) for i, m in enumerate(kinds)]), f + '-kinds.air', zn=zn)
    for q in (0, 1):
        for b in (0, 1): w = replace(g, particles=[part(i, m, a * load[q], mix[q][1]) for i, (m, a) in enumerate(zip(kinds, mix[q][0])) if a > 0], ground=g.ground if alb is None else [[.55, alb[b]]]); A.export(w, f'{f}-m{q}{"db"[b]}.air', zn=zn)
    open(f + '.load', 'w').write(f'{load[0]} {load[1]} {alb[0] if alb else 0.1} {alb[1] if alb else 0.1}\n'); print(name, 'done')
if __name__ == '__main__': make(sys.argv[1], sys.argv[2])
