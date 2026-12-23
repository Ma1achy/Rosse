"""The airs of the shared worlds: planet-air's records and exporter, with one more record. python3 airs.py NAME OUT.air
`home` and `dusk` are planet-air's Earth; `mars` its Mars; `young` is new here (THEORETICAL)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'planet-air'))
import numpy as np
import air as A
from worlds import World, Particles

LAND = [[.38, .045], [.5, .06], [.6, .075], [.7, .10]]          # mean of sea and green coast, under the air
def young():
    """A young sea world before oxygen: nitrogen, carbon dioxide and methane, a thin organic haze, a sun of 0.76 the light.
    Haze after the published range for a methane to carbon dioxide ratio near 0.2 (depth some 0.1 to 0.5 at 0.55 um; ABSTRACT, Arney et al. 2016).
    No ozone: there is no oxygen to make it."""
    k = [[.38, .080], [.45, .042], [.55, .014], [.65, .0055], [.72, .003]]
    return World('Young world', 6.371e6, 9.81, 1.0e5, {'N2': .945, 'CO2': .045, 'CH4': .010}, [[1.0e5, 289], [2.5e4, 222], [1e4, 195], [1e3, 180], [1., 175]], 1.1e5,
                 [Particles('organic haze', .42, lambda z, p: np.exp(-.5 * ((z - 26e3) / 13e3)**2) + .5 * np.exp(-z / 7e3), (.22, .4, 1.6, k)), Particles('sea salt', .05, lambda z, p: np.exp(-z / 900.), (1.9, .6, 1.42, .0005))],
                 ground=[[.4, .03], [.5, .045], [.6, .035], [.7, .03]], star=(5640., .90, 1.0))
RECORDS = dict(A.RECORDS, home=lambda: A.earth(aod=.075, H=1400., ground=LAND, name='Home'), dawn=lambda: A.earth(aod=.10, H=1100., ground=LAND, name='Home at dawn'), young=young)
if __name__ == '__main__': A.export(RECORDS[sys.argv[1]](), sys.argv[2])
