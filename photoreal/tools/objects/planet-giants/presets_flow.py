"""Measured winds and seeded storms of the four giants. Jupiter and Saturn tables PRIOR (shape), peaks checked against
summaries in docs/objects/planet-giants.md; Uranus and Neptune are the published fits quoted there."""
import numpy as np
from flow import Flow
JUP = np.array([[-90, 0], [-79, 0], [-72, 12], [-67.5, 28], [-64, 0], [-60.5, 33], [-57, 2], [-52.5, 38], [-49, -3], [-43.5, 42], [-39.5, -10], [-36, 32], [-32, -20], [-27, 45], [-23.5, 0], [-19.5, -60], [-15, -15], [-11, 45], [-7, 140],
                [-3, 95], [0, 85], [3, 90], [7, 108], [10, 60], [14, -8], [17.5, -26], [20.5, 5], [23.7, 158], [27, 10], [31, -30], [35.5, 28], [39, -14], [43, 18], [47.5, 30], [52, -4], [56.5, 24], [60, 0], [65.5, 20], [71, 0], [78, 6], [90, 0]], float)
SAT = np.array([[-90, 0], [-88, 120], [-84, 5], [-74, 85], [-66, 5], [-60, 105], [-53, 10], [-47, 120], [-40, 20], [-33, 200], [-22, 330], [-10, 370], [-4, 365], [0, 420], [4, 365], [10, 370], [22, 330], [33, 180], [40, 15], [47, 130], [54, 5], [61, 110], [68, 5], [76, 105], [82, 10], [87.5, 130], [90, 0]], float)
_l = np.linspace(-90, 90, 181); _c = np.radians(90 - _l); _w = np.minimum(1, np.maximum(0, (90 - abs(_l)) / 15))
NEP = np.stack([_l, (-389 + .188 * _l**2 - 1.2e-5 * _l**4) * np.where(abs(_l) > 75, _w, 1)], 1)
URA = np.stack([_l, 170 * (.6 * np.sin(_c) + np.sin(3 * _c))], 1)

def jupiter(ny=1024, seed=5, **kw):
    g = np.random.default_rng(seed); V = [[-60., -22.4, 5.4e6, 1.55, 118., .0], [25., -33.5, 2.9e6, 1.35, 85., 0.]]         # the great spot, and one oval that has begun to redden
    V += [[g.uniform(0, 360) if 0 else (i * 360 / 9 + g.normal() * 9) % 360, -40.8, g.uniform(1.2, 1.7) * 1e6, 1.25, 55., .05] for i in range(9) if i != 5]   # white ovals in a row
    V += [[(i * 72 + g.uniform(0, 55)) % 360, 15.6, g.uniform(.9, 1.3) * 1e6, 2.4, -38., 0.] for i in range(5)]                             # brown barges: cyclonic
    V += [[(i * 90 + g.uniform(0, 70)) % 360, 19.2, g.uniform(1.4, 2.) * 1e6, 1.4, 48., 0.] for i in range(3)] + [[(i * 60 + g.uniform(0, 45)) % 360, 41.2, g.uniform(1., 1.7) * 1e6, 1.3, 42., 0.] for i in range(6)]
    V += [[10., 89.4, 1.5e6, 1., -85., .20]] + [[i * 45 + g.normal() * 2, 83.4 + .7 * (-1)**i, 1.45e6, 1., -80., .20] for i in range(8)]
    V += [[200., -88.8, 2.0e6, 1., -85., .20]] + [[i * 72 + 15 + g.normal() * 2, -83.6, 1.95e6, 1., -80., .20] for i in range(5)]
    lat = [[-90, .15], [-80, .3], [-72, 1.4], [-50, 1.5], [-42, .8], [-30, .4], [-24, .2], [-19, 1.6], [-14, 1.3], [-9, .3], [0, .1], [8, .5], [12, 1.4], [17, 1.2], [21, .3], [26, .5], [32, .9], [40, 1.], [50, 1.5], [72, 1.5], [80, .3], [90, .15]]
    return Flow('jupiter', 7.0e7, 1.7585e-4, JUP, vortices=V, storm_lat=lat, storms=150., storm_q=.35, wakes=[[-92., 24., -16.5, 2.6, 22.]], seed=seed, ny=ny, **kw)
def saturn(ny=1024, seed=5, **kw):
    g = np.random.default_rng(seed); V = [[g.uniform(0, 360), la, g.uniform(.5, 1.3) * 1e6, 1.3, 35., 0.] for la in (-42, -41, -55, 41, 42, 55, 55, 69, -68)] + [[0, 89.7, 1.3e6, 1., -110., .1], [0, -89.7, 1.6e6, 1., -110., .1]]
    return Flow('saturn', 5.82e7, 1.6378e-4, SAT, Ld=1.9e6, vortices=V, storms=60., storm_q=.2, storm_r=(4e5, 1.1e6), drag=60., seed=seed, ny=ny, storm_lat=[[-90, .3], [-60, 1], [-35, 1.6], [-20, .2], [20, .2], [35, 1.6], [60, 1.], [74, .1], [90, .1]], **kw)
def neptune(ny=512, seed=5, **kw):
    return Flow('neptune', 2.4622e7, 1.083e-4, NEP, Ld=1.3e6, vortices=[[-35., -21., 3.3e6, 1.8, 130., 0.], [70., -54., 1.1e6, 1.3, 60., 0.]], storms=8., storm_q=.6, storm_r=(4e5, 1e6), dt=2700., drag=40., spinup=12., keep=9., seed=seed, ny=ny, **kw)
def uranus(ny=512, seed=5, **kw):
    return Flow('uranus', 2.5362e7, 1.0124e-4, URA, Ld=1.3e6, storms=5., storm_q=.35, storm_r=(4e5, 9e5), dt=3600., drag=30., spinup=20., keep=9., seed=seed, ny=ny, **kw)
