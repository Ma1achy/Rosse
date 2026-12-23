"""New entries for the shared library of coarse flows, solved with ../planet-discs-2/flow.py. python flows.py <rows> <name> ...
giants: two heavy planets sharing one wide gap. companion: a second star outside the disc. vortex: a gap edge that rolls up."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../planet-discs-2'))
import flow

flow.LIBRARY.update(
    giants=dict(planets=((0.42, 2.5e-3, 2.0, 5), (0.72, 1.8e-3, 5.2, 5)), h0=0.07, orbits=36, cavity=0.85, stokes=0.05, seed=5),
    companion=dict(planets=((3.0, 0.22, 0.6, 1),), h0=0.10, orbits=9, edge=1.25, stokes=0.03, seed=6),
    vortex=dict(planets=((0.60, 5e-3, 1.0, 2),), h0=0.06, orbits=60, cavity=0.80, stokes=0.07, diff=3e-5, noise=0.03, seed=7))
if __name__ == '__main__':
    for n in sys.argv[2:]: flow.solve(n, nr=int(sys.argv[1]), nt=2 * int(sys.argv[1]), **flow.LIBRARY[n])
